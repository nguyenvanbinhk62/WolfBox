import socket
import socketserver
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from helpers import load_core

import keymapper
from proxy_bridge import LocalProxyBridge, ProxySpec

core = load_core()


class UpstreamProxy(socketserver.ThreadingTCPServer):
    daemon_threads = True
    request_queue_size = 256


class EchoAfterConnect(socketserver.BaseRequestHandler):
    def handle(self):
        request = b''
        while b'\r\n\r\n' not in request:
            request += self.request.recv(4096)
        self.server.last_request = request
        self.request.sendall(b'HTTP/1.1 200 OK\r\n\r\n')
        while data := self.request.recv(65536):
            self.request.sendall(data)


class Bridge(unittest.TestCase):
    def setUp(self):
        self.upstream = UpstreamProxy(('127.0.0.1', 0), EchoAfterConnect)
        threading.Thread(target=self.upstream.serve_forever, daemon=True).start()
        self.bridge = LocalProxyBridge(ProxySpec('http', '127.0.0.1', self.upstream.server_address[1], 'u', 'p'))
        self.bridge.start()

    def tearDown(self):
        self.bridge.stop()
        self.upstream.shutdown()
        self.upstream.server_close()

    def tunnel(self):
        sock = socket.create_connection(('127.0.0.1', self.bridge.port), 5)
        sock.sendall(b'CONNECT a.example:443 HTTP/1.1\r\n\r\n')
        reply = b''
        while b'\r\n\r\n' not in reply:
            reply += sock.recv(4096)
        self.assertIn(b' 200 ', reply)
        return sock

    def test_payload_and_half_close(self):
        payload = bytes(range(256)) * 8192
        with self.tunnel() as sock:
            threading.Thread(target=lambda: (sock.sendall(payload), sock.shutdown(socket.SHUT_WR)), daemon=True).start()
            received = bytearray()
            while data := sock.recv(65536):
                received += data
        self.assertEqual(bytes(received), payload)
        self.assertIn(b'Proxy-Authorization: Basic dTpw', self.upstream.last_request)

    def test_connection_limit_recovers(self):
        self.bridge._server._slots = threading.BoundedSemaphore(1)
        first = self.tunnel()
        with socket.create_connection(('127.0.0.1', self.bridge.port), 5) as second:
            self.assertEqual(second.recv(10), b'')
        first.close()
        deadline = time.monotonic() + 5
        while self.bridge._server._slots._value == 0 and time.monotonic() < deadline:
            time.sleep(0.02)
        self.tunnel().close()

    def test_dead_upstream_gives_502(self):
        with socket.socket() as unused:
            unused.bind(('127.0.0.1', 0))
            port = unused.getsockname()[1]
        bridge = LocalProxyBridge(ProxySpec('http', '127.0.0.1', port))
        bridge.start()
        try:
            with socket.create_connection(('127.0.0.1', bridge.port), 5) as sock:
                sock.sendall(b'CONNECT a.example:443 HTTP/1.1\r\n\r\n')
                self.assertIn(b' 502 ', sock.recv(4096))
        finally:
            bridge.stop()


class Watcher(unittest.TestCase):
    def queries(self, focused):
        machine = mock.Mock(running=True, booted=True, index=1, port=None)
        machine.get_foreground_info.return_value = ('com.game.one', 0, 1080, 1920)
        with mock.patch.object(keymapper.MachineKeymapSession, '_window_focused', lambda self: focused), \
                mock.patch.object(keymapper.MachineKeymapSession, '_input_loop', lambda self: None):
            session = keymapper.MachineKeymapSession(machine, keymapper.KeymapStore(core.DATA))
            time.sleep(2.2)
            session.stop_event.set()
        return machine.get_foreground_info.call_count, session.active_package

    def test_background_machine_is_not_queried(self):
        self.assertEqual(self.queries(False)[0], 0)

    def test_focused_machine_is_detected(self):
        count, package = self.queries(True)
        self.assertGreaterEqual(count, 1)
        self.assertEqual(package, 'com.game.one')


class AccelCheck(unittest.TestCase):
    def test_only_success_is_cached(self):
        machine = core.Android(Path(core.DATA), 1)
        machine.emulator = Path(__file__)
        machine.run = mock.Mock(side_effect=[(1, 'no'), (0, 'accel:\n0\nKVM'), (0, 'unused')])
        self.assertEqual([machine.accel_check()[0] for _ in range(3)], [1, 0, 0])
        self.assertEqual(machine.run.call_count, 2)


class UiBridge(unittest.TestCase):
    def test_failed_machine_does_not_block_others(self):
        import liquid_glass_ui
        bridge = liquid_glass_ui.LiquidGlassBridge(core)
        first, second = mock.Mock(index=1), mock.Mock(index=2)
        bridge.machines = [first, second]
        polled = []

        def poll(machine):
            polled.append(machine.index)
            if machine is first:
                raise ValueError('boom')
            bridge.stop_poll.set()

        bridge._poll_one = poll
        bridge.stop_poll = threading.Event()
        with mock.patch.object(core, 'take_launch', return_value=None):
            bridge._poll_loop()
        self.assertEqual(polled, [1, 2])
        self.assertIn('boom', (core.DATA / 'logs' / 'poll-errors.log').read_text(encoding='utf-8'))

    def test_background_choice_is_saved(self):
        import backgrounds
        import liquid_glass_ui
        settings = core.DATA / 'ui-settings.json'
        settings.write_text('not json', encoding='utf-8')
        self.assertEqual(backgrounds.load_background(settings), backgrounds.DEFAULT_BACKGROUND)
        bridge = liquid_glass_ui.LiquidGlassBridge(core)
        self.assertFalse(bridge.set_background('"><script>')['ok'])
        self.assertTrue(bridge.set_background('forest')['ok'])
        html = liquid_glass_ui.render_html(core)
        self.assertIn('data-bg="forest">', html)
        self.assertNotIn('__BACKGROUND', html)

    def test_state_with_saved_machine(self):
        import liquid_glass_ui
        core.write_machines({'next_index': 2, 'deleting': [], 'machines': [{'index': 1, 'name': 'Thử'}]})
        state = liquid_glass_ui.LiquidGlassBridge(core).get_state()
        self.assertEqual(state['machines'][0]['name'], 'Thử')


if __name__ == '__main__':
    unittest.main()
