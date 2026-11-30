# Firmware thiết bị ESP32-S3 (`code/firmware/`, Giang phụ trách)

Thư mục này thuộc quyền sở hữu của **Đỗ Trường Giang (`G`)** cho các gói việc `G1`–`G9`, xây dựng trên **ESP-IDF + FreeRTOS** cho bo phát triển **ESP32-S3**.

## Nguyên tắc kiến trúc bắt buộc

- **Tách lõi cứng:** Core 0 chạy ngăn xếp Bluetooth LE / Wi-Fi; Core 1 chạy toàn bộ đường đo giờ. Đường đo giờ không bao giờ chờ màn hình, flash hay truyền thông.
- **Lớp trừu tượng `pad`:** Nút bấm bệt BN16HF (dựng UC1 trước), lá đồng cảm ứng ESP32-S3 (đường chính) và MPR121 (linh kiện cứu) đều xuất cùng một sự kiện chạm/nhả đã chống nảy kèm mốc giờ 64-bit.
- **Không lưu bí mật:** Không commit SSID/mật khẩu Wi-Fi hay khóa cá nhân vào repo.

## Cấu trúc thư mục

- `main/` — Điểm vào ứng dụng, khởi tạo FreeRTOS tasks và máy trạng thái UC1 (`G2`, `G3`, `G7`).
- `components/pad/` — Driver nút bấm bệt BN16HF, kênh chạm lá đồng ESP32-S3, và cứu hộ MPR121 (`G1`, `G2`).
- `components/storage/` — Vòng flash nội 12 KB append-only có CRC, khôi phục sau cắt điện, `WIPE` sau `ACK` (`G4`, `G7`).
- `components/transport/` — BLE GATT (`LOG`/`SYNC`, `ACK`, `SET_TIME`, `WIPE`) và adapter Wi-Fi dùng chung hợp đồng (`G5`, `G9`).
- `components/display/` — Driver màn hình TFT IPS 1,54" ST7789 (SPI) và tính Ao5/Ao12/Ao100 (`G6`).

## Lộ trình gói việc (`G1`–`G9`)

- **Mốc `10-12`:** `G1` lắp mạch breadboard theo bảng chân -> `G2` máy trạng thái UC1 trên nút bấm bệt -> `G3` lượt giải 60 phút với mốc giờ 64-bit.
- **Mốc `20-12`:** `G4` vòng flash 12 KB + CRC -> `G5` GATT (`LOG`, `ACK`, `SET_TIME`) -> `G6` tính Ao và màn hình TFT.
- **Mốc `30-12`:** `G7` chuyển user & `WIPE` sau `ACK` -> `G8` sửa lỗi QA -> `G9` adapter Wi-Fi.
