"""Cấu hình riêng của bản fork. Đây là nơi duy nhất cần sửa khi phát hành kênh cập nhật."""

# Để trống = tắt tự cập nhật. Không trỏ về vietdroid.com: bản gốc sẽ ghi đè lên bản fork này.
# Muốn bật: tạo khóa bằng `python installer/sign_release.py init`, rồi điền đủ cả ba mục.
UPDATE_URL = ''
RELEASE_PUBLIC_KEY_HEX = ''
ALLOWED_UPDATE_HOSTS = ()
