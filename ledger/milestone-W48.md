# Handoff Packet: Mốc W48 đặc tả Haitay

Mốc tuần W48, kế hoạch v2 lập 09:20 +07 và được trưởng nhóm duyệt 09:32 +07 ngày 29-11-2026, mã chạy G6, cổng SG1 Đặc tả. Phạm vi ghi: `Haitay/writing/`, `Haitay/ledger/`, `Haitay/scripts/`, `Haitay/.jidoka/`, các `AGENTS.md`, và sửa tối thiểu `Haitay/presentation/`. Hạn: 24:00 +07 ngày 29-11-2026.

Chú giải: WP là gói việc (work package). Cổng (gate) là điểm nghiệm thu có tiêu chí đo được. Wave là một đợt tối đa ba agent chạy song song trên các tệp rời nhau. Sub-session là một agent con giữ đúng một gói việc. Cửa 1-Way là quyết định khó đảo, cửa 2-Way là quyết định đổi được rẻ. Rung L0 đến L4 là bậc chặt chẽ của Perlis, từ hiện tượng đến tiên đề. Happy path là đường chính dự kiến chạy được; alternative là phương án thay thế sống song song và dùng chung hợp đồng giao tiếp với đường chính.

## Context

Nhóm đã đồng thuận slide Checkpoint 1, còn report đang lệch slide ở bốn điểm và thiếu khung chương theo ý trưởng nhóm. Vì nhóm mới làm lần đầu, mạch báo cáo đi từ lõi tối thiểu rồi mới dựng đặc tả từ trên xuống, đúng tinh thần Perlis số 52. Kết quả của mốc này là ba chương đầu hoàn chỉnh có trích dẫn, chương 4 và 5 có giàn giáo, sổ gói việc cho bốn thành viên, và slide chỉ đổi đúng những dòng cần đổi.

| Lệch | Hiện trạng đã kiểm | Hướng xử lý |
|---|---|---|
| 1. Trần mua | Bảng BOM 1,775,000 đ đã là mức +1 mỗi loại (commit `f5a79ac`), nhưng slide trình bày như danh sách phải mua | Gọi đúng tên là trần số lượng; thêm trần tiền 2,000,000 đ |
| 2. IoT so với nhúng | `chap1.tex` tả thiết bị cá nhân, chưa lập luận IoT | Lập luận theo bài giảng Ch1 tr. 6, 8, 11; giải đấu là hướng mở rộng |
| 3. Khung chương 3 | `chap3.tex` 1,047 dòng kiểu OOAD, `chap5.tex` là kế hoạch | Dời nhà nội dung, viết mới bốn mục |
| 4. Trích dẫn | 0 lệnh `\cite`; 88 phát biểu, 28 có nguồn khớp, 38 thiếu | `natbib` với BibTeX, mỗi mục được tải kiểm trong phiên |

Ba lệch phát hiện thêm khi khảo sát: `chap2/device.tex:125-140` vẫn chọn FRAM dù quyết định nhóm đã bỏ từ 13-11; `chap1.tex:148` ghi ngược thứ tự tay của Stackmat; `writing/AGENTS.md` ghi sai rằng chương 3 đến 5 bị comment.

## Root Bottleneck & Current State

- **Objective:** `writing/main.pdf` có chương 1 đến 3 hoàn chỉnh ở rung L2, chương 4 và 5 dời nhà xong ở rung L2, slide đồng bộ, cổng G6 đóng.
- **Critical Path Bottleneck:** khóa bộ yêu cầu 8 chức năng và 8 phi chức năng, vì chương 1, chương 3 và slide đều tiêu thụ nó.
- **Last Verified State:** nhánh `master` sạch tại `dabc7f9`; `main.pdf` 60 trang; `checkpoint1.pdf` 19 trang; TeX Live 2025 có `latexmk` và `bibtex`; Edge và gói `markdown` của Python sẵn sàng cho đường dựng PDF từ markdown.

## Locked Invariants (Do Not Break)

| ID | Rung | Invariant / Symbol / Boundary | Verification Check |
|---|---|---|---|
| `I1` | L1 | Phạm vi xây dựng: một thiết bị, một máy tính, cục bộ, 4 use case | grep: 0 lần xuất hiện UC5, F9, cloud như phần đã làm |
| `I2` | L1 | Giải đấu 10 đến 200 người chỉ là hướng mở rộng: gửi kết quả qua broker với độ trễ thấp sau mỗi lượt (lời slide 30-11), kiểm định quản lý, không phát giờ trực tuyến, minh chứng bằng vài máy ảo và một bộ thật | Một đoạn ở mục 3.2, một dòng trên slide |
| `I3` | L1 | Không tuyên bố hợp lệ thi đấu WCA | grep "hợp lệ", "WCA chấp thuận" |
| `I4` | L2 | Yêu cầu: đúng F1 đến F8 và N1 đến N8, bằng nhau, mỗi N có số, đơn vị, cách kiểm chứng | Đếm trong `chap1`, bảng truy vết, slide |
| `I5` | L2 | Slide chỉ đổi các dòng trong bảng "Sửa slide tối thiểu"; vẫn 19 trang | `git diff --stat`, `pdfinfo` |
| `I6` | L2 | Khối dời nhà giữ nguyên văn và nhãn; mỗi `\label` cũ có đúng một bản | Kiểm kê nhãn trước và sau |
| `I7` | L2 | BOM: bảng hiện tại là trần số lượng (đã +1 mỗi loại), tổng 1,775,000 đ; trần tiền 2,000,000 đ; một bộ chạy được 650,000 đ mua trước | Cộng lại ở report, slide, sổ tra cứu |
| `I8` | L2 | Mọi mục thư mục tham khảo được tải kiểm trong phiên; mỗi mục ghi ngày truy cập trong `note` và điều đã đối chiếu trong trường `verified` | Đếm mục thiếu `verified` bằng 0 |
| `I9` | L2 | Quy tắc ngôn ngữ của `AGENTS.md`: không gạch dài, không từ cấm, văn tiếng Việt tự nhiên | grep và `viet-ai-humanizer` |
| `I10` | L2 | Mỗi người tối đa 10 WP cả dự án và tối đa 4 WP mỗi tuần; mỗi WP làm xong trong 90 phút (luật của trưởng nhóm ngày 30-11) | Đếm trong sổ gói việc |
| `I11` | L1 | Quy trình lai là Agile-Stage-Gate: cổng trùng mốc môn học, sprint 1 tuần (chọn 28-11) | Mục 3.5 nêu đúng tên và có nguồn |
| `I12` | L2 | "Turn" là một lượt giải, dài tới 3,600 s; mốc giờ tính bằng số 64 bit | Dòng N5 và mục quyết định nhóm |
| `I13` | L2 | Dự báo tải của trưởng nhóm: trung bình 200 s mỗi lượt trên phân phối lệch phải, buổi 210 phút bằng sạc dự phòng. Suy ra 63 lượt mỗi buổi và 315 lượt cho 5 buổi. Sức chứa 512 lượt chưa đồng bộ và vòng flash 12 KB giữ nguyên | Dòng N4; phép tính 12,600 / 200 = 63 |
| `I14` | L2 | Pad: happy path là lá đồng cảm ứng, alternative là nút bấm bệt. Prototype UC1 dựng trên nút bấm bệt trước, lá đồng thử song song; chốt loại pad tại SG3 | Thang pad ở `chap3/preop.tex`; bảng cảm biến ở `chap2/device.tex` |
| `I15` | L1 | Mỗi khe rủi ro có đúng một alternative sống cùng happy path trong kế hoạch. Alternative phải đối xứng component, thay thế được, và có sẵn ít nhất adapter khi Checkpoint 2 yêu cầu. Truyền thông: Bluetooth LE là happy path, Wi-Fi là alternative. Hướng đã đánh dấu không phù hợp thì bỏ | Bảng "Mẫu happy path và alternative"; mỗi alternative có WP mang adapter |

