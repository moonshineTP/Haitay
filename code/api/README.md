# API máy tính (`code/api/`, Bảo phụ trách)

Thư mục này là ứng dụng FastAPI mà dashboard và đường Wi-Fi gọi tới. Bridge Bluetooth LE và lớp SQLite nằm ở `../pc/`, nên API đọc và ghi dữ liệu qua `../pc/db/`.

- `/ingest` nhận khung LOG qua Wi-Fi và trả `ACK(seq)` sau khi SQLite `COMMIT` (`B1`).
- API đọc thống kê và lịch sử cho dashboard (`B3`), gắn session với người dùng, PIN tùy chọn (`B5`).
- Luồng SSE báo dữ liệu mới cho dashboard (`B6`).
- Hợp đồng dữ liệu ở `../src/contract/`; dịch vụ chỉ nghe trên 127.0.0.1.
