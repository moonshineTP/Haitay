# Phần cứng (`code/hardware/`, Giang phụ trách)

Thư mục này giữ những gì cần để lắp lại thiết bị thật: bảng chân, sơ đồ mạch, cách nối dây và cách làm pad. Vì firmware ở `../firmware/` đọc bảng chân từ đây, mọi lần đổi chân được sửa ở đây trước rồi mới vào mã.

- `pinmap.md`: chân ESP32-S3 cho hai pad, màn hình, DS3231 và nguồn USB-C (`G1`).
- `schematic/`: sơ đồ mạch và ảnh breadboard của từng lần sửa.
- `pads/`: cách làm pad lá đồng và pad nút bấm bệt, kèm kích thước và ảnh.
- Mạch Wokwi ở `../wokwi/` là bản mô phỏng của mạch này, còn linh kiện và giá nằm ở `../procurement/`.