Các dòng `I2`, `I4`, `I7`, `I11`, `I12`, `I13`, `I14`, `I15` sửa mục "Team decisions" của `Haitay/AGENTS.md`, và trưởng nhóm đã duyệt các sửa đổi này cùng kế hoạch.

## Open Decisions (Typed Doors)

Ba quyết định còn mở đều là cửa 2-Way và đã có giá trị mặc định, nên Wave 1 chạy được ngay.

| ID | Decision | Rung | Door | Disposition | Default / Kill Criterion |
|---|---|---|---|---|---|
| `D1` | Trích dẫn: `natbib` với BibTeX đơn giản (chọn 29-11) | L2 | 2-Way | BOUNDED | Default: `\usepackage[numbers,sort&compress]{natbib}` và kiểu `unsrtnat`; tên tiếng Việt bọc trong ngoặc nhọn; lùi về `bibtexu` nếu dấu tiếng Việt bị vỡ |
| `D2` | Ngày và yêu cầu của Checkpoint 2 | L2 | 2-Way | BOUNDED | Default: trùng cổng SG3 06-12 và có yêu cầu tính sẵn sàng; sửa một ô Gantt |
| `D3` | Git và GitHub: commit theo wave trên nhánh `spec/ch1-3`, đẩy nhánh và mở PR tự do (trưởng nhóm cho phép 29-11) | L2 | 2-Way | BOUNDED | Default: mỗi commit một ý, thông điệp rõ; merge vào `master` chờ trưởng nhóm |

### Yêu cầu 8+8 (I4)

Bảng này là nguồn duy nhất cho `chap1`, bảng truy vết chương 3 và slide. Mười chức năng cũ gộp hai cặp, mười hai chỉ tiêu cũ cộng ba chỉ tiêu sử dụng mới gộp về tám.

| Mã | Chức năng | Gộp từ | UC |
|---|---|---|---|
| F1 | Đo thời gian | Đo thời gian | UC1 |
| F2 | Lưu trữ cục bộ | Lưu trữ cục bộ | UC1 |
| F3 | Thống kê nhanh | Thống kê nhanh | UC1 |
| F4 | Quản lý lượt solve | Quản lý lượt solve | UC1 |
| F5 | Chuyển user | Chuyển user | UC4 |
| F6 | Đồng bộ thiết bị và máy tính | Kết nối máy tính + Đồng bộ | UC3 |
| F7 | Lưu dài hạn theo người dùng | Sao lưu dài hạn + Quản lý theo người dùng | UC3 |
| F8 | Dashboard tương tác | Dashboard tương tác | UC2 |

| Mã | Chỉ tiêu đo được | Gộp từ |
|---|---|---|
| N1 | Độ phân giải mốc giờ dưới 1 ms; trễ chạm 2 đến 10 ms, sai lệch ±10 ms | N1, N2 cũ |
| N2 | Chạm dưới 1.5 s không sẵn sàng; màn hình 10 lần mỗi giây, đọc ở 60 cm | N3, N8 cũ |
| N3 | 0 bản ghi đã chốt mất qua 100 lần cắt điện; 0 mất, 0 trùng khi rơi kết nối | N4, N5 cũ |
| N4 | Bộ nhớ chịu 5 buổi chưa đồng bộ: dự báo 315 lượt, thiết kế 512 lượt; đồng bộ 512 bản ghi dưới 10 s | N6, N7 cũ + mới |
| N5 | Một lượt giải dài tới 60 phút không tràn bộ đếm, hiển thị đúng | mới |
| N6 | Chạy trọn buổi 210 phút bằng sạc dự phòng qua USB-C 5 V; thử bền 24 giờ | N9, N10 cũ + mới |
| N7 | Thân một thanh; pad còn nhạy sau 10,000 lần chạm | N11 cũ |
| N8 | Module firmware kiểm thử riêng được | N12 cũ |

### Cấu trúc chương sau dời nhà

