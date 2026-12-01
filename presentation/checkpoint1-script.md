# Kịch bản trình bày Checkpoint 1

Bài nói dài khoảng 12 phút cho 18 trang của `checkpoint1.pdf` (trang 12 và 16 là phiếu chuyển mục), cộng 1 phút demo mô phỏng. Mỗi trang ghi thời lượng và các ý cần nói, còn số liệu đều lấy từ báo cáo `writing/main.pdf`.

| Trang | Nội dung | Thời lượng | Người nói |
|---|---|---|---|
| 1 | Trang bìa | 0:20 | |
| 2 | 1. Giới thiệu dự án | 0:40 | |
| 3 | 2. Vấn đề và người dùng | 0:50 | |
| 4 | 3. Bốn use case | 0:45 | |
| 5 | 3. Core logic | 0:40 | |
| 6 | 3. Phi chức năng | 1:00 | |
| 7 | 4. Kiến trúc bốn lớp | 1:10 | |
| 8 | 4. Luồng đồng bộ | 0:50 | |
| 9 | 5. Thiết bị, chi phí | 0:50 | |
| 10 | 6. Công nghệ | 0:50 | |
| 11 | 7. Tiến độ và nguồn lực | 0:50 | |
| 12 | Phiếu chuyển mục: Mô phỏng (WIP) | 0:00 | |
| 13 | 7. Các phép kiểm tra | 0:40 | |
| (demo) | Chạy mô phỏng | 1:00 | |
| 14 | 7. Tín hiệu, đo giờ, buổi tập | 0:50 | |
| 15 | 7. Wokwi | 0:40 | |
| 16 | Phiếu chuyển mục: Phân công và dự tính | 0:00 | |
| 17 | 8. Phân công, khó khăn | 0:50 | |
| 18 | Cảm ơn | 0:10 | |
| | **Tổng** | **12:55** | |

## Từng trang

**Trang 1. Bìa (0:20)**
- Chào thầy và các bạn, nhóm Hai Người trình bày dự án Haitay, thiết bị bấm giờ speedcubing.

**Trang 2. Giới thiệu dự án (0:40)**
- Haitay là bộ bấm giờ hai pad theo kiểu Stackmat: đặt hai tay để sẵn sàng, nhấc tay để chạy, đặt lại để dừng.
- Thiết bị tự lưu mọi lượt solve, tính Ao5, Ao12, Ao100, rồi đồng bộ qua Bluetooth LE sang máy tính.
- Nhóm có bốn thành viên như trong bảng; khẩu hiệu là "Đo từng giây, thấy từng tiến bộ".

**Trang 3. Vấn đề và người dùng (0:50)**
- Stackmat G5 không tự lưu lịch sử, và nối nó với csTimer bằng dây cáp hay gặp trục trặc.
- Vì vậy người chơi muốn thấy tiến bộ phải tự nhập, tự tính Ao5, Ao12, Ao100.
- Người dùng chính là người tự luyện tại bàn; thiết bị cũng hỗ trợ nhiều người dùng chung nhờ chuyển user, còn PIN trên máy tính là tùy chọn.
- Haitay là timer luyện tập, bổ trợ cho timer thi đấu.
- Hướng mở rộng: kiểm định kết quả giải câu lạc bộ 10 đến 200 người, các trạm gửi kết quả qua broker với độ trễ thấp sau mỗi lượt giải. Nói rõ đây chỉ là hướng mở rộng, không thêm use case hay yêu cầu.

**Trang 4. Bốn use case (0:45)**
- Mỗi use case là một nhu cầu của người dùng, đặt tên theo động từ cộng tân ngữ; tác nhân chính là Người chơi, tác nhân phụ là Người chơi kế tiếp.
- UC1 Bấm giờ lượt giải (trên thiết bị): giữ tay, bấm giờ, chọn OK, +2, DNF, xem Ao, sửa lượt cũ, mở session mới.
- UC2 Theo dõi tiến bộ là dashboard tương tác trên máy tính; UC3 Sao lưu lịch sử luyện tập đồng bộ thiết bị và máy tính, rồi lưu dài hạn theo người dùng.
- UC4 Chuyển thiết bị cho người khác luôn gồm UC3: chỉ xóa thiết bị sau khi đã sao lưu.
- Dòng nhỏ trong mỗi hình elip ghi mã F1 đến F8, đúng 8 chức năng của Chương 1; Smart Cube là tùy chọn, ngoài phạm vi.

