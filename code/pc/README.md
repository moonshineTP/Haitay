# Dịch vụ máy tính — PC Service (`code/pc/`, Bảo phụ trách)

Thư mục này thuộc quyền sở hữu của **Nguyễn Anh Bảo (`B`)** cho các gói việc `B1`–`B8`, xây dựng dịch vụ cục bộ bằng **Python (FastAPI + SQLite + `bleak` + SSE)**.

## Nguyên tắc kiến trúc bắt buộc

- **Store-and-forward an toàn (`N3`):** Chỉ phát `ACK(seq)` cho thiết bị **sau khi** bản ghi đã `COMMIT` xuống SQLite.
- **Chống trùng tuyệt đối:** Khóa chống trùng `(device_id, seq)` áp dụng đồng nhất cho cả đường BLE (`bridge/`) lẫn đường Wi-Fi (`/ingest`).
- **Danh tính cục bộ:** Thiết bị không lưu thông tin người dùng; PC gắn session với người dùng khi đồng bộ, PIN/xác thực là tùy chọn (`B5`).

## Cấu trúc thư mục

- `bridge/` — Dịch vụ nền dùng `bleak` quét, kết nối GATT, gửi `SET_TIME`, đọc lô `LOG` và trả `ACK` (`B2`, `B4`).
- `db/` — Lược đồ SQLite (tham chiếu `../sim/haitay/schema.sql`), truy vấn lưu trữ dài hạn và sao lưu/khôi phục (`B1`, `B7`).
- `test/` — Kiểm thử đơn vị cho bridge, lớp SQLite và chống trùng (`B8`).
- Ứng dụng FastAPI (`/ingest`, API đọc, SSE) nằm ở `../api/`; bench và kiểm thử tích hợp nằm ở `../bench/`.

## Lộ trình gói việc (`B1`–`B8`)

- **Mốc `10-12`:** `B1` FastAPI ingest + SQLite (`ACK` sau `COMMIT`) -> `B2` thử `bleak` đọc GATT -> `B3` API đọc cho dashboard.
- **Mốc `20-12`:** `B4` nối bridge BLE với thiết bị thật -> `B5` gắn session với người dùng (PIN tùy chọn) -> `B6` đẩy cập nhật SSE.
- **Mốc `30-12`:** `B7` đóng gói chạy 1 lệnh + sao lưu/khôi phục -> `B8` sửa lỗi QA phía máy tính.