| Chương | Tên | Nội dung và nguồn |
|---|---|---|
| 1 | Giới thiệu đề tài | Viết lại mô tả với lập luận IoT; bảng F1-F8, N1-N8 đo được; thuật ngữ có nguồn |
| 2 | Phân tích tối thiểu | Giữ 2.1 đến 2.4; sửa FRAM sang vòng flash 12 KB; ghi Wi-Fi và nút bấm bệt là alternative theo `I14`, `I15`; thêm `\cite` |
| 3 | Đặc tả hệ thống | 3.1 Nghiệp vụ cốt lõi (tác nhân, UC, đặc tả UC, hoạt động UC1, mô hình miền, truy vết: từ `chap3.tex:30-148, 188-303`); 3.2 Phạm vi (mới, có hướng mở rộng); 3.3 Kiến trúc tổng thể (từ `:387-490`); 3.4 Đóng góp (mới); 3.5 Quản lý và tiền vận hành (từ `chap5.tex` 5.1, 5.3 đến 5.5, BOM `:497-528`, viết mới quy trình, sổ WP, Gantt, thang tiền khả thi pad) |
| 4 | Thiết kế và tiền triển khai | Logic (`:305-384, 597-629`), dữ liệu (`:631-711, 718-829`), quyết định thiết kế (`:896-1047`, bỏ bảng ablation trùng), mô phỏng và Wokwi (`chap4.tex` cũ), khung prototype UC1, UC2 |
| 5 | Tài liệu kỹ thuật | Bảng chân (`:530-595`), API (`:831-865`), giao diện, an toàn (`:867-893`), kho mã (`chap5.tex` 5.2), khung nhật ký lỗi |

Chương 3 tách thành `chapters/chap3/{business,scope,architecture,contribution,management,preop}.tex` theo đúng mẫu `chap2/`, để mỗi sub-session sở hữu tệp riêng.

### Sửa slide tối thiểu (I5)

| Trang PDF | Sửa |
|---|---|
| 1 | Lỗi gõ "Ứng dụn" thành "Ứng dụng" |
| 3 | Thêm một dòng hướng mở rộng kiểm định giải CLB |
| 4 | Chữ nhỏ trong elip UC2, UC3; "10 chức năng" thành "8 chức năng" |
| 6 | Bảng N1-N12 thành N1-N8, hai cột bốn dòng |
| 9 | Chú thích ghi rõ số lượng là trần mua đã +1 mỗi loại, trần tiền 2,000,000 đ, và nút bấm bệt là pad dự phòng |
| 10 | Dòng Truyền thông: Wi-Fi thành alternative của Bluetooth LE; cáp USB rút khỏi vai dự phòng |

Kịch bản `checkpoint1-script.md` và `ledger/haitay-ledger.tex` chỉ đổi các dòng tương ứng.

## Mẫu gói việc

Mỗi WP là một thẻ tám trường, một chủ, một sản phẩm có đường dẫn. Thẻ dùng chung cho người và cho sub-session, nên sổ gói việc cũng là hợp đồng bàn giao.

| Trường | Quy tắc |
|---|---|
| Mã và tên | Chữ cái chủ + số; tên là động từ + tân ngữ, tối đa 50 ký tự |
| Chủ, người soát | Đúng một chủ; người soát là người tiêu thụ sản phẩm |
| Cổng và tuần | Thuộc một cổng SG, làm trong một tuần |
| Requires | Mã WP hoặc bất biến đã khóa |
| Provides | Đường dẫn tệp sản phẩm |
| Nghiệm thu | Tối đa ba phép kiểm đo được |
| Cỡ | Làm xong trong 90 phút công sức của chủ gói, với agent và công cụ lập trình; lớn hơn thì tách. Thời gian máy tự chạy, như buổi 210 phút hay thử 24 giờ, ghi riêng trong gói |
| Cửa | 1-Way hoặc 2-Way, kèm phương án lùi |

## Mẫu ranh giới Gantt

Ranh giới theo thời gian là bảng người nhân tuần, mỗi ô tối đa 4 mã WP. Ranh giới theo không gian là quyền sở hữu thư mục, để hai người luôn ghi vào hai nơi khác nhau. Bảng sống trong chính tệp mốc này và được vẽ lại ở mục 3.5 của report.

| Người (thư mục) | W48 28-30/11 | W49 01-06/12 | W50 07-13/12 | W51 14-20/12 | Tổng |
|---|---|---|---|---|---|
| Hưng (`writing`, `presentation`, `code/sim`, `code/web`) | H1 H2 H3 H4 | H5 H6 H7 | H8 H9 | H10 | 10 |
| Giang (`code/firmware`, `code/hardware`) | | G1 G2 G3 | G4 G5 G6 G7 | G8 G9 | 9 |
| Bảo (`code/pc`, `code/api`, `code/bench`) | | B1 B2 B3 | B4 B5 B6 B9 | B7 B8 | 9 |
| Minh (`code/tests`, `code/qa`, `code/procurement`) | M1 | M2 M3 M5 | M4 M6 | M7 M8 | 8 |
| Cổng | SG1 Đặc tả 29-11; SG2 Mua đủ 30-11 | SG3 Prototype 06-12 | SG4 Tích hợp 13-12 | SG5 Nghiệm thu 20-12 | |

