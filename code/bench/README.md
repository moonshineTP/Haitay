# Bench tích hợp (`code/bench/`, Bảo phụ trách)

Bench là chỗ phần mềm gặp phần cứng thật: nạp firmware lên bo, nối dịch vụ máy tính với thiết bị, rồi chạy cả chuỗi từ cú chạm tới SQLite. Bảo dựng và tối ưu bench ở gói `B9`, còn mọi phép thử và QA thuộc Minh, viết ở `../tests/` và lưu kết quả ở `../qa/`.

- Nạp bản firmware lấy từ `../src/build/` và đọc log serial của thiết bị.
- Điều khiển pad bằng relay hoặc GPIO, để cú chạm lặp lại được mà khỏi bấm tay.
- Một lệnh chạy cả chuỗi thiết bị, bridge, API và SQLite rồi xuất log, để phép thử của Minh đọc thẳng từ log đó.
- Tối ưu nghĩa là mỗi lượt chạy nhanh hơn, lặp lại được và ít thao tác tay hơn, nhờ vậy gói `M7` gói gọn trong 90 phút công sức.
