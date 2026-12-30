# Quản lý Mua sắm & Thiết bị (Minh phụ trách)

Thư mục này dành cho **Dương Thanh Minh (`M`)** quản lý toàn bộ linh kiện, chi phí thực tế, ảnh hóa đơn chứng từ và sổ bàn giao thiết bị cho nhóm **Haitay**.

> **Lưu ý:** Minh không cần viết code trong thư mục này. Mọi theo dõi chi tiêu và thiết bị nằm gọn trong file Excel `bom_and_expenses.xlsx` và hai thư mục ảnh `invoices/`, `photos/`.

## 1. Ngân sách & 4 gói mua

- **Trần tiền toàn dự án:** `2.000.000 đ`
- **Dự toán BOM (đã +1 dự phòng mỗi loại):** `1.775.000 đ`
- **Nút bấm bệt BN16HF (6 nút cho 3 máy, pad thay thế):** `180.000 đ`
- **Tổng dự toán theo giá trần:** `1.955.000 đ` (còn dư `45.000 đ` dưới trần)
- **Dự kiến mua theo giá kiểm 29-11, bo bản N16 (chốt 02-12-2026):** `1.905.000 đ` (còn dư `95.000 đ`)

Trưởng nhóm chốt kế hoạch bốn gói ngày 30-11-2026. Mỗi gói vừa 90 phút làm việc của người phụ trách và gồm ba việc: căn giá ở ít nhất hai shop, đặt hàng, rồi lưu chứng từ. Kiểm thiết bị không thuộc M1 - M4.

| Gói | Nội dung mua | Dự toán (đ) | Cộng dồn (đ) | Tuần / cổng |
|---|---|---:|---:|---|
| M1 | Bộ chạy được đầu tiên: 1 bo ESP32-S3 N16 (`265.000`), 1 màn TFT (`105.000`), 1 DS3231 (`44.000`), 1 bộ pad (`130.000`), 1 vỏ in 3D (`96.000`), cộng 2 nút bấm bệt BN16HF (`60.000`) | 700.000 | 700.000 | W48, trước `30-11`, cổng SG2 |
| M2 | 2 bo ESP32-S3 N16 cho máy QA và máy dự phòng | 530.000 | 1.230.000 | W49 |
| M3 | 2 bộ pad (`260.000`) + 4 nút bấm bệt BN16HF (`120.000`) | 380.000 | 1.610.000 | W49 |
| M4 | Màn TFT, DS3231, vỏ in bản thứ hai (`245.000`); 2 MPR121 (`50.000`) chỉ mua khi cổng SG3 ngày `06-12` cần bậc cứu | 295.000 | 1.905.000 | W50 |

Các gói sau không phải gói mua. Bộ 1 của M1 đi thẳng tới Giang kèm một dòng biên nhận ở sheet `Ban_Giao_Thiet_Bi`, và Giang bật nguồn nó ở gói G1. M6 kiểm nhận hàng của M2 - M4 rồi điền cột `Tình trạng`.

| Gói | Việc | Tuần |
|---|---|---|
| M5 | Thử pad lá đồng, đo trễ chạm trên bo 2 | W49 |
| M6 | Kiểm nhận bộ 2 và 3, gắn mã thiết bị, bàn giao | W50 |
| M7 | Nghiệm thu N1 đến N8 trên bench | W51 |
| M8 | Biên bản QA và gate tiền bàn giao | W51 |

*(Bảng gói tính theo giá kiểm 29-11: bo bản N16 giá 265.000 đ, chốt 02-12-2026, thay cho N16R8 giá 295.000 đ của bảng trần; màn TFT 105.000 đ.)*

## 2. Cấu trúc thư mục

