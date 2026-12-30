# WolfBox: thay đổi so với VietDroid

Sửa đổi ngày 30/12/2026 từ https://github.com/svfuns/Vietdroid, commit `4dfbaca` (v1.23.12.12.16.19).
Giữ nguyên giấy phép GPL-3.0 và bản quyền © 2026 Vietdroid.com của phần mã gốc.

## Bảo mật
- Bỏ toàn bộ mã gửi thống kê Google Analytics.
- Tắt tự cập nhật từ vietdroid.com, tránh bị bản gốc ghi đè. Kênh cập nhật riêng khai báo trong `app_config.py`.
- Mật khẩu proxy được mã hóa bằng DPAPI trên Windows; tự chuyển đổi dữ liệu cũ. macOS/Linux chỉ giới hạn quyền tệp 0600.
- Bản sao lưu `.vdbak` không còn chứa tài khoản và mật khẩu proxy.
- Bật ảo hóa bằng quyền admin không còn chạy script từ thư mục người dùng ghi được; driver được kiểm tra SHA-256 lại trong thư mục chỉ admin ghi được.
- Từ chối bản sao lưu có ổ đĩa ảo trỏ ra tệp ngoài máy ảo.
- Gói `.xapk/.apkm/.apks`: chỉ giải nén APK/OBB, giới hạn dung lượng, chặn tên tệp chèn lệnh shell.
- Gói Android SDK phải đến từ dl.google.com, có mã kiểm tra, không chứa liên kết trỏ ra ngoài.
- Cầu nối proxy giữ độc quyền cổng trên Windows.
- CI: quyền chỉ đọc, action ghim theo commit, thư viện ghim phiên bản.

## Hiệu năng
- Máy chạy nền không còn bị truy vấn ADB liên tục.
- Máy đã dừng không bị quét lại dung lượng ổ đĩa mỗi 12 giây.
- Cầu nối proxy: hàng đợi 128 kết nối (trước là 5), chạy được khi có hơn 1.024 tệp mở, không ngắt kết nối thông báo đẩy sau 2 phút.
- Không kiểm tra lại ảo hóa mỗi lần mở máy; đóng nhiều máy song song.
- Giao diện ngừng làm mới khi cửa sổ bị ẩn.

## Độ ổn định
- Danh sách máy có bản dự phòng, tự phục hồi nếu tệp chính bị hỏng.
- Một máy lỗi không còn làm ngừng theo dõi các máy còn lại; lỗi ghi vào `logs/poll-errors.log`.
- Sửa kiểm thử khởi động Android trên CI: bản gốc gọi hàm sai tham số nên không thể đạt.
- Thêm bộ kiểm thử `tests/`.

## Chưa xử lý
- Hai tệp chính vẫn rất dài, chưa tách module.
- Cầu nối proxy ở 127.0.0.1 không có mật khẩu: phần mềm khác trên cùng máy có thể dùng nhờ.
- Google ngừng hỗ trợ driver AEHD sau 31/12/2026; chỉ còn là phương án dự phòng khi Windows không có WHPX.

## Đổi tên thành WolfBox (1.0.0)
- Tên, logo, mã bộ cài và thư mục dữ liệu riêng; cài song song được với VietDroid.
- Vẫn nhập được tệp `.vdbak` của VietDroid.

## 1.1.0
- Bốn phông nền có chiều sâu: Đêm sói (mặc định), Bình minh, Rừng sương, Than chì; chọn ở thanh dưới cùng, tự ghi nhớ.
- Màu nút và tiêu đề đổi theo phông nền; khung nội dung tối hơn để chữ dễ đọc.
