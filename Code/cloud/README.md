# Cloud Backend: Supabase (`Code/cloud/`)

Nguồn tổng hợp từ `zangdo/haitay` (commit `92a9e94`). Thư mục này chứa schema và dữ liệu mẫu cho Supabase, backend của web dashboard.

## File

- `schema.sql`: lược đồ Supabase gồm bảng, khóa chống trùng `(device, seq)`, chính sách RLS và hàm đồng bộ giao dịch.
- `du-lieu-mau.sql`: 45 ngày dữ liệu giả lập cho tài khoản trình diễn `demo`.

## Thiết lập nhanh

1. Tạo dự án trên [supabase.com](https://supabase.com).
2. Mở SQL Editor, dán toàn bộ `schema.sql` và bấm Run.
3. Vào Authentication > Sign In / Providers, tắt Confirm email.
4. Vào Project Settings > API, chép Project URL và khóa publishable vào `Code/web/config.js`. Không dùng khóa secret hay service_role.
5. Tùy chọn demo: tạo tài khoản `demo` trên web rồi chạy `du-lieu-mau.sql` trong SQL Editor.
