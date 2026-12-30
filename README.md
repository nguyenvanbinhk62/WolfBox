<div align="center">

<img src="WolfBox.png" width="112" alt="Logo WolfBox">

# WolfBox

**Chạy nhiều máy ảo Android 14 và Android 16 trên máy tính, có sẵn CH Play**

![Phiên bản](https://img.shields.io/badge/phiên_bản-1.1.0-8b9cff)
![Python](https://img.shields.io/badge/Python-3.12-3776ab)
![Nền tảng](https://img.shields.io/badge/Windows_|_macOS_|_Linux-444)
[![Giấy phép](https://img.shields.io/badge/giấy_phép-GPL--3.0-5eeac4)](LICENSE)

</div>

![Danh sách máy ảo WolfBox](docs/wolfbox-liquid-glass.png)

WolfBox tạo và quản lý máy ảo Android bằng Android Emulator chính thức của Google. Ứng dụng tự tải các thành phần cần thiết, không cần cài Android Studio, không quảng cáo và không gửi thống kê sử dụng.

> **English:** WolfBox is a free, open-source desktop manager for running multiple Android 14/16 virtual machines on Windows, macOS and Linux. It is built on Google's Android Emulator, has a Vietnamese interface, and is a modified version of [VietDroid](https://github.com/svfuns/Vietdroid) (GPL-3.0).

> [!WARNING]
> **Bản đang phát triển.** Mã đã qua kiểm thử tự động và build được trên Linux. Việc chạy trên Windows, macOS và khởi động Android thật chưa được kiểm chứng đầy đủ. Hãy thử với máy ảo trống trước khi đăng nhập tài khoản quan trọng.

## Tính năng

| Nhóm | Chi tiết |
|---|---|
| **Máy ảo** | Android 14 và 16 có CH Play, Android TV, Google TV; 122 mẫu thiết bị |
| **Hiệu năng** | 5 mức cấu hình, 5 chế độ đồ họa, dọn RAM, chế độ Eco khi chạy lâu |
| **Ứng dụng** | Cài `.apk`, `.xapk`, `.apkm`, `.apks` |
| **Dữ liệu** | Sao lưu và khôi phục từng máy, thu gọn ổ đĩa, nhập máy từ VietDroid |
| **Điều khiển** | Gán phím lên màn hình cảm ứng (chỉ Windows), chụp ảnh, xoay màn hình |
| **Mạng** | Proxy HTTP/SOCKS5 riêng từng máy |
| **Giao diện** | 4 phông nền: Đêm sói, Bình minh, Rừng sương, Than chì |

<details>
<summary><b>Xem thêm ảnh</b></summary>

![Bốn phông nền](docs/wolfbox-backgrounds.png)
![Tạo máy ảo mới](docs/wolfbox-create-machine.png)

</details>

## Yêu cầu

- Windows 10/11 64-bit, macOS, hoặc Linux x86_64
- CPU đã bật ảo hóa: VT-x hoặc AMD-V trong BIOS; WHPX trên Windows, KVM trên Linux
- RAM từ 8 GB, khoảng 9 GB ổ trống cho lần cài đầu
- Python 3.12 có Tk (khi chạy từ mã nguồn)
- Windows cần thêm Microsoft Edge WebView2 để hiện giao diện đầy đủ; nếu thiếu, WolfBox dùng giao diện đơn giản

## Chạy từ mã nguồn

Tải mã về, mở cửa sổ lệnh trong thư mục WolfBox, rồi chạy:

**Windows**

```powershell
py -3.12 -m pip install -r requirements.txt
py -3.12 WolfBox.pyw
```

**macOS / Linux**

```bash
python3.12 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt
python WolfBox.pyw
```

Linux cần thêm gói `python3-tk`, và quyền KVM: `sudo usermod -aG kvm $USER` rồi đăng nhập lại.

Bấm **Tạo máy mới**, sau đó bấm ▶. Lần đầu, WolfBox tải khoảng 2 GB từ máy chủ Google.

## Tạo bộ cài

```bash
python -m pip install -r requirements.txt -r requirements-build.txt
```

| Hệ điều hành | Lệnh | Kết quả |
|---|---|---|
| Windows (cần [Inno Setup 6](https://jrsoftware.org/isinfo.php)) | `powershell -ExecutionPolicy Bypass -File installer\build-installer.ps1 -SkipSign` | `WolfBox-Setup.exe` |
| macOS | `bash installer/build-macos.sh` | `dist-macos/` |
| Linux | `bash installer/build-linux.sh` | `dist-linux/` |

GitHub Actions cũng tự build khi mã thay đổi trên nhánh `main`; tải bộ cài trong mục **Artifacts** của lần chạy. Bộ cài chưa có chữ ký số nên Windows SmartScreen sẽ cảnh báo.

## Chuyển máy ảo từ VietDroid

1. Trong VietDroid, dừng máy rồi bấm **Sao lưu**.
2. Trong WolfBox, bấm **Nhập máy** và chọn tệp `.vdbak`.

Tệp `.vdbak` chứa dữ liệu và tài khoản trong máy ảo, và bản do VietDroid tạo còn có thể chứa mật khẩu proxy. Đừng chia sẻ tệp này.

## Giới hạn

- Proxy áp dụng cho kết nối HTTP/HTTPS. Ứng dụng dùng UDP hoặc tự bỏ qua proxy vẫn có thể lộ IP thật.
- Mật khẩu proxy chỉ được mã hóa trên Windows; macOS và Linux giới hạn quyền đọc tệp.
- Root chỉ có trên Android 14. IMEI ảo riêng chỉ có trên Android 14 Google Play x86_64.
- Tự cập nhật mặc định tắt. Cách bật nằm trong `app_config.py`.

Người dùng tự chịu trách nhiệm tuân thủ điều khoản của ứng dụng và dịch vụ chạy trong máy ảo.

## Cấu trúc mã nguồn

| Tệp | Nhiệm vụ |
|---|---|
| `WolfBox.pyw` | Điểm khởi chạy, quản lý máy ảo, giao diện dự phòng |
| `liquid_glass_ui.py`, `backgrounds.py` | Giao diện chính và phông nền |
| `android_setup.py` | Tải và kiểm tra Android SDK |
| `boot_model.py`, `radio.py` | Thông số thiết bị và SIM ảo |
| `proxy_bridge.py`, `keymapper.py` | Proxy từng máy; gán phím |
| `archive_safety.py`, `secret_store.py` | Kiểm tra tệp nén; bảo vệ mật khẩu proxy |
| `updater.py`, `app_config.py` | Cập nhật có chữ ký và cấu hình |
| `installer/`, `tests/` | Tạo bộ cài; kiểm thử |

Chạy kiểm thử: `python -m unittest discover -s tests`

## Đóng góp

Xem [CONTRIBUTING.md](CONTRIBUTING.md) và [SECURITY.md](SECURITY.md). Lịch sử thay đổi nằm trong [CHANGES.md](CHANGES.md).

## Giấy phép và ghi công

WolfBox phát hành theo [GNU GPL v3.0](LICENSE). Đây là bản sửa đổi từ tháng 12/2026 của [VietDroid](https://github.com/svfuns/Vietdroid) (commit `4dfbaca`), © 2026 Vietdroid.com.

WolfBox không liên kết với Google, VietDroid hay hãng thiết bị WOLFBOX. Android và Google Play là nhãn hiệu của Google LLC.
