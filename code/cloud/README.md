# Cloud Backend — Supabase (`code/cloud/`)

Nguồn tổng hợp từ `zangdo/haitay` (commit `b51c769`).

## File

- `schema.sql` — Lược đồ cơ sở dữ liệu Supabase (bảng, khóa chống trùng `(device, seq)`, chính sách RLS và hàm đồng bộ giao dịch).
- `du-lieu-mau.sql` — 45 ngày dữ liệu giả lập cho tài khoản trình diễn `demo`.

## Thiết lập nhanh

1. Tạo dự án trên [supabase.com](https://supabase.com).
2. Mở **SQL Editor**, dán toàn bộ `schema.sql` và bấm **Run**.
3. Trong **Authentication > Sign In / Providers** (khung User Signups): tắt **Confirm email**.
4. Vào **Project Settings > API**, chép Project URL và khóa `publishable` (không dùng khóa `secret` / `service_role`) vào `code/web/config.js`.
5. (Tùy chọn demo) Tạo tài khoản `demo` trên web, sau đó chạy `du-lieu-mau.sql` trong SQL Editor.