| Mã | Gói việc | Mã | Gói việc |
|---|---|---|---|
| H1 | Chốt trần mua và thang khả thi của pad | G1 | Lắp mạch theo bảng chân, ghi pinmap |
| H2 | Định vị IoT và khóa yêu cầu 8+8 | G2 | Chạy lõi UC1 của sketch trên bo thật |
| H3 | Dựng chương 3, sắp lại chương 4 và 5 | G3 | Dựng lớp pad hai driver chung một hợp đồng |
| H4 | Thêm trích dẫn, xử lý phản hồi của giảng viên | G4 | Ghi vòng flash có CRC, khôi phục sau cắt điện |
| H5 | Đóng băng hợp đồng v1 và adapter `link` chung | G5 | Dựng GATT: SYNC, ACK, SET_TIME |
| H6 | Sửa bộ mô phỏng: vòng flash, Wi-Fi, thiết bị ảo | G6 | Đo thời gian xóa sector trên bo thật |
| H7 | Dựng dashboard UC2 trên dữ liệu mẫu | G7 | Chuyển user, WIPE sau ACK, giao bản RC |
| H8 | Nối dashboard vào API thật và SSE | G8 | Sửa lỗi QA, đóng băng firmware |
| H9 | Hoàn thiện chương 4 bằng số đo thật | B1 | Thử FastAPI: ingest, SQLite, ACK sau COMMIT |
| H10 | Viết chương 5, slide cuối, video dự phòng | B2 | Thử bleak: đọc GATT từ thiết bị mẫu |
| M1 | Mua bộ chạy được đầu tiên và 2 nút bấm bệt | B3 | Viết API đọc cho dashboard |
| M2 | Mua 2 bo ESP32-S3 cho máy QA và máy dự phòng | B4 | Nối bridge BLE với thiết bị thật |
| M3 | Mua 2 bộ pad và 4 nút bấm bệt | B5 | Gắn session với người dùng, PIN tùy chọn |
| M4 | Mua màn, DS3231, vỏ in bản hai; MPR121 khi cần | B6 | Đẩy cập nhật bằng SSE |
| M5 | Thử pad lá đồng, đo trễ chạm trên bo 2 | B7 | Đóng gói chạy một lệnh, sao lưu và khôi phục |
| M6 | Kiểm nhận bộ 2 và 3, gắn mã thiết bị, bàn giao | B8 | Sửa lỗi QA phía máy tính |
| M7 | Chạy nghiệm thu N1 đến N8 trên bench | B9 | Tối ưu bench tích hợp phần mềm lên phần cứng |
| M8 | Lập biên bản QA, gate tiền bàn giao | G9 | Gắn Wi-Fi vào adapter `link` chung |

Ngày 30-11, trưởng nhóm sắp lại phần của Minh thành 8 gói, vì phần mua cần gói riêng. Bốn gói đầu chỉ mua: căn giá ở ít nhất hai shop, đặt hàng, rồi lưu chứng từ vào `code/procurement/`. Hai gói giữa kiểm thiết bị vừa nhận, còn hai gói cuối chạy nghiệm thu và gate tiền bàn giao. Các phép thử cũ M2 đến M8 (pad, trễ chạm, cắt điện, rơi kết nối, 210 phút, 24 giờ, 60 phút) dồn vào M5 và M7, biên bản cũ M9 thành M8. Bảo nhận thêm B9 để tối ưu bench, còn mọi phép thử và QA vẫn thuộc Minh.

Ngày 02-12, trưởng nhóm duyệt luồng mới cho phần của Giang và cho kiểm lại phần của Minh, vì hai luồng chạy song song và không được chờ nhau hay cùng giữ một bo. Lõi đo giờ đã chạy trong sketch Wokwi, nên G2 chuyển nguyên lõi ấy lên bo thật cùng màn ST7789 và DS3231. Hai gói cũ "Đo lượt giải 60 phút" và "Tính Ao và vẽ màn hình TFT" vì thế bị bỏ: phép đo 60 phút ở lại M7, còn Ao và driver màn hình đi vào G2. Hai chỗ trống nhận lớp pad hai driver (G3) và phép đo thời gian xóa sector trên bo thật (G6), việc mà trước đó chưa gói nào giữ. G6 đứng sau G5, vì thiết bị chỉ xóa sector đã được ACK. Gói giao bản RC gộp vào G7, bởi gói nào bàn giao cũng phải đặt bản dựng vào `code/src/build/` kèm `MANIFEST.md`, nên tổng vẫn là 36 gói.

Bên Minh, M1 ghi biên nhận khi giao bộ 1 cho Giang, nên G1 bật nguồn bộ 1 ngay mà không chờ M5. M5 thử lá đồng và đo trễ chạm trên bo 2, còn M8 chạy lại 12 lượt và kịch bản S2 trên bản đóng băng trước khi ký gate. Ba bo chia như sau: bo 1 thuộc Giang từ W49 đến W51, bo 2 thuộc Minh ở W49 rồi về bench của Bảo từ W50, bo 3 để dự phòng buổi demo. Cũng ngày 02-12, trưởng nhóm dời máy phân tích logic, rơ-le cắt nguồn và ampe kế sang Checkpoint 2, nên phần đo trễ của M5 cùng các số đo của G6 và M7 vào một phụ lục của Checkpoint 2 thay vì ở mốc này.

## Mẫu happy path và alternative

Mỗi khe rủi ro mang hai đường sống song song ngay trong kế hoạch, nên một đường gãy thì nhóm vẫn có máy chạy được. Alternative được chấp nhận khi đạt ba tính chất: đối xứng component (ngồi đúng khe và dùng chung hợp đồng), thay thế được (đổi mà phần còn lại giữ nguyên), và sẵn sàng (có ít nhất adapter khi Checkpoint 2 yêu cầu).

| Khe | Happy path | Alternative | Hợp đồng chung | Adapter tối thiểu và WP mang | Bỏ |
|---|---|---|---|---|---|
| Pad | Lá đồng với kênh chạm của ESP32-S3; MPR121 là linh kiện cứu trong nhánh này | Nút bấm bệt | Cạnh chạm và nhả đã chống nảy, kèm mốc giờ, đi vào cùng máy trạng thái | Lớp `pad` ở G3: driver GPIO và driver cảm ứng sau một giao diện; số đo lá đồng từ M5 | TTP223 |
| Truyền thông | Bluetooth LE qua bridge | Wi-Fi gửi thẳng tới ingest | Cùng khung LOG, cùng `ACK(seq)` sau COMMIT, cùng khóa `(device_id, seq)` | Adapter `link` chung ở H5; BLE ở G5, Wi-Fi firmware ở G9, Wi-Fi mô phỏng ở H6 | Zigbee, LTE-M, NB-IoT, LoRaWAN, RFID, NFC; cáp USB rút khỏi vai dự phòng |
| Trích dẫn | `natbib` với BibTeX | `bibtexu`, rồi `biblatex` với `biber` | Cùng tệp `.bib` và cùng khóa trích dẫn | Hai dòng trong `preamble.tex`, thử ở W0 | |
| Dời nhà chương | Dời từng khối theo bảng cấu trúc chương | Dời cả khối: chương 3 cũ thành chương 4 nguyên vẹn | Nhãn `\label` giữ nguyên, `main.tex` vẫn năm chương | Kiểm kê nhãn của H3 dùng cho cả hai đường | |
| Dựng PDF mốc | Edge không giao diện | Chrome không giao diện | Cùng tệp HTML và cùng cờ `--print-to-pdf` | Danh sách trình duyệt trong `build_md_pdf.py` | pandoc (máy chưa cài) |

