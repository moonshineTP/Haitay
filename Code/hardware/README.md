# Phần cứng (`Code/hardware/`)

Thư mục này ghi cách đấu dây thiết bị thật theo firmware trong `../firmware/haitay/`. Board dùng là ESP32 DevKit V1 30 chân (WROOM-32), màn hình TFT 2.2 inch SPI dùng chip ILI9341.

## Màn hình TFT 2.2 inch (ILI9341)

| Màn hình | Chân trên board |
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

## Pad, nút và đồng hồ

| Thành phần | Chân trên board |
|---|---|
| Pad trái, pad phải | D32, D27 (dây thẳng, không điện trở kéo) |
| Nút Bỏ lượt | D25 và GND |
| Nút phạt +2 / DNF | D33 và GND |
| Nút Session | D26 và GND |
| Nút Đồng bộ | D13 và GND |
| Đồng hồ DS1307 (Tiny RTC) hoặc DS3231 | VCC 3V3 (không cắm VIN), GND, SDA D21, SCL D22 |

## Ghi chú

- Nút BOOT có sẵn trên board cũng dùng được thay nút Đồng bộ, nhưng không giữ BOOT lúc cắm điện.
- Mạch và sketch mô phỏng Wokwi nằm ở `../wokwi/`; linh kiện và chi phí nằm ở `../procurement/`.
