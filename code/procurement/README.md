# Quản lý Mua sắm & Thiết bị (Minh phụ trách)

Thư mục này dành cho **Dương Thanh Minh (`M`)** quản lý toàn bộ linh kiện, chi phí thực tế, ảnh hóa đơn chứng từ và sổ bàn giao thiết bị cho nhóm **Haitay**.

> **Lưu ý:** Minh không cần viết code trong thư mục này. Mọi theo dõi chi tiêu và thiết bị nằm gọn trong file Excel `bom_and_expenses.xlsx` và hai thư mục ảnh `invoices/`, `photos/`.

## 1. Ngân sách & 3 bước mua

- **Trần tiền toàn dự án:** `2.000.000 đ`
- **Dự toán BOM (đã +1 dự phòng mỗi loại):** `1.775.000 đ`
- **Nút bấm bệt BN16HF (6 nút cho 3 máy, pad thay thế):** `180.000 đ`
- **Tổng dự toán:** `1.955.000 đ` (còn dư `45.000 đ` dưới trần)

| Bước | Nội dung mua | Dự toán (đ) | Cộng dồn (đ) | Mốc |
|---|---|---:|---:|---|
| 1 | 1 bộ chạy được (`650.000`) + 2 nút bấm bệt BN16HF (`60.000`) | 710.000 | 710.000 | `30-11` (`M1`, cổng SG2) |
| 2 | 2 bo ESP32-S3 (`590.000`) + 2 bộ pad (`260.000`) + 4 nút bấm bệt (`120.000`) | 970.000 | 1.680.000 | `10-12` (tuần W49) |
| 3 | 1 màn TFT (`85.000`) + 1 DS3231 (`44.000`) + 1 vỏ in 3D (`96.000`) + 2 MPR121 (`50.000`) | 275.000 | 1.955.000 | `10-12` đến `20-12` |

*(Ghi chú giá cập nhật 29-11: nếu chốt mua bản ESP32-S3 N16 giá 265.000 đ thay cho N16R8 giá 295.000 đ, tổng thực tế giảm còn 1.905.000 đ dù màn TFT tăng lên 105.000 đ.)*

## 2. Cấu trúc thư mục

- `bom_and_expenses.xlsx` — File Excel chính gồm 4 sheet có công thức tự tính:
  1. `Tong_Quan`: Dashboard tự động cộng tổng đã chi, số tiền còn lại trong trần `2.000.000 đ`, cảnh báo vượt trần và bảng quyết toán 4 người.
  2. `BOM_Ke_Hoach`: Bảng linh kiện chuẩn theo báo cáo Chương 3, tự động đối chiếu số lượng đã mua so với trần.
  3. `Chi_Phi_Hoa_Don`: Sổ ghi từng lần mua hàng (đơn giá thực tế, phí ship, người trả tiền, tên file ảnh hóa đơn).
  4. `Ban_Giao_Thiet_Bi`: Theo dõi ai đang giữ bo ESP32-S3, màn hình, cảm biến nào (Giang bàn hàn / Minh bàn QA / dự phòng demo).
- `invoices/` — Lưu **ảnh chụp hóa đơn, bill chuyển khoản, ảnh đơn Shopee/Hshop** làm chứng từ quyết toán.
- `photos/` — Lưu ảnh chụp thực tế linh kiện lúc nhận hàng hoặc bàn giao cho Giang/Bảo/Hưng.

## 3. Quy trình 3 bước mỗi lần mua hàng

1. **Chụp & lưu hóa đơn:** Đặt ảnh vào `code/procurement/invoices/` theo mẫu `YYYY-MM-DD_INV-001_<ten-shop>_<mon-chinh>.jpg` (xem thêm `invoices/README.md`).
2. **Điền 1 dòng vào Excel:** Mở `bom_and_expenses.xlsx` -> sheet `Chi_Phi_Hoa_Don`, điền mã đơn (`INV-001`, `INV-002`...), mã BOM, số lượng, đơn giá, phí ship và tên file ảnh hóa đơn. Sheet `Tong_Quan` và `BOM_Ke_Hoach` sẽ tự cập nhật.
3. **Cập nhật bàn giao & báo lên Feed:** Khi đưa linh kiện cho Giang hoặc nhóm, ghi vào sheet `Ban_Giao_Thiet_Bi` và nhắn 1 bài ngắn lên Google Docs Team Feed (gắn `poster: M`, `wp: [M1]`).