Với pad, Giang dựng UC1 trên nút bấm bệt ngay tuần W49, còn Minh thử lá đồng song song theo ngưỡng đạt đo được. Nhóm chốt loại pad tại cổng SG3, và cả hai driver cùng tồn tại sau lớp `pad`.

Adapter của mỗi khe là một giao diện dùng chung kèm vài tiện ích, không phải mã riêng cho từng đường (trưởng nhóm, 02-12). Lớp `link` đóng khung LOG, tính CRC và giữ sổ seq với ACK, nên BLE, Wi-Fi của firmware và Wi-Fi của bộ mô phỏng chỉ cài phần gửi và nhận. Lớp `pad` làm điều tương tự với chống nảy và mốc giờ.

## Vai điều phối

Phiên chính giữ vai điều phối và gác cổng, còn việc viết giao cho sub-session. Mỗi dòng dưới đây gắn một việc với bằng chứng để lại, nên ai mở sổ cũng kiểm lại được.

| Việc | Cách làm | Bằng chứng |
|---|---|---|
| Phát hành mốc | Giữ tệp này tại `ledger/milestone-W48.md`, dựng PDF bằng `scripts/build_md_pdf.py`, gửi cho trưởng nhóm | `ledger/milestone-W48.pdf` |
| Khóa nền | Viết cổng G6 trước mọi bản nháp; sửa "Team decisions"; dựng khung `natbib` | `G6-spec-ch123.md`, commit W0 |
| Điều độ | Mỗi wave tối đa ba sub-session trên tệp rời nhau; gói bàn giao là tệp mốc cộng thẻ vai; wave sau chỉ chạy khi wave trước đã nghiệm thu | Bản ghi wave trong `ledger.json` |
| Gác QA | Tự chạy lại phép kiểm của từng sub-session: dựng PDF, đếm mã yêu cầu, kiểm kê nhãn, đối chiếu `git diff --stat` với quyền sở hữu tệp | Đầu ra lệnh trong bản ghi cổng |
| Giữ sổ | Ghi mốc giờ, bất thường và nợ vào `.jidoka/ledger.json`; ngưỡng nợ cảnh báo 3, dừng 5 | `ledger.json` |
| Nghiệm thu | Chấm C1 đến C14 sau vòng critic; tối đa 2 vòng sửa | Bản án G6 |
| Dừng dây chuyền | Dừng wave kế khi dựng lỗi, khi có ghi ngoài quyền, khi một bất biến bị phạm, khi số liệu lệch giữa hai nơi | Mục bất thường |
| Leo thang | Một đơn vị hỏng hai lần thì nâng một bậc mô hình; cửa 1-Way cần đổi thì hỏi trưởng nhóm; cửa 2-Way tự quyết và ghi sổ | Ghi chú quyết định |
| Việc giữ riêng | Bất biến, `AGENTS.md` gốc, cổng, commit, kiểm chứng cuối; merge vào `master` chờ trưởng nhóm; Overleaf chờ tích hợp tháng 12 | Lịch sử git |
| Báo cáo | Sau mỗi wave gửi kết luận trước, rồi bảng cổng; giờ đọc bằng lệnh `date` trần, vì `TZ=Asia/Ho_Chi_Minh` trong Git Bash trả về UTC | Tin nhắn trong phiên |

## Vai sub-session

Bốn gói việc của Hưng ứng với bốn vai thợ dựng, cộng một thợ ghép và ba phản biện. Mỗi thẻ nêu sứ mệnh, tệp được ghi và điều kiện dừng, đủ để dựng lời giao việc mà khỏi viết lại bối cảnh.

| Vai | Mô hình | Sứ mệnh | Tệp được ghi | Skill | Dừng khi |
|---|---|---|---|---|---|
| H1 Thợ dựng mua sắm | Sonnet | Viết mục tiền vận hành: bảng trần mua, thứ tự mua trong 2,000,000 đ, ngân sách điện cho buổi 210 phút, thang pad theo `I14` kèm loại nút bấm bệt có giá và nguồn, kế hoạch học FastAPI và BLE | `chap3/preop.tex` | `orwell-guideline-vn`, `viet-ai-humanizer`, `cite-verify` | Hai tổng khớp `I7`; mỗi bậc có ngưỡng và hạn SG3 |
| H2 Thợ dựng yêu cầu | Sonnet | Viết lại mô tả chương 1 với lập luận IoT; lập bảng F1-F8, N1-N8; sửa thuật ngữ sai; đồng bộ chương 2 với vòng flash; đổi vị thế công tắc cơ trong bảng cảm biến thành phương án an toàn cho prototype; đối chiếu dự báo `I13` với dữ liệu WCA | `chap1.tex`, `chap2/{general,device,comm}.tex` | như H1 | Đủ 8 F và 8 N; phép tính 315 lượt hiện rõ; 0 chỗ FRAM là phương án chọn |
| H3 Thợ dựng cấu trúc | Opus | Dựng chương 3 năm mục; dời nhà nguyên văn sang chương 4 và 5; viết mới phạm vi, đóng góp, quản lý; trình bày mỗi khe rủi ro theo cặp happy path và alternative | `chap3.tex`, `chap3/*.tex` trừ `preop.tex`, `chap4.tex`, `chap5.tex` | `orwell-guideline-vn`, `viet-ai-humanizer` | Dựng sạch; kiểm kê nhãn khớp `I6` |
| H4 Thợ dựng trích dẫn | Sonnet, ba làn | Làn a lập thư mục chuẩn và quy định. Làn b tìm datasheet và chèn `\cite` cho chương 2. Làn c rà `\cite` và thuật ngữ chương 1, 3 | a: `refs/standards.bib`; b: `refs/hardware.bib` và lệnh `\cite` trong `chap2/`; c: lệnh `\cite` trong `chap1.tex`, `chap3/` | `cite-verify` | Mọi mục có `verified`; ba phản hồi của thầy có dòng trả lời |
| MG Thợ ghép | Sonnet, agent `merger` | Chiếu sáu sửa đổi sang slide; cập nhật kịch bản, sổ tra cứu, `writing/AGENTS.md`; dựng mọi PDF | `presentation/checkpoint1.tex`, `checkpoint1-script.md`, `ledger/haitay-ledger.tex`, `writing/AGENTS.md` | `beamer` | `I5` đạt; hai PDF dựng sạch |
| QA Ba phản biện | Opus, agent `critic` | Mỗi critic giữ một lăng kính: đúng đắn; hồi quy và phạm vi; tinh giản và ngôn ngữ | Chỉ đọc | | Có bản án cho từng tiêu chí C1 đến C14 |

