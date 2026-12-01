# Hợp đồng dữ liệu v1 (`code/src/contract/`, Hưng phụ trách `H5`)

Thư mục này giữ **nguồn chân lý duy nhất** cho hợp đồng giao tiếp giữa:
- **Firmware ESP32-S3** (`code/firmware/`, Giang)
- **PC Service** (`code/pc/`, Bảo)
- **Simulator & Web Dashboard** (`code/sim/`, `code/web/`, Hưng)

## Các bất biến đã khóa (từ Chương 3 & mốc `30-11`)

1. **Bản ghi 16 byte:** Lưu trong vòng flash nội 12 KB (768 ô, xóa theo sector 4 KB khi đã ACK hết và đang rảnh), bảo vệ bằng CRC, không dùng FRAM.
2. **Mốc giờ 64-bit:** Hỗ trợ lượt giải dài tới 3.600 s (`N5`), đồng bộ thời gian thực qua DS3231 + lệnh `SET_TIME` mỗi lần kết nối.
3. **4 lệnh GATT chuẩn:** `SYNC` (`LOG`), `ACK`, `SET_TIME`, `WIPE`.
4. **An toàn đồng bộ (`N3`):** PC chỉ trả `ACK(seq)` sau khi đã `COMMIT` vào SQLite; chống trùng bằng khóa `(device_id, seq)`.
5. **Khe truyền thông thay thế:** Wi-Fi gửi thẳng khung bản ghi tới endpoint `/ingest` của PC Service, dùng chung giao thức `ACK(seq)` và khóa chống trùng.
6. **Adapter `link` chung:** một giao diện kèm vài tiện ích (đóng khung LOG, CRC, sổ seq và ACK, khóa chống trùng). BLE (`G5`), Wi-Fi firmware (`G9`) và Wi-Fi mô phỏng (`H6`) chỉ cài phần gửi và nhận (trưởng nhóm, 02-12-2026).

## Kế hoạch mốc `10-12` (`H5`)

- Đóng băng tài liệu đặc tả byte-level cho bản ghi 16 byte, khung GATT và JSON/binary `/ingest`.
- Đóng băng giao diện adapter `link` và các tiện ích dùng chung của nó.
- Đồng bộ mã kiểm thử hợp đồng với `code/sim/haitay/proto.py`.
