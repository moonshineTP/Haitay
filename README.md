# Haitay — Speedcubing Timer & Local PC Service

Dự án nhóm môn **IT4735 – IoT và ứng dụng** (HUST, lớp 175680, Ts. Đặng Tuấn Linh).

## 1. Phân vai & Quyền sở hữu thư mục (4 thành viên)

Mỗi thành viên sở hữu vùng thư mục riêng để bốn nhánh công việc không giẫm chân nhau trong 4 mốc 10 ngày (`30-11`, `10-12`, `20-12`, `30-12`). Bảng theo thứ tự của Team Feed; người hay thư mục mới được thêm vào cuối.

| Mã | Thành viên | Vai trò chính | Thư mục sở hữu | Gói việc |
|---|---|---|---|---|
| `H` | Phạm Gia Hưng | Lead, báo cáo, slide, mô phỏng, web | `writing/`, `presentation/`, `code/sim/`, `code/web/` | `H1`–`H10` |
| `G` | Đỗ Trường Giang | Firmware ESP32-S3 (ESP-IDF / FreeRTOS) và phần cứng | `code/firmware/`, `code/hardware/` | `G1`–`G9` |
| `B` | Nguyễn Anh Bảo | Dịch vụ máy tính, API, tối ưu bench tích hợp phần mềm lên phần cứng | `code/pc/`, `code/api/`, `code/bench/` | `B1`–`B9` |
| `M` | Dương Thanh Minh | Mua sắm và chứng từ (`M1`–`M4`), kiểm thiết bị (`M5`, `M6`), nghiệm thu và QA (`M7`, `M8`) | `code/tests/`, `code/qa/`, `code/procurement/` | `M1`–`M8` |

Ngoài bảng: `code/src/` là phần dùng chung, trong đó `code/src/contract/` do Hưng giữ (`H5`); `code/wokwi/`, `ledger/`, `reports/` do Hưng giữ với vai trưởng nhóm. Bảo chỉ dựng và tối ưu bench; mọi phép thử và QA thuộc Minh. Mỗi gói việc làm xong trong 90 phút công sức.

## 2. Cây thư mục dự án

```text
Haitay/
├── code/
│   ├── src/                     # [Dùng chung] Mã nhiều module cùng dùng và mã ghép module
│   │   ├── contract/            #   [Hưng - H5] Hợp đồng dữ liệu v1 (16B, GATT, /ingest)
│   │   └── build/               #   Bàn giao cứng: mỗi bản dựng một thư mục kèm MANIFEST.md
│   ├── firmware/                # [Giang - G1..G9] Firmware ESP32 (Arduino + NimBLE) & host test
│   │   ├── haitay/
│   │   └── test/
│   ├── hardware/                # [Giang] Bảng chân, sơ đồ mạch, cách làm pad
│   ├── pc/                      # [Bảo - B1..B8] Bridge bleak, lớp SQLite
│   │   └── {bridge,db,test}/
│   ├── api/                     # [Bảo] FastAPI: /ingest, API đọc, SSE
│   ├── bench/                   # [Bảo - B9] Bench tích hợp phần mềm lên phần cứng
│   ├── tests/                   # [Minh - M7] Quy trình nghiệm thu N1–N8
│   ├── qa/                      # [Minh - M5..M8] Kết quả và bằng chứng kiểm thử
│   │   ├── pad-eval/            #   M5 thử pad lá đồng vs nút bệt, đo trễ chạm
│   │   ├── stress-tests/        #   M7 cắt điện 100x, rơi BLE, 210p, 24h, 60p
│   │   ├── evidence/            #   Ảnh logic analyzer, ảnh chạy 24h, log đo
│   │   └── reports/             #   M8 biên bản QA, gate tiền bàn giao
│   ├── procurement/             # [Minh - M1..M4] Mua sắm, căn giá & chứng từ chi tiêu
│   │   ├── bom_and_expenses.xlsx  # Bảng Excel 4 sheet (Tổng quan, BOM, Chi phí, Bàn giao)
│   │   ├── invoices/            #   Ảnh hóa đơn, bill chuyển khoản, ảnh đơn hàng làm chứng
│   │   └── photos/              #   Ảnh kiểm đếm & bàn giao linh kiện thực tế
│   ├── sim/                     # [Hưng - H6] Bộ mô phỏng Python kiểm chứng bất biến
│   │   └── test/                #   Kịch bản chạy và kiểm tra lõi
│   ├── cloud/                   # Schema & dữ liệu mẫu Supabase cho đồng bộ lịch sử
│   ├── web/                     # [Hưng/Giang] Web dashboard, nạp firmware (Web Serial) & thử pad
│   └── wokwi/                   # [Hưng, Giang lo mạch] Mạch & sketch mô phỏng Wokwi
│       └── test/                #   Phép kiểm của sketch Wokwi
├── writing/                     # [Hưng - H1..H4, H9..H10] Báo cáo LaTeX (Chương 1–5)
├── presentation/                # [Hưng] Slide bảo vệ & kịch bản demo
├── ledger/                      # [Hưng] Sổ gói việc, Gantt & sổ tra cứu
├── reports/                     # [Hưng] Nghiên cứu nền & prior-art
└── scripts/                     # Script dựng PDF, biểu đồ & tạo file Excel mua sắm
```

Kiểm thử riêng của một module nằm trong `test/` của module đó; `code/tests/` là thư mục nghiệm thu chung duy nhất.

## 3. Quy tắc Git & Cập nhật nhanh

- **Nhánh Git:** 1 nhánh cho mỗi mốc 10 ngày (`30-11`, `10-12`, `20-12`, `30-12`), mỗi mốc gộp 1 PR vào `main`.
- **Cập nhật tiến độ:** Đăng bài ngắn append-only ở cuối Google Docs Team Feed theo mẫu `yaml` (`poster: H|G|B|M`).
- **Riêng Minh (`code/procurement/`):** Chỉ cần cập nhật `code/procurement/bom_and_expenses.xlsx` và thả ảnh bill vào `code/procurement/invoices/`, không cần sửa code.