Luật chung cho mọi sub-session:

- Đọc tệp mốc này, `AGENTS.md` gốc và `AGENTS.md` của thư mục trước khi ghi.
- Chỉ ghi tệp trong thẻ vai; nhu cầu ngoài quyền gửi về điều phối qua báo cáo cuối.
- Để commit, push, sửa `AGENTS.md` gốc và sửa cổng cho điều phối.
- Chạy công cụ từng cái một; đứng ngoài `AppData`; tệp bỏ chuyển vào `.trash/`; nháp đặt ở `tmp/`.
- Báo cáo cuối tối đa 300 từ theo năm phần: kết luận, tệp đã đổi, bằng chứng điều kiện dừng kèm lệnh và đầu ra, khóa trích dẫn mới hoặc dòng slide cần đổi, bất thường và câu hỏi mở.
- Dừng ngay và báo về khi một bất biến chặn đường, thay cho việc tự nới bất biến.

## Active Bottleneck (WIP <= 3)

H4 phải chèn `\cite` vào tệp của ba gói kia, nên nó chạy hai nhịp: làn a ở Wave 1, làn b và c ở Wave 2.

| ID | Task | Rung | Door | Disposition | Requires | Provides | Exit / Kill Criterion |
|---|---|---|---|---|---|---|---|
| `W0` | Phát hành mốc và khóa nền: tệp mốc, PDF, nhánh, cổng G6, AGENTS, khung `natbib` (điều phối) | L2 | 1-Way | ACTIVE | `I1`, `I4`, `I11`, `I12`, `I13`, `I14`, `I15` | `milestone_doc`, `gate_g6`, `bib_scaffold` | Exit: `milestone-W48.pdf` dựng được; `main.tex` dựng sạch với một trích dẫn thử qua BibTeX |
| `H2` | Định vị IoT, yêu cầu 8+8, đồng bộ chương 2 (Sonnet) | L2 | 1-Way | SCHEDULED | `W0`, `I1`, `I2`, `I3`, `I4`, `I12`, `I13`, `I14`, `I15` | `chap1.tex`, `chap2/{general,device,comm}.tex` | Exit: 8 F và 8 N; 0 chữ FRAM là phương án chọn |
| `H3` | Chương 3 và dời nhà chương 4, 5 (Opus) | L2 | 1-Way | SCHEDULED | `W0`, `I1`, `I6`, `I11`, `I15`, `milestone_doc` | `chap3.tex`, `chap3/*.tex` trừ `preop.tex`, `chap4.tex`, `chap5.tex` | Exit: biên dịch sạch; kiểm kê nhãn khớp |
| `H4a` | Thư mục tham khảo chuẩn và quy định (Sonnet) | L2 | 2-Way | SCHEDULED | `W0`, `I8`, `bib_scaffold` | `refs/standards.bib` | Exit: mọi mục có `verified`; mục kiểm hỏng bị loại |
| `H1` | Trần mua và thang tiền khả thi pad (Sonnet) | L2 | 2-Way | SCHEDULED | `H3`, `I7`, `I14` | `chap3/preop.tex` | Exit: hai tổng BOM khớp; ba bậc có ngưỡng |
| `H4b` | Nguồn datasheet và `\cite` cho chương 2 (Sonnet) | L2 | 2-Way | SCHEDULED | `H2`, `H4a` | `refs/hardware.bib`, cite trong `chap2/` | Exit: mọi thông số trong bảng quyết định có nguồn |
| `H4c` | Rà `\cite` và thuật ngữ chương 1, 3 (Sonnet) | L2 | 2-Way | SCHEDULED | `H2`, `H3`, `H4a` | cite trong `chap1`, `chap3/` | Exit: ba phản hồi của thầy có dòng trả lời |
| `MG` | Chiếu sang slide, sổ tra cứu, AGENTS, biên dịch (merger, Sonnet) | L2 | 2-Way | SCHEDULED | `H1`, `H2`, `H3`, `H4a`, `H4b`, `H4c`, `I5`, `I7` | `checkpoint1.tex`, script, ledger, `writing/AGENTS.md` | Exit: slide 19 trang, hai tổng BOM khớp, hai PDF dựng sạch |
| `QA` | Ba critic Opus, mỗi critic một lăng kính | L2 | 2-Way | SCHEDULED | `MG`, `gate_g6` | `verdict_g6` | Exit: 0 phát hiện chặn, tối đa 2 vòng |

## Quarantined & Killed (Do Not Revive)