**Trang 5. Core logic: máy trạng thái bấm giờ (0:40)**
- Đặt hai tay lên hai pad, giữ đủ 1,5 giây thì Sẵn sàng; nhả sớm thì quay về Chờ, chống chạm nhầm.
- Nhấc ít nhất một tay thì đồng hồ chạy (mốc t0), đặt lại hai tay thì dừng (mốc t1), rồi chọn OK, +2 hoặc DNF.
- Chống nảy cần ba mẫu ổn định, nhưng mốc giờ lùi về mẫu đầu tiên, nên không cộng thêm độ trễ.
- Chỉ vào dải năm đồng hồ dưới sơ đồ: pad cam là đang chạm, pad trắng là chưa chạm; đèn đỏ khi đang giữ, đèn xanh khi đã giữ đủ 1,5 giây.
- Ở hình Chạy, hai đèn chuyển sang màu vàng vì đồng hồ đang tính giờ; chỉ cần nhả một pad là giờ đã chạy.
- Ba mốc trên dải hình: t_reg là lúc hai pad cùng chạm, từ đó giữ đủ 1,5 giây thì sẵn sàng; t0 là lúc nhả pad, t1 là lúc chạm lại.
- Kết quả một lượt là đoạn tô cam từ t0 đến t1; đoạn giữ trước đó chỉ để vào thế sẵn sàng.

**Trang 6. Phi chức năng (1:00)**
- Tám chỉ tiêu N1 đến N8, mỗi chỉ tiêu có con số và cách kiểm chứng.
- N1 tách hai con số về thời gian: độ phân giải dưới 1 ms và độ trễ phát hiện chạm 2 đến 10 ms.
- Toàn vẹn dữ liệu (N3): 0 bản ghi đã chốt bị mất qua 100 lần cắt điện, 0 mất và 0 trùng khi rơi Bluetooth.
- Ba chỉ tiêu sử dụng N4, N5, N6 theo dự báo tải của trưởng nhóm: bộ nhớ chịu 5 buổi chưa đồng bộ, dự báo 315 lượt, thiết kế 512 lượt (N4); một lượt giải dài tới 60 phút không tràn bộ đếm (N5); chạy trọn buổi 210 phút bằng sạc dự phòng và thử bền 24 giờ (N6). Nói rõ 315 là dự báo, nhóm sẽ đối chiếu bằng thử nghiệm.

**Trang 7. Kiến trúc bốn lớp (1:10)**
- Lớp cảm nhận: hai pad lá đồng nối kênh chạm của ESP32-S3; firmware đo giờ, ghi nhật ký vào flash trong chip, giữ giờ bằng DS3231.
- Chặng thiết bị tới gateway là Bluetooth LE, dịch vụ GATT: notify bản ghi, write lệnh.
- Gateway là bridge Python dùng bleak, gửi HTTP/REST JSON tới dịch vụ FastAPI chỉ nghe trên 127.0.0.1; dữ liệu nằm trong SQLite.
- Dashboard web truy vấn bằng REST và nhận báo dữ liệu mới qua SSE; ba lớp trên cùng chạy trên máy tính người chơi.

**Trang 8. Luồng đồng bộ (0:50)**
- Thiết bị lưu trước, gửi sau: mỗi khung LOG mang 11 bản ghi 16 byte.
- Máy tính chỉ gửi ACK sau khi SQLite COMMIT, nên thiết bị không bao giờ xóa thứ máy tính chưa lưu.
- Gửi lại không tạo bản sao nhờ khóa chính (device_id, seq).

**Trang 9. Thiết bị, chi phí (0:50)**
- Tổng vật tư 1.775.000 đồng là trần mua, không phải danh sách phải mua hết: mỗi loại đã cộng một bản, mọi linh kiện có tối đa hai bản; bo ESP32-S3 và bộ pad có tối đa ba bản vì hỏng một trong hai thì không đo giờ được. Trần tiền là 2.000.000 đồng. Dòng có dấu sao là ước lượng.
- MPR121 là linh kiện cứu trong nhánh lá đồng. Nút bấm bệt là phương án thay thế của pad, mua thêm 180.000 đồng từ khoảng dư.
- Theo giá kiểm ngày 29-11 (TFT 105.000, bo bản N16 265.000), nhóm dự kiến mua 1.905.000 đồng, vẫn dưới trần tiền.
- Tính riêng một bộ và bỏ MPR121, một bộ hoàn chỉnh khoảng 650.000 đồng, mua trước; Stackmat G5 giá 900.000 đến 950.000 đồng và không lưu lịch sử.
- Lợi ích chính: không nhập tay từ lượt solve tới biểu đồ, dữ liệu ở lại máy người chơi.

