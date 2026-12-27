# Web Dashboard & Công cụ nạp/thử thiết bị (`code/web/`)

Nguồn tổng hợp từ `zangdo/haitay` (commit `b51c769`).

## Thành phần

- `index.html`, `app.js`, `charts.js`, `stats.js`, `store.js`, `link.js`, `style.css` — Giao diện dashboard lịch sử solve, biểu đồ, Ao5/Ao12/Ao100 và đồng bộ thiết bị qua Web Bluetooth / Web Serial.
- `nap.html` + `fw/` (`boot_app0.bin`, `bootloader.bin`, `haitay.bin`, `partitions.bin`, `manifest.json`) — Trang nạp firmware trực tiếp qua trình duyệt (Chrome/Edge) không cần Arduino IDE.
- `pad.html`, `pad.js` — Trang kiểm tra và chỉnh độ nhạy pad cảm ứng.
- `config.js` — Cấu hình kết nối Supabase (`supabaseUrl` + `supabaseAnonKey` dạng publishable; để trống để chạy chế độ dùng thử trên trình duyệt).
- `gom-mot-file.py` & `web-xem-thu.html` — Script gộp `code/web/` thành một file HTML đơn lẻ để xem nhanh.

## Cách chạy

- Mở `index.html` bằng Chrome hoặc Edge (Safari và Firefox không hỗ trợ Web Bluetooth / Web Serial).
- Để chạy Web Bluetooth trên mạng, triển khai thư mục `code/web/` lên HTTPS (ví dụ GitHub Pages).
- Để tạo lại bản gộp một file: `python code/web/gom-mot-file.py`.