| ID | Item | Disposition | Wake-Up Trigger / Graveyard Reason |
|---|---|---|---|
| `Q1` | Simulator vẫn mô hình FRAM 512 ô | QUARANTINED | Wake trigger: WP H6 tuần W49 |
| `Q2` | Lỗi `later()` 32 bit và 4 lỗi major của sketch Wokwi | QUARANTINED | Wake trigger: WP G2 tuần W49 |
| `Q3` | Hình knee còn dùng mốc 1,066,000 đ | QUARANTINED | Wake trigger: WP H9 khi viết lại chương 4 |
| `Q4` | So sánh với timer Bluetooth QiYi, GAN | QUARANTINED | Wake trigger: slide cuối, WP H10 |
| `Q5` | `code/AGENTS.md` ghi sai khóa chống trùng | QUARANTINED | Wake trigger: WP B1 khi bắt đầu mã máy tính |
| `Q6` | Dựng lại `bai5.pdf`, `bai6.pdf` | QUARANTINED | Wake trigger: chỉ khi thầy yêu cầu nộp lại |
| `Q7` | Đồng bộ hai dự án Overleaf với repo | QUARANTINED | Wake trigger: trưởng nhóm cài tích hợp Overleaf trong tháng 12 |
| `K1` | UC5 và F9 cho giải đấu nhiều trạm | KILLED | Graveyard: trưởng nhóm chốt 28-11 là hướng mở rộng, quá chi phí |
| `K2` | Phát giờ trực tuyến trong giải | KILLED | Graveyard: chỉ nộp kết quả sau lượt, chốt 28-11 |
| `K3` | FRAM làm bộ nhớ nhật ký | KILLED | Graveyard: không bán sẵn trong nước, chốt 13-11 |
| `K4` | Trần mua 2,450,000 đ và vòng flash 40 KB | KILLED | Graveyard: trưởng nhóm chốt 29-11 trần 2,000,000 đ và nhịp 200 s mỗi lượt |

## Next Linear Sequence

1. **Wave 0, điều phối tự làm (45 phút).** Phát hành tệp này tại `ledger/milestone-W48.md`. Viết `scripts/build_md_pdf.py`, một script mỏng dùng lại `CSS` và đường dẫn Edge của `scripts/build_report_pdf.py`, đặt thư mục tạm trong `Haitay/tmp/`. Dựng `ledger/milestone-W48.pdf` và gửi cho trưởng nhóm. Tạo nhánh `spec/ch1-3`. Viết cổng `.jidoka/gates/G6-spec-ch123.md`. Sửa "Team decisions" trong `Haitay/AGENTS.md`. Thêm `natbib` vào `preamble.tex`, tạo `refs/`, đặt `\bibliographystyle{unsrtnat}` và `\bibliography{refs/standards,refs/hardware}` trong `main.tex`, rồi dựng thử với một trích dẫn để chắc BibTeX chạy được cùng `-outdir=build` và các chương `\include`.
2. **Wave 1 (80 phút):** `H2`, `H3`, `H4a` chạy song song trên tệp rời nhau.
3. **Wave 2 (60 phút):** `H1`, `H4b`, `H4c`.
4. **Wave 3 (40 phút):** `MG` chiếu sang slide và dựng mọi PDF.
5. **Wave 4 (35 phút):** `QA` với ba critic.
6. **Wave 5 (50 phút):** sửa các phát hiện chặn, chạy lại cổng, ghi `.jidoka/ledger.json`, dựng lại PDF mốc với bản án cổng.
7. **Kết phiên:** soạn tin nhắn phân việc cho nhóm; đẩy nhánh và mở PR; để đúng một `TODO(human)` tại ngưỡng đạt của thang pad trong `chap3/preop.tex` cho trưởng nhóm tự chốt.

## Cổng G6 và kiểm chứng

Cổng được viết trước khi có bản nháp, nên thợ dựng và người chấm là hai bên tách biệt. Mỗi tiêu chí là một lệnh chạy được.

| # | Tiêu chí | Cách kiểm |
|---|---|---|
| C1 | Report dựng sạch | `bash scripts/compile.sh`; 0 lỗi, 0 tham chiếu hoặc trích dẫn chưa định nghĩa, overfull dưới 10 pt |
| C2 | Khung chương đúng | Chương 3 có đúng 5 mục theo thứ tự; nhãn cũ đủ và duy nhất |
| C3 | Yêu cầu 8+8 khớp ba nơi | Đếm mã F, N trong `chap1`, bảng truy vết, slide |
| C4 | Phạm vi và hướng mở rộng | `I1` đến `I3` qua grep trên report và slide |
| C5 | BOM | 1,775,000 và trần 2,000,000 khớp ở report, slide, sổ tra cứu |
| C6 | Trích dẫn | Mọi mục có ngày truy cập và trường `verified`; phát biểu chưa có nguồn mang nhãn chưa kiểm chứng và được liệt kê |
| C7 | Phản hồi của thầy | Thuật ngữ có nguồn; N1-N8 đo được; thang pad có bậc an toàn nút bấm bệt, ngưỡng và hạn |
| C8 | Slide tối thiểu | Diff chỉ ở sáu trang đã liệt kê; 19 trang; overfull dưới 5 pt |
| C9 | Ngôn ngữ | 0 gạch dài, 0 từ cấm; humanizer đã chạy trên văn mới |
| C10 [edge] | Dự báo tải | Con số 315 truy được về 200 s và 210 phút của `I13`, có một nguồn WCA đối chiếu, và được gọi đúng tên là dự báo |
| C11 | Giới hạn WP | Tối đa 10 mỗi người, 4 mỗi người mỗi tuần, một chủ mỗi WP |
| C12 | Bài tập cũ | `bai6.tex` vẫn dựng được; tệp PDF đã nộp giữ nguyên |
| C13 | Tệp mốc | `python -I scripts/build_md_pdf.py ledger/milestone-W48.md` in ra tên và kích thước PDF |
| C14 | Happy path và alternative | Report nêu hợp đồng chung, điểm thay thế và WP mang adapter cho khe pad và khe truyền thông; 0 chỗ còn gọi cáp USB hay MPR121 là phương án dự phòng của khe |

Kiểm chứng đầu cuối: dựng `main.pdf`, `checkpoint1.pdf` và `milestone-W48.pdf`, kết xuất các trang đổi bằng `pdftoppm` vào `renders/` để xem bằng mắt, rồi báo cáo kết quả từng tiêu chí kèm đầu ra lệnh.

## Tệp chính