**Trang 10. Công nghệ (0:50)**
- Bluetooth LE vì thiết bị và máy tính cách vài mét, mỗi buổi chỉ vài KB, máy tính có sẵn bộ thu. Wi-Fi là phương án thay thế, dùng chung khung và ACK với Bluetooth LE; Zigbee không chọn.
- Nhật ký trên flash trong chip vì không tốn linh kiện, mua đâu cũng có, và ghi thêm cùng CRC giữ bản ghi khi rút cáp; HTTP/REST thay MQTT vì PUBACK chỉ báo broker đã nhận, chưa báo cơ sở dữ liệu đã lưu.
- SQLite vì dữ liệu vài MB, cần quan hệ và khóa chống trùng; SSE vì dashboard chỉ cần nhận một chiều.

**Trang 11. Tiến độ và nguồn lực (0:50)**
- Nhóm đã xong phần đặc tả bài toán, ba chương, đặt trên GitHub.
- Bốn cột mốc là thiết bị, giao thức, cơ sở dữ liệu, giao diện; khung xanh là phần đã chạy trong mô phỏng.
- Khung xám là phần chưa có kèm bước đi đầu tiên: mô phỏng Wokwi, học GATT qua prototype, đọc tài liệu FastAPI, dựng wireframe trên dữ liệu giả.

**Trang 12. Phiếu chuyển mục Mô phỏng (0:00)**
- Trang chỉ có tiêu đề mục; không cần nói, chuyển ngay sang trang 13.

**Trang 13. Các phép kiểm tra (0:40)**
- Lần chạy 13/11/2026 đạt cả 17 phép kiểm tra.
- Đọc nhanh T1, S2, S3: sai lệch trung bình −0,01 ms, rơi Bluetooth không mất không trùng, 100 lần cắt điện không mất bản ghi đã chốt. Nói rõ: S3, S5 dùng mô hình ghi từng byte, chưa mô phỏng xóa sector flash.
- Chuyển sang demo.

**Demo mô phỏng (1:00)**, xem mục dưới.

**Trang 14. Tín hiệu, đo giờ và buổi tập (0:50)**
- Hàng trên là một lần giải Rubik, hàng dưới là một buổi tập 210 phút. Mọi số trên trang đến từ bộ mô phỏng chạy với seed cố định.
- Trên trái: trên 0,60 tính là chạm, dưới 0,40 tính là nhả, ở giữa thì giữ trạng thái trước. Giữ hai tay 1,5 giây thì sẵn sàng, nhấc tay thì bắt đầu tính, đặt hai tay lại thì dừng; lượt này giải 4,353 giây. Nếu chỉ có một ngưỡng, lượt này không bắt đầu được.
- Trên phải: một cạnh chạm cần ba mẫu 1 ms ổn định mới được xác nhận, rồi mốc giờ ghi lùi về mẫu đầu; qua 400 lần giải giả lập, lệch giờ thật tối đa 7 ms, độ lệch chuẩn 3,26 ms.
- Dưới trái: hai người chơi giải 63 lượt trong 210 phút, đúng dự báo 63 lượt mỗi buổi. Thiết bị đồng bộ ba lần, xóa một sector lúc rảnh, và xóa phần của người đầu khi đổi người sau ACK. Lần rút cáp giữa lúc ghi chỉ mất lượt đang ghi dở; mọi bản ghi đã chốt còn nguyên, và cuối buổi không còn bản nào chưa đồng bộ.
- Dưới phải: theo mô hình dòng của từng trạng thái, buổi 210 phút tốn khoảng 607 mAh và sạc dự phòng còn 79% dung lượng dùng được. Ngay cả ở cận trên 365 mA, buổi tập tốn khoảng 1.280 mAh và sạc còn 56%. Dưới 90 mA, sạc có thể tự ngắt.
- Câu cuối trang: dữ liệu Stub mô phỏng 90 ngày, 3.443 lượt giải của một Profile, đủ để trải nghiệm hai use case đầu tiên.

