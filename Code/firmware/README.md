# Firmware thiết bị ESP32 (`Code/firmware/`)

Nguồn tổng hợp từ `zangdo/haitay` (commit `92a9e94`). Firmware chạy trên ESP32 DevKit V1 30 chân (WROOM-32), viết bằng Arduino ESP32 và NimBLE-Arduino.

## Cấu trúc thư mục

- `haitay/`: sketch Arduino hoàn chỉnh (`haitay.ino`, `app.cpp`, `config.h`, `flashlog.h`, `partitions.csv`, `record.h`, `rtc.h`, `stats.h`, `tftprobe.h`, `timing.h`).
- `test/test.cpp`: kiểm thử logic cốt lõi trên máy tính, không cần board.

Sơ đồ chân và đấu dây nằm ở `../hardware/README.md`.

## Nạp firmware

- Không cần Arduino IDE: mở `Code/web/nap.html` bằng Chrome hoặc Edge, cắm ESP32 rồi bấm Nạp firmware (dùng bản dựng sẵn trong `Code/web/fw/`).
- Qua Arduino IDE:
  1. Boards Manager: `esp32 by Espressif Systems`, bản 3.0.7.
  2. Library Manager: `Adafruit ILI9341`, `Adafruit GFX Library`, `NimBLE-Arduino` (bản 2.x).
  3. Mở `Code/firmware/haitay/haitay.ino`, chọn board `DOIT ESP32 DEVKIT V1`, chọn cổng COM rồi Upload.
  4. Lúc bật máy, không đặt tay lên pad để máy lấy mức nền.

## Kiểm thử logic trên máy tính

Chạy từ `Code/firmware/test/`:

```bash
g++ -std=c++17 -O2 -o test test.cpp && ./test
```

## Chỉnh pad và lệnh Serial (115200, Newline)

- `RAW`: in `Lpm`, `Rpm` (độ lệch phần nghìn so với mức nền); gõ lại `RAW` để tắt.
- `THR <n>`: đặt ngưỡng chạm (khoảng 1/3 mức khi có tay, mặc định 12%). Máy tự lưu.
- `CAL`: lấy lại mức nền.
- Lệnh khác: `INFO`, `SYNC`, `ACK <n>`, `TIME <unix>`, `WIPE`, `EDIT ...`, `MAN`, `WIRE`.

## Quy tắc giữ dữ liệu

- Dừng đồng hồ là ghi flash ngay; CRC phát hiện bản ghi dở khi mất điện.
- Chỉ xóa bản ghi sau khi web/cloud xác nhận lưu xong trong một giao dịch (`ACK`); chống trùng nhờ khóa `(mã máy, số thứ tự lượt)`.
- Flash chứa khoảng 16.000 bản ghi; đầy mà chưa đồng bộ thì hiện `CAN DONG BO` chứ không ghi đè.
- Khi chưa có RTC, máy mất giờ mỗi lần mất điện; các lượt trong lần bật hiện tại được quy ra giờ đúng khi đồng bộ.