- Sửa: `writing/chapters/chap1.tex`, `chap2/{general,device,comm}.tex`, `chap3.tex`, `chap4.tex`, `chap5.tex`, `writing/preamble.tex`, `writing/main.tex`, `presentation/checkpoint1.tex`, `presentation/checkpoint1-script.md`, `ledger/haitay-ledger.tex`, `AGENTS.md`, `writing/AGENTS.md`, `scripts/AGENTS.md`, `.jidoka/ledger.json`.
- Tạo: `ledger/milestone-W48.md`, `ledger/milestone-W48.pdf`, `scripts/build_md_pdf.py`, `writing/chapters/chap3/*.tex`, `writing/refs/{standards,hardware}.bib`, `.jidoka/gates/G6-spec-ch123.md`.
- Dùng lại: `scripts/build_report_pdf.py` (hằng `CSS`, `EDGE` và đường markdown sang HTML sang Edge không giao diện), `writing/scripts/compile.sh`, macro `\ucspec` ở `chap3.tex:88`, mẫu bảng `haitayblue` của `chap1.tex`, nguồn đã có trong `reports/prior-art-record/`, bài giảng `../materials/` qua `pypdf`.

## Kết quả mốc

Cổng G6 được chấm ngày 29-11-2026 sau hai vòng phản biện. Vòng một dùng ba lăng kính và tìm ra 11 lỗi chặn; vòng hai xác nhận 9 lỗi đã đóng, còn hai dòng trên slide chờ trưởng nhóm. Mọi tiêu chí dưới đây được chạy lại trên commit cuối của nhánh `spec/ch1-3`, nên bằng chứng là đầu ra mới.

| # | Kết quả | Bằng chứng chạy lại |
|---|---|---|
| C1 | Đạt | `compile.sh` thoát 0; 88 trang; 0 tham chiếu và 0 trích dẫn chưa định nghĩa; hộp tràn lớn nhất 9.78 pt |
| C2 | Đạt | Chương 3 đúng năm mục theo thứ tự; 55 nhãn cũ chỉ thiếu `tab:ablation` |
| C3 | Đạt | 8 F và 8 N ở `chap1` và bảng truy vết; N1 đến N8 trên slide trùng từng dòng với `chap1` |
| C4 | Đạt | 0 lần UC5, F9; giải câu lạc bộ chỉ xuất hiện như hướng mở rộng |
| C5 | Đạt | 1,775,000 và 2,000,000 có ở report, slide, sổ tra cứu; bảy dòng BOM cộng lại đúng |
| C6 | Đạt | 60 mục thư mục, cả 60 có ngày truy cập và trường `verified`; 0 khóa chưa định nghĩa; 3 nhãn chưa kiểm chứng |
| C7 | Đạt | Thuật ngữ chuyên môn có nguồn; N1 đến N8 có số, đơn vị, cách kiểm; thang pad có bậc nút bấm bệt, ngưỡng và hạn 06-12 |
| C8 | Đạt | 14 vùng đổi nằm trong sáu khung đã duyệt; 19 trang; hộp tràn 2.93 pt |
| C9 | Đạt | 0 gạch dài, 0 từ cấm; lượt `viet-ai-humanizer` đưa câu từ 30 chữ trở lên từ 39 về 0 |
| C10 | Đạt | 12,600 / 200 = 63; nhân 5 là 315; so với 512; gọi là dự báo; đối chiếu luật WCA A1a1, 9f2, H1b |
| C11 | Đạt | Hưng 10, Giang 9, Bảo 8, Minh 9; tuần nặng nhất 4 gói; 36 mã |
| C12 | Đạt | `bai6.tex` thoát 0, 7 trang, 0 trích dẫn hỏng; hai PDF đã nộp giống hệt `master` |
| C13 | Đạt | `build_md_pdf.py` dựng được tệp PDF của chính tài liệu này |
| C14 | Đạt | Bảng `tab:slots`, chương 2 và slide nêu cùng đường chính, phương án thay thế, hợp đồng chung và gói mang adapter |

Chín việc còn mở đều có chủ, và chúng nằm ngoài 14 tiêu chí của cổng.

| Việc mở | Chủ | Hạn |
|---|---|---|
| Slide trang 18 còn ghi xóa sector flash 45 đến 400 ms; report ghi điển hình 70 ms, tối đa 500 ms | Hưng | Trước Checkpoint 2 |
| Slide trang 9 ghi Stackmat G5 giá 0.9 đến 1.0 triệu; report ghi 900,000 đến 950,000 đ | Hưng | Trước Checkpoint 2 |
| Slide trang 18 ghi Bảo làm logic hiển thị; report ghi logic đồng bộ | Hưng, Bảo | Trước Checkpoint 2 |
| Slide trang 10 ghi STM32WB55 dự phòng; report ghi ứng viên xếp thứ hai | Hưng | Trước Checkpoint 2 |
| Loại bo ESP32-S3: chốt bản N16 (265,000 đ, chịu 85 °C) thay N16R8 (295,000 đ, chịu 65 °C); dự kiến mua 1,905,000 đ | Hưng, Minh | Đã chốt 02-12 |
| Nguồn dụng cụ đo: máy phân tích logic, rơ-le cắt nguồn, ampe kế; dời sang Checkpoint 2, số đo vào phụ lục | Minh | Đã chốt 02-12 |
| Ngưỡng đạt của bậc lá đồng: tối đa 2 kích hoạt sai và 2 bỏ sót trên 100 lần chạm; trễ vào phụ lục Checkpoint 2 | Hưng | Đã chốt 02-12 |
| Ngày và yêu cầu của Checkpoint 2 | Hưng | Khi thầy báo |
| Báo cáo prior-art còn ghi nhóm hai người | Hưng | Khi rảnh |

Ba sai lệch về số liệu được nguồn gốc sửa lại trong mốc này: thời gian xóa sector của module là 70 đến 500 ms, pin CR2032 là 240 mAh, và chỉ các bản PSRAM Octal mới dừng ở 65 °C. Datasheet ESP32-S3 còn ghi cảm biến chạm chưa qua phép thử nhiễu dẫn, nên quyết định dựng prototype trên nút bấm bệt có thêm một căn cứ độc lập.
