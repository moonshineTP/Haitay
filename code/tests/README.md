# Nghiệm thu N1 đến N8 (`code/tests/`, Minh phụ trách)

Thư mục này giữ quy trình nghiệm thu cho tám chỉ tiêu N1 đến N8, mỗi chỉ tiêu một tệp nêu dụng cụ, các bước, ngưỡng đạt và số lần lặp. Khi cần chạy tự động, quy trình gọi bench ở `../bench/`, còn kết quả và bằng chứng đi vào `../qa/`.

- Tên tệp theo mã chỉ tiêu, ví dụ `N3-power-cut.md` cho 100 lần cắt điện (`M4`).
- Ngưỡng đạt chép đúng con số của Chương 1, để biên bản QA (`M9`) đối chiếu từng dòng.
- Đây là thư mục kiểm thử chung duy nhất mang tên `tests/`; kiểm thử riêng của một module nằm trong `test/` của module đó, ví dụ `../pc/test/`, `../sim/test/`, `../wokwi/test/`.
