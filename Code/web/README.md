# Web Dashboard & Công cụ nạp/thử thiết bị (`Code/web/`)

Nguồn tổng hợp từ `zangdo/haitay` (commit `92a9e94`).

## Thành phần

- `index.html`, `app.js`, `charts.js`, `stats.js`, `store.js`, `link.js`, `style.css`: giao diện dashboard lịch sử solve, biểu đồ, Ao5/Ao12/Ao100 và đồng bộ thiết bị qua Web Bluetooth hoặc Web Serial.
- `nap.html` + `fw/` (`boot_app0.bin`, `bootloader.bin`, `haitay.bin`, `partitions.bin`, `manifest.json`): trang nạp firmware trực tiếp qua trình duyệt (Chrome/Edge), không cần Arduino IDE.
- `pad.html`, `pad.js`: trang kiểm tra và chỉnh độ nhạy pad cảm ứng.
- `config.js`: cấu hình kết nối Supabase (`supabaseUrl` + `supabaseAnonKey` dạng publishable; để trống để chạy chế độ dùng thử trên trình duyệt).
- `gom-mot-file.py` và `web-xem-thu.html`: script gộp `Code/web/` thành một file HTML đơn lẻ để xem nhanh.
- `test/cross_audit.js`: bộ kiểm thử đối chiếu web với firmware và simulator.

## Cách chạy

- Mở `Code/web/index.html` bằng Chrome hoặc Edge (Safari và Firefox không hỗ trợ Web Bluetooth / Web Serial).
- Để chạy Web Bluetooth trên mạng, triển khai thư mục `Code/web/` lên HTTPS (ví dụ GitHub Pages).
- Tạo lại bản gộp một file: `python Code/web/gom-mot-file.py`.
- Chạy kiểm thử đối chiếu: `node Code/web/test/cross_audit.js`.