- `bom_and_expenses.xlsx` - File Excel chính gồm 5 sheet có công thức tự tính:
  1. `Tong_Quan`: Dashboard tự động cộng tổng đã chi, số tiền còn lại trong trần `2.000.000 đ`, cảnh báo vượt trần, tiến độ theo bốn gói M1 - M4 và bảng quyết toán 4 người.
  2. `BOM_Ke_Hoach`: Bảng linh kiện chuẩn theo báo cáo Chương 3, có cột `Gói mua` (ví dụ `M1 -> M2` cho bo ESP32-S3), tự động đối chiếu số lượng đã mua so với trần.
  3. `Nguon_Cung`: Sheet căn giá. Mỗi dòng BOM-01 đến BOM-08 có chỗ cho hai báo giá (shop, link, giá, ngày kiểm). Cột `Giá chọn` tự lấy giá thấp nhất trong các giá đã điền. Mỗi dòng cần đủ hai báo giá trước khi đặt hàng. BOM-03 có sẵn trong bo nên không cần báo giá.
  4. `Chi_Phi_Hoa_Don`: Sổ ghi từng lần mua hàng (gói mua `M1` - `M4` hoặc `Phát sinh`, đơn giá thực tế, phí ship, người trả tiền, tên file ảnh hóa đơn).
  5. `Ban_Giao_Thiet_Bi`: Theo dõi ai đang giữ bo ESP32-S3, màn hình, cảm biến nào (Giang bàn hàn / Minh bàn QA / dự phòng demo). M1 ghi biên nhận bộ 1, M6 kiểm nhận bộ 2 và 3 rồi điền cột `Tình trạng`.
- `invoices/` - Lưu **ảnh chụp hóa đơn, bill chuyển khoản, ảnh đơn Shopee/Hshop** làm chứng từ quyết toán.
- `photos/` - Lưu ảnh chụp thực tế linh kiện lúc nhận hàng hoặc bàn giao cho Giang/Bảo/Hưng.

Sheet `Nguon_Cung` đã điền sẵn ba báo giá kiểm ngày 29-11-2026 (nguồn `Presentation/Report/refs/hardware.bib`). Giá 1 của BOM-01 là bản N16R8 (`295.000 đ`, hshop.vn), còn bản N16 giá `265.000 đ` vì nhóm chưa chốt bản. BOM-02 là `105.000 đ` (hshop.vn, đã gồm VAT). BOM-08 là `30.000 đ` (linhkiendientu.vn). Các ô còn lại để trống cho Minh điền.

## 3. Quy trình mỗi gói mua

1. **Căn giá:** Mở `bom_and_expenses.xlsx` -> sheet `Nguon_Cung`. Với mỗi dòng thuộc gói, điền báo giá của ít nhất hai shop (shop, link, giá, ngày kiểm). Cột `Giá chọn` cho biết giá thấp nhất.
2. **Đặt hàng:** Mua ở shop có giá chọn và giữ số lượng trong trần của `BOM_Ke_Hoach`.
3. **Lưu chứng từ:**
   - Đặt ảnh hóa đơn vào `Code/procurement/invoices/` theo mẫu `YYYY-MM-DD_INV-001_<ten-shop>_<mon-chinh>.jpg` (xem thêm `invoices/README.md`).
   - Điền 1 dòng vào sheet `Chi_Phi_Hoa_Don`: mã đơn (`INV-001`, `INV-002`...), cột `Gói mua` (`M1` - `M4`), mã BOM, số lượng, đơn giá, phí ship và tên file ảnh hóa đơn. Sheet `Tong_Quan` và `BOM_Ke_Hoach` sẽ tự cập nhật.
   - Đặt ảnh nhận hàng vào `Code/procurement/photos/`.

Sau mỗi gói, nhắn 1 bài ngắn lên Google Docs Team Feed (gắn `poster: M`, `wp: [M1]`, với `M1` đổi theo gói vừa xong). Khi đưa linh kiện cho Giang hoặc nhóm, ghi vào sheet `Ban_Giao_Thiet_Bi`; việc kiểm thiết bị thuộc gói M6, còn bộ 1 được Giang bật nguồn ở gói G1.
