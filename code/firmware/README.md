# Firmware thiết bị ESP32-S3 (`code/firmware/`, Giang phụ trách)

Thư mục này thuộc quyền sở hữu của **Đỗ Trường Giang (`G`)** cho các gói việc `G1`–`G9`, xây dựng trên **ESP-IDF + FreeRTOS** cho bo phát triển **ESP32-S3**.

## Nguyên tắc kiến trúc bắt buộc

- **Tách lõi cứng:** Core 0 chạy ngăn xếp Bluetooth LE / Wi-Fi; Core 1 chạy toàn bộ đường đo giờ. Đường đo giờ không bao giờ chờ màn hình, flash hay truyền thông.
- **Lớp trừu tượng `pad`:** Nút bấm bệt BN16HF (dựng UC1 trước), lá đồng cảm ứng ESP32-S3 (đường chính) và MPR121 (linh kiện cứu) đều xuất cùng một sự kiện chạm/nhả đã chống nảy kèm mốc giờ 64-bit.
- **Không lưu bí mật:** Không commit SSID/mật khẩu Wi-Fi hay khóa cá nhân vào repo.

## Cấu trúc thư mục

- `main/` — Điểm vào ứng dụng, khởi tạo FreeRTOS tasks và máy trạng thái UC1 (`G2`, `G7`).
- `components/pad/` — Driver nút bấm bệt BN16HF, kênh chạm lá đồng ESP32-S3, và cứu hộ MPR121, sau một giao diện `pad` chung (`G1`, `G3`).
- `components/storage/` — Vòng flash nội 12 KB append-only có CRC, khôi phục sau cắt điện, đo thời gian xóa sector, `WIPE` sau `ACK` (`G4`, `G6`, `G7`).
- `components/transport/` — BLE GATT (`LOG`/`SYNC`, `ACK`, `SET_TIME`, `WIPE`) và Wi-Fi, hai backend sau adapter `link` chung của `code/src/contract/` (`G5`, `G9`).
- `components/display/` — Driver màn hình TFT IPS 1,54" ST7789 (SPI) và tính Ao5/Ao12/Ao100, chuyển từ sketch Wokwi (`G2`).

## Lộ trình gói việc (`G1`–`G9`)

Lõi đo giờ đã chạy trong sketch Wokwi (`code/wokwi/sketch.ino`), nên chuỗi gói bắt đầu bằng việc chuyển lõi ấy lên bo thật. Mỗi gói sau trả lời một câu hỏi mà chỉ phần cứng trả lời được.

- **W49, tới SG3 ngày 06-12:** `G1` lắp mạch theo bảng chân, ghi pinmap -> `G2` chạy lõi UC1 của sketch trên bo thật (ST7789, DS3231, nút bấm bệt; bản `fw01`) -> `G3` lớp pad hai driver chung một hợp đồng.
- **W50, tới SG4 ngày 13-12:** `G4` vòng flash 12 KB có CRC trên phân vùng thật -> `G5` GATT (`SYNC`, `ACK`, `SET_TIME`) -> `G6` đo thời gian xóa sector, `sample_drops` bằng 0 -> `G7` chuyển user, `WIPE` sau `ACK`, giao bản RC vào `code/src/build/`.
- **W51, tới SG5 ngày 20-12:** `G8` sửa lỗi từ biên bản `M7`, đóng băng `fw10`; `G9` gắn Wi-Fi vào adapter `link` chung, chạy trên bo 1 trong lúc `M7` giữ bench.