**Trang 15. Wokwi (0:40)**
- Mạch dựng lại trên breadboard cho khớp bảng vật tư: ESP32-S3, TFT màu đứng thay ST7789, DS1307, hai pad và bốn nút. Hai pad là nút nhấn, vì trang tài liệu Wokwi ghi Bluetooth chưa được cài đặt và không nhắc tới cảm ứng điện dung.
- Lần chạy 2 ngày 30-11: một lượt giải thật đo 5,366 s và được chốt ngay lúc dừng; phạt +2 chọn sau đó thành bản ghi sửa, nên màn hình hiện 5,36+2 và Last 7,36.
- 4 dòng `REC`, 0 lỗi CRC; `wokwi_ingest.py` nạp đúng 1 hàng vào SQLite.
- Một nút nâng cả hai pad, nên một bàn tay chạy trọn lượt giải mà không cần tín hiệu lập trình sẵn.
- Link Wokwi công khai: https://wokwi.com/projects/482105817749335041 (mạch của mốc này, cùng nội dung với kho mã).
- Clip dự phòng khi mạng hoặc Wokwi lỗi: `code/wokwi/runs/20261202_run6/haitay_uc1_run6.mp4` (14,4 s, lần chạy 6 ngày 02-12 trên mạch hiện tại, có đèn trạng thái; mọi lần bấm đều đi qua nút trên mạch mô phỏng). Lượt giải đo 10,03 s, phạt +2 thành 12,03 s, còn cú chạm ngắn 0,4 s bị chặn ở mốc giữ 1,5 s.
- Nếu bấm trực tiếp trên Wokwi: giữ BOTH PADS thì màn hình hiện `ARMING` cùng chữ `HOLD` vàng, quá 1,5 s thành `READY` cùng `GO!` xanh; nhả để chạy, bấm lại để dừng ở `STOPPED`.
- PENALTY chỉ nhận khi màn hình còn hiện `STOPPED`, và đi vào log thành bản ghi sửa vì lượt đã chốt lúc dừng. Sau khi dừng, nhả nút rồi mới vào lượt mới được; giữ liền tay sẽ không vào lượt, vì thiết kế chặn tay vừa dừng khởi động nhầm lượt sau.
- Bấm SYNC thì cổng nối tiếp in lại các dòng `REC` rồi `# sync done unsynced=1`: bản ghi vẫn được giữ vì chưa có máy tính xác nhận, và đó là quy tắc đang chạy chứ không phải lỗi. Gõ `ACK 1` vào cổng nối tiếp, thay cho máy tính, thì dòng `# ack seq=1 unsynced=0` hiện ra và ô nhớ được giải phóng. Sau nhiều lượt, gõ seq của lượt cuối.

**Trang 16. Phiếu chuyển mục Phân công và dự tính (0:00)**
- Trang chỉ có tiêu đề mục; không cần nói, chuyển ngay sang trang 17.

**Trang 17. Phân công, khó khăn (0:50)**
- Phân công theo sổ 36 gói việc, mỗi người 8 đến 10 gói. Hưng giữ vai trưởng nhóm, đặc tả, mô phỏng và dashboard (10 gói); Giang làm firmware: mạch, đo giờ, vòng flash, GATT, adapter Wi-Fi (9 gói).
- Bảo làm phía máy tính: bridge BLE, ingest, API, SQLite, đồng bộ, và tối ưu bench tích hợp (9 gói). Minh mua trước, kiểm sau: bốn gói đầu chỉ căn giá, đặt hàng và lưu chứng từ, rồi kiểm thiết bị, thử pad, đo trễ chạm, nghiệm thu N1 đến N8 và gate bàn giao (8 gói). Mỗi gói làm xong trong 90 phút.
- Kho mã chung github.com/moonshineTP/Haitay, nhánh riêng, xem chéo trước khi hợp nhất.
- Khó khăn và rủi ro lớn nhất: xóa sector flash phải đợi lúc rảnh, Bluetooth LE dễ trễ tiến độ, đo trễ tuyệt đối cần thiết bị tham chiếu, cảm biến chạm có thể kích hoạt sai khi tay ẩm.

**Trang 18. Cảm ơn (0:10)**
- Cảm ơn thầy và các bạn, nhóm sẵn sàng nhận câu hỏi.

## Demo mô phỏng (1 phút)

Chuẩn bị trước khi lên: mở terminal ở thư mục `Haitay/`, phóng to chữ, chạy thử một lần để chắc máy có matplotlib.

1. Gõ lệnh, vừa chạy vừa nói "toàn bộ luồng từ cú chạm tới SQLite chạy trong một lệnh, hạt giống cố định":
   ```bash
   python -I code/sim/test/run_scenarios.py
   ```
2. Khi kết quả hiện ra, chỉ vào dòng tổng `17/17` và ba dòng T1, S2, S3.
3. Mở `code/sim/out/results.json` nếu thầy muốn xem số liệu thô, rồi chuyển sang trang 14.
4. Phương án dự phòng: nếu máy lỗi, chiếu trang 13 và 14. Trang 13 lấy từ lần chạy 13/11/2026, còn bốn hình trang 14 do `python -I scripts/slide_figs.py` vẽ ngày 30/11/2026 với hạt giống cố định.
