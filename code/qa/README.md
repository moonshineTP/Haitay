# Kiểm thử & Đảm bảo chất lượng — QA (Minh phụ trách)

Thư mục này thuộc quyền sở hữu của **Dương Thanh Minh (`M`)** cho các gói việc `M2`–`M9`, kiểm chứng trực tiếp các chỉ tiêu phi chức năng `N1`–`N8` của Haitay.

## 1. Lộ trình gói việc QA (`M2`–`M9`)

| Mốc | Gói | Nội dung kiểm thử | Chỉ tiêu liên quan | Nơi lưu kết quả |
|---|---|---|---|---|
| `10-12` | `M2` | Thử pad lá đồng theo thang khả thi (so với nút bấm bệt BN16HF) | `N1`, `N2`, `N7` | `pad-eval/` |
| `10-12` | `M3` | Đo trễ chạm (mục tiêu chấp nhận 2–10 ms, sai lệch ±10 ms) | `N1` | `pad-eval/`, `evidence/` |
| `20-12` | `M4` | Thử cắt điện 100 lần liên tiếp (0 bản ghi đã chốt bị mất) | `N3` | `stress-tests/` |
| `20-12` | `M5` | Thử rơi kết nối BLE 5–10 lần khi đang đồng bộ (0 mất, 0 trùng) | `N3` | `stress-tests/` |
| `20-12` | `M6` | Chạy trọn buổi 210 phút bằng sạc dự phòng USB-C 5 V | `N6` | `stress-tests/` |
| `30-12` | `M7` | Chạy bền **24 giờ liên tục** + nạp tải 5 buổi chưa đồng bộ (315–512 lượt) | `N4`, `N6` | `stress-tests/`, `evidence/` |
| `30-12` | `M8` | Thử lượt giải dài 60 phút (3.600 s) trên máy thật không tràn bộ đếm | `N5` | `stress-tests/` |
| `30-12` | `M9` | Lập biên bản QA tổng hợp cho Chương 5 báo cáo | `N1`–`N8` | `reports/` |

## 2. Cấu trúc thư mục

- `pad-eval/` — Ghi chép kết quả thử pad lá đồng vs nút bấm bệt (`M2`) và đo trễ chạm (`M3`).
- `stress-tests/` — Nhật ký các bài test sức bền (`M4`–`M8`): số lần chạy, điều kiện đo, đạt/không đạt, mô tả lỗi (nếu có) để Giang (`G8`) và Bảo (`B8`) sửa.
- `evidence/` — Ảnh chụp màn hình logic analyzer, ảnh setup đo thực tế, ảnh đồng hồ chạy 24h, file log xuất ra từ thiết bị/PC.
- `reports/` — Biên bản QA chính thức (`M9-qa-report-template.md` -> hoàn thiện thành biên bản cuối kỳ).

## 3. Cách báo lỗi nhanh cho Giang & Bảo

Khi phát hiện lỗi trong quá trình test, Minh chỉ cần ghi 4 dòng vào file test tương ứng và nhắn lên Team Feed:
1. **Gói test & thời điểm:** (vd `M4`, lần cắt điện thứ 37)
2. **Thao tác đã làm:** (làm gì trước khi lỗi xảy ra)
3. **Kết quả thực tế vs kỳ vọng:** (vd mất 1 bản ghi `seq=42` thay vì giữ nguyên)
4. **Bằng chứng đính kèm:** (tên ảnh/log trong `code/qa/evidence/`)
