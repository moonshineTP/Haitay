# Kiểm thử & Đảm bảo chất lượng — QA (Minh phụ trách)

Thư mục này thuộc quyền sở hữu của **Dương Thanh Minh (`M`)** và giữ kết quả, bằng chứng của bốn gói kiểm `M5` đến `M8`, đối chiếu với các chỉ tiêu `N1` đến `N8`. Bốn gói mua `M1` đến `M4` nằm ở `../procurement/`, còn quy trình nghiệm thu nằm ở `../tests/`.

## 1. Lộ trình gói kiểm (`M5`–`M8`)

Mỗi gói làm xong trong 90 phút công sức của Minh, với agent và công cụ lập trình. Thời gian máy tự chạy, như buổi 210 phút hay thử 24 giờ, ghi riêng trong gói.

| Tuần | Gói | Nội dung | Chỉ tiêu liên quan | Nơi lưu kết quả |
|---|---|---|---|---|
| W49 | `M5` | Thử pad lá đồng trên bo 2 theo thang khả thi, so với nút bấm bệt BN16HF; đo trễ chạm bằng máy phân tích logic (mục tiêu 2–10 ms) | `N1`, `N2`, `N7` | `pad-eval/`, `evidence/` |
| W50 | `M6` | Kiểm nhận bộ 2 và 3: bật nguồn từng linh kiện, gắn mã thiết bị, ghi sheet `Ban_Giao_Thiet_Bi`, bàn giao | Thiết bị | `evidence/` |
| W51 | `M7` | Nghiệm thu trên bench của Bảo: 100 lần cắt điện, rơi BLE 5–10 lần khi đồng bộ, đồng bộ 512 bản ghi, lượt giải 60 phút, buổi 210 phút bằng sạc dự phòng, chạy bền 24 giờ | `N1`–`N8` | `stress-tests/`, `evidence/` |
| W51 | `M8` | Chạy lại 12 lượt và kịch bản S2 trên bản đóng băng `fw10`, rồi lập biên bản QA và gate tiền bàn giao (SG5, 20-12) | `N1`–`N8` | `reports/` |

## 2. Cấu trúc thư mục

- `pad-eval/`: kết quả thử pad lá đồng so với nút bấm bệt và số đo trễ chạm (`M5`).
- `stress-tests/`: nhật ký các phép thử của `M7`, gồm số lần chạy, điều kiện đo, đạt hay không đạt, mô tả lỗi (nếu có) để Giang (`G8`) và Bảo (`B8`) sửa.
- `evidence/`: ảnh màn hình logic analyzer, ảnh setup đo, ảnh kiểm nhận thiết bị (`M5`, `M6`), ảnh đồng hồ chạy 24h, file log xuất từ thiết bị hoặc PC.
- `reports/`: biên bản QA chính thức (`M8-qa-report-template.md`, hoàn thiện thành biên bản cuối kỳ).

## 3. Cách báo lỗi nhanh cho Giang & Bảo

Khi phát hiện lỗi trong quá trình test, Minh chỉ cần ghi 4 dòng vào file test tương ứng và nhắn lên Team Feed:
1. **Gói test & thời điểm:** (vd `M7`, lần cắt điện thứ 37)
2. **Thao tác đã làm:** (làm gì trước khi lỗi xảy ra)
3. **Kết quả thực tế vs kỳ vọng:** (vd mất 1 bản ghi `seq=42` thay vì giữ nguyên)
4. **Bằng chứng đính kèm:** (tên ảnh/log trong `code/qa/evidence/`)
