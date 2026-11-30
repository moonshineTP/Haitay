# Bench tích hợp (`code/bench/`, Bảo phụ trách)

Bench là chỗ phần mềm gặp phần cứng thật: nạp firmware lên bo, nối dịch vụ máy tính với thiết bị, rồi chạy cả chuỗi từ cú chạm tới SQLite. Bảo dựng bench cùng các phép kiểm tích hợp, và Minh dùng chúng khi chạy nghiệm thu ở `../tests/`.

- Nạp bản firmware lấy từ `../src/build/` và đọc log serial của thiết bị (`B4`).
- Điều khiển pad bằng relay hoặc GPIO, để cú chạm lặp lại được mà khỏi bấm tay.
- Phép kiểm tích hợp đầu cuối đi qua thiết bị, bridge, API và SQLite; mỗi phép trả đạt hoặc không đạt cùng log.
- Log và số đo của các lần chạy được Minh lưu ở `../qa/`.
