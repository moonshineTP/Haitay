# Bàn giao cứng (`code/src/build/`)

Mỗi lần bàn giao tạo một thư mục mới, và thư mục đó giữ nguyên sau khi commit. Nhờ vậy bench và QA luôn chạy đúng bản đã kiểm, còn bản sửa lỗi đi vào một thư mục mới đặt cạnh bản cũ.

- Tên thư mục: `<dd-mm>-<module>-<phiên bản>`, ví dụ `06-12-firmware-0.1.0`.
- `MANIFEST.md` trong mỗi thư mục ghi commit nguồn, người dựng, ngày giờ (+07), SHA-256 từng tệp, lệnh nạp hoặc lệnh chạy, và cổng mà bản này phục vụ (SG3 đến SG5).
- Git theo dõi thư mục này, kể cả tệp `.bin`, dù `.gitignore` bỏ qua mọi thư mục `build/` khác.
- Bản dựng thử trong lúc làm nằm ở `build/` riêng của module; chỉ bản giao cho người khác mới vào đây.
