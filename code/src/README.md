# Mã dùng chung và tích hợp (`code/src/`)

Thư mục này chứa phần mà từ hai module trở lên cùng dùng, cùng chỗ ghép các module thành một hệ chạy được. Mã của riêng một module vẫn ở thư mục của chủ module đó, nên `src/` chỉ lớn lên khi có thêm người cùng dùng.

| Thư mục | Chủ | Nội dung |
|---|---|---|
| `contract/` | Hưng (`H5`) | Hợp đồng dữ liệu v1: bản ghi 16 byte, vòng flash có CRC, GATT, `/ingest`, khóa chống trùng `(device_id, seq)` |
| `build/` | Người bàn giao | Bàn giao cứng: mỗi bản dựng đóng băng là một thư mục kèm `MANIFEST.md` |

- Firmware, dịch vụ máy tính, mô phỏng và dashboard đều đọc `contract/`, nên mọi thay đổi ở đó chờ trưởng nhóm duyệt.
- Mã ghép module, ví dụ lệnh chạy chung bridge, API và dashboard, đặt ở gốc `src/` và do người tiêu thụ soát trước khi hợp nhất.
