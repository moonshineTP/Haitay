# Kho ảnh Hóa đơn & Chứng từ (`code/procurement/invoices/`)

Thư mục này lưu toàn bộ ảnh hóa đơn mua linh kiện, ảnh màn hình đơn Shopee/Hshop/LinhKienDienTu và biên lai chuyển khoản làm căn cứ quyết toán cho **Minh (`M`)**.

## Quy ước đặt tên file

```text
YYYY-MM-DD_INV-XXX_<shop>_<mo-ta-ngan>.<jpg|png|pdf>
```

**Ví dụ:**
- `2026-11-30_INV-001_hshop_esp32s3-tft-ds3231.jpg`
- `2026-11-30_INV-002_linhkiendientu_2x-bn16hf.png`
- `2026-12-03_INV-003_shopee_la-dong-day-cam.jpg`

## Lưu ý nhỏ

- Tên file trong thư mục này cần khớp với cột **`File ảnh hóa đơn`** ở sheet `Chi_Phi_Hoa_Don` trong `../bom_and_expenses.xlsx`.
- Ảnh chụp cần thấy rõ: **ngày mua**, **danh sách món**, **phí vận chuyển (nếu có)** và **tổng tiền thanh toán**.
- Có thể che thông tin nhạy cảm (số tài khoản đầy đủ, địa chỉ nhà riêng) trước khi đẩy lên Git.
