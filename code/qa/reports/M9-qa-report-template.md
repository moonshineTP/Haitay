# Biên bản Kiểm thử & Nghiệm thu QA — Haitay (`M9`)

- **Người thực hiện:** Dương Thanh Minh (`M`)
- **Phiên bản firmware (Giang):** `<commit/tag>`
- **Phiên bản PC service (Bảo):** `<commit/tag>`
- **Phiên bản web dashboard (Hưng):** `<commit/tag>`
- **Ngày nghiệm thu:** `DD-12-2026`

## 1. Bảng tổng hợp kết quả theo chỉ tiêu `N1`–`N8`

| Mã | Chỉ tiêu đo được | Gói QA | Kết quả đo thực tế | Đạt / Không đạt | Bằng chứng (`code/qa/evidence/`) |
|---|---|---|---|---|---|
| `N1` | Độ phân giải < 1 ms; trễ chạm 2–10 ms, sai lệch ±10 ms | `M3` | | | |
| `N2` | Chạm < 1,5 s không sẵn sàng; màn hình 10 Hz, đọc ở 60 cm | `M2` | | | |
| `N3` | 0 mất qua 100 lần cắt điện; 0 mất/0 trùng khi rơi BLE 5–10 lần | `M4`, `M5` | | | |
| `N4` | Chịu 5 buổi chưa đồng bộ (315–512 lượt); sync 512 bản ghi < 10 s | `M7` | | | |
| `N5` | Lượt giải dài 60 phút (3.600 s) không tràn, hiển thị đúng | `M8` | | | |
| `N6` | Chạy trọn buổi 210 phút bằng sạc dự phòng 5 V; chạy bền 24 giờ | `M6`, `M7` | | | |
| `N7` | Thân một thanh; pad còn nhạy sau 10.000 lần chạm | `M2` | | | |
| `N8` | Module firmware kiểm thử riêng được | `G8` | | | |

## 2. Kết luận chốt loại pad tại cổng SG3 (`10-12`)

- **Phương án chọn:** `[ ] Lá đồng (ESP32-S3 touch)` / `[ ] Lá đồng + MPR121` / `[ ] Nút bấm bệt BN16HF`
- **Tóm tắt lý do từ số đo `M2`–`M3`:** `<điền ngắn gọn>`

## 3. Nhật ký lỗi đã phát hiện & đóng (`G8` / `B8`)

| Mã lỗi | Gói phát hiện | Mô tả ngắn | Người sửa | Commit xác nhận | Trạng thái |
|---|---|---|---|---|---|
| `BUG-01` | | | | | |
