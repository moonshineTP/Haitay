<p align="center">
  <img src="Presentation/Assets/haitay-hero.svg" alt="Haitay: bộ bấm giờ Rubik hai tay, thiết bị ESP32, web dashboard và cloud" width="100%"/>
</p>

<p align="center">
  <a href="https://zangdo.github.io/haitay/web/"><img src="https://img.shields.io/badge/Demo-Web%20app-ffd500?style=for-the-badge&logo=googlechrome&logoColor=111827" alt="Web demo"/></a>
  <img src="https://img.shields.io/badge/MCU-ESP32%20DevKit%20V1-0b1220?style=for-the-badge&logo=espressif&logoColor=white" alt="ESP32"/>
  <img src="https://img.shields.io/badge/Cloud-Supabase-3ecf8e?style=for-the-badge&logo=supabase&logoColor=white" alt="Supabase"/>
  <img src="https://img.shields.io/badge/Course-IT4735-38bdf8?style=for-the-badge" alt="IT4735"/>
</p>

> **Haitay** là bộ bấm giờ luyện Rubik hai tay, cải tiến từ Stackmat: thiết bị tự đo và lưu từng lần giải, web kéo dữ liệu về qua Bluetooth hoặc USB, cloud giữ lịch sử lâu dài. **Đồng hành từng giây, từng tiến bộ.**
>
> **Demo web:** <https://zangdo.github.io/haitay/web/> · **Báo cáo:** [`IoT-Haitay-Report.pdf`](Presentation/Report/IoT-Haitay-Report.pdf) · **Video demo:** [`haitay-demo.mp4`](Presentation/Videos/haitay-demo.mp4)
>
> **Học phần:** IT4735 IoT và ứng dụng, lớp `175680` · **Giảng viên hướng dẫn:** Ts. Đặng Tuấn Linh

---

## VÌ SAO CÓ HAITAY?

Stackmat G5 không tự lưu lịch sử; muốn xem tiến bộ phải nối dây với máy tính hoặc tự nhập tay từng lần giải. Haitay gom cả chuỗi đó vào một thiết bị nhỏ:

- **Chạm là chạy:** hai pad mica cảm ứng điện dung, giữ cả hai tay 1,5 giây để sẵn sàng, nhấc tay để bắt đầu, đặt lại để dừng. Không cần thêm chip cảm ứng.
- **Tự lưu, không sợ mất điện:** mỗi lần giải là một bản ghi 16 byte có CRC trong flash, chứa được hàng nghìn lượt.
- **Không dây, không cài đặt:** web chạy ngay trên Chrome hoặc Edge, nói chuyện với thiết bị qua Web Bluetooth hoặc Web Serial.
- **Một tài khoản, mọi thiết bị:** dashboard xem Ao5, Ao12, Ao100, biểu đồ tiến bộ, chủ đề và session; cloud Supabase đồng bộ an toàn theo từng người dùng.
- **Không mất, không trùng:** web chỉ gửi `ACK` sau khi cloud lưu xong; gửi lại bao nhiêu lần cũng không tạo bản sao.

## TÍNH NĂNG

| Nhóm | Có gì |
|---|---|
| **Thiết bị** | ESP32 DevKit V1, 2 pad cảm ứng, màn TFT 2.2" ILI9341, RTC DS1307/DS3231, 4 nút Bỏ lượt, Session, Đồng bộ và phạt +2/DNF |
| **Web** | Dashboard tiếng Việt, biểu đồ SVG tự vẽ, light/dark, nạp firmware bằng 1 nút, trang thử và chỉnh pad |
| **Cloud** | Supabase PostgreSQL với RLS theo `user_id`; `import_sessions` lưu cả session trong một giao dịch |
| **Kiểm chứng** | Simulator Python, host test firmware C++, Wokwi, bộ cross-audit web/firmware/sim; chạy tất cả bằng một lệnh |

## KIẾN TRÚC

<p align="center">
  <img src="Presentation/Assets/haitay-architecture.svg" alt="Kiến trúc Haitay: thiết bị ESP32, kết nối BLE hoặc USB, web dashboard và cloud Supabase" width="100%"/>
</p>

Thiết bị đọc pad 1 kHz, ghi bản ghi 16 byte vào flash và trả lời `SYNC`, `ACK`, `SET_TIME`, `WIPE`. Web nhận log, cho chọn chủ đề, lưu lên cloud rồi mới xác nhận để thiết bị giải phóng bộ nhớ. Mã nguồn chia gọn trong [`Code/`](Code/): `firmware/`, `web/`, `cloud/`, `hardware/`, `sim/`, `wokwi/` và `procurement/`.

## CHẠY THỬ NHANH

```bash
# Chạy toàn bộ kiểm tra tích hợp (cần Python 3, Node.js, g++), từ thư mục Haitay/
python Code/verify.py

# Hoặc mở ngay dashboard: Code/web/index.html (Chrome/Edge)
# Nạp firmware không cần Arduino IDE: Code/web/nap.html
```

Thiết bị thật chỉ tốn khoảng **538.000 đ** linh kiện (Stackmat G5 khoảng 900.000 đến 950.000 đ). Sơ đồ chân ở [`Code/hardware/README.md`](Code/hardware/README.md), hướng dẫn firmware ở [`Code/firmware/README.md`](Code/firmware/README.md), cloud ở [`Code/cloud/README.md`](Code/cloud/README.md), web ở [`Code/web/README.md`](Code/web/README.md).

## ĐỘI NGŨ

| Thành viên | MSSV | Phụ trách chính |
|---|---|---|
| Phạm Gia Hưng | `20230036` | Nhóm trưởng, báo cáo, web, mô phỏng |
| Đỗ Trường Giang | `20235066` | Firmware, phần cứng |
| Dương Thanh Minh | `20230047` | Mua sắm, kiểm thử, QA |
| Nguyễn Anh Bảo | `20220014` | Dịch vụ máy tính, API |

## TÀI LIỆU

- **Báo cáo:** [`Presentation/Report/IoT-Haitay-Report.pdf`](Presentation/Report/IoT-Haitay-Report.pdf) (nguồn LaTeX trong cùng thư mục)
- **Slide:** [`Checkpoint 1`](Presentation/Slides/Haitay-Checkpoint-1.pdf) · [`Checkpoint 2`](Presentation/Slides/Haitay-Checkpoint-2.pdf)
- **Video demo:** [`haitay-demo.mp4`](Presentation/Videos/haitay-demo.mp4)
- **Web demo:** <https://zangdo.github.io/haitay/web/> · **Kiểm chứng:** [`Code/verify.py`](Code/verify.py) · **Mô phỏng:** [`Code/sim/test/README.md`](Code/sim/test/README.md)
