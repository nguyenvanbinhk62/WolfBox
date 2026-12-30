"""Bảo vệ thông tin đăng nhập proxy khi lưu xuống đĩa.

Windows: mã hóa bằng DPAPI, chỉ đúng tài khoản Windows trên đúng máy đó mới giải mã được.
macOS/Linux: thư viện chuẩn không có kho khóa, nên chỉ dựa vào quyền tệp 0600.
"""
import base64
import ctypes
import sys

PREFIX = 'dpapi:'
CAN_ENCRYPT = sys.platform == 'win32'
_ENTROPY = b'wolfbox-proxy-v1'


class SecretError(RuntimeError):
    pass


def _dpapi(data, protect):
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [('size', wintypes.DWORD), ('data', ctypes.POINTER(ctypes.c_char))]

    def blob(raw):
        buffer = ctypes.create_string_buffer(raw, len(raw))
        return Blob(len(raw), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char))), buffer

    crypt32 = ctypes.WinDLL('crypt32', use_last_error=True)
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel32.LocalFree.argtypes = (ctypes.c_void_p,)
    kernel32.LocalFree.restype = ctypes.c_void_p
    function = crypt32.CryptProtectData if protect else crypt32.CryptUnprotectData
    function.argtypes = (ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.POINTER(Blob), ctypes.c_void_p,
                         ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob))
    function.restype = wintypes.BOOL
    source, _keep_source = blob(data)
    entropy, _keep_entropy = blob(_ENTROPY)
    result = Blob()
    # 0x1 = CRYPTPROTECT_UI_FORBIDDEN
    if not function(ctypes.byref(source), None, ctypes.byref(entropy), None, None, 0x1, ctypes.byref(result)):
        raise SecretError(f'Windows DPAPI báo lỗi {ctypes.get_last_error()}.')
    try:
        return ctypes.string_at(result.data, result.size)
    finally:
        kernel32.LocalFree(ctypes.cast(result.data, ctypes.c_void_p))


def protect(text):
    return PREFIX + base64.b64encode(_dpapi(text.encode('utf-8'), True)).decode('ascii')


def unprotect(token):
    if not CAN_ENCRYPT or not isinstance(token, str) or not token.startswith(PREFIX):
        raise SecretError('Thông tin proxy được mã hóa trên máy khác.')
    try:
        raw = base64.b64decode(token[len(PREFIX):], validate=True)
        return _dpapi(raw, False).decode('utf-8')
    except ValueError as error:
        raise SecretError('Thông tin proxy đã lưu bị hỏng.') from error
