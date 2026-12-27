# Firmware thiết bị ESP32 (`code/firmware/`, Giang phụ trách)

Nguồn tổng hợp từ `zangdo/haitay` (commit `b51c769`), xây dựng trên Arduino ESP32 + NimBLE-Arduino.

## Cấu trúc thư mục

- `haitay/` — Sketch Arduino hoàn chỉnh (`haitay.ino`, `app.cpp`, `config.h`, `flashlog.h`, `partitions.csv`, `record.h`, `rtc.h`, `stats.h`, `timing.h`).
- `test/test.cpp` — Kiểm thử logic cốt lõi trên máy tính (host C++ test).

## 1. Đấu dây (ESP32 30 chân + TFT 2.2" ILI9341)

| Màn hình | Chân trên bo |
|---|---|
| VCC | VIN (5 V; module có mạch hạ áp sẵn) |
| GND | GND |
| CS | D5 |
| RESET | D17 |
| DC/RS | D16 |
| SDI/MOSI | D23 |
| SCK | D18 |
| LED | 3V3 |
| SDO/MISO | để trống |

| Món khác | Chân trên bo |
|---|---|
| Pad trái, pad phải | D32, D27 (dây thẳng, không điện trở kéo) |
| Nút Bỏ lượt | D25 và GND |
| Nút Session | D26 và GND |
| Nút Đồng bộ | D13 và GND |
| Đồng hồ DS1307 (Tiny RTC) hoặc DS3231 | VCC **3V3** (đừng cắm VIN), GND, SDA D21, SCL D22 |

## 2. Nạp firmware

- **Không cần Arduino IDE:** mở `code/web/nap.html` bằng Chrome/Edge, cắm ESP32, bấm **Nạp firmware** (dùng bản dựng sẵn trong `code/web/fw/`).
- **Qua Arduino IDE:**
  1. Boards Manager: `esp32 by Espressif Systems`, bản **3.0.7**.
  2. Library Manager: `Adafruit ILI9341`, `Adafruit GFX Library`, `NimBLE-Arduino` (2.x).
  3. Mở `code/firmware/haitay/haitay.ino`, chọn bo **DOIT ESP32 DEVKIT V1**, chọn cổng COM, Upload.
  4. Lúc bật máy không đặt tay lên pad để máy lấy mức nền.

## 3. Chỉnh pad & lệnh Serial (115200, Newline)

- `RAW`: in `Lpm`, `Rpm` (độ lệch phần nghìn so với mức nền); gõ lại `RAW` để tắt.
- `THR <n>`: đặt ngưỡng chạm (khoảng 1/3 mức khi có tay, mặc định 12%). Máy tự lưu.
- `CAL`: lấy lại mức nền.
- Lệnh khác: `INFO`, `SYNC`, `ACK <n>`, `TIME <unix>`.

## 4. Quy tắc giữ dữ liệu

- Dừng đồng hồ là ghi flash ngay; CRC phát hiện bản ghi dở khi mất điện.
- Chỉ xóa bản ghi sau khi web/cloud xác nhận lưu xong trong một giao dịch (`ACK`); chống trùng nhờ khóa `(mã máy, số thứ tự lượt)`.
- Flash chứa khoảng 16.000 bản ghi; đầy mà chưa đồng bộ thì hiện `CAN DONG BO` chứ không ghi đè.
