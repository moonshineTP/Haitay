"""Generate code/procurement/bom_and_expenses.xlsx for Minh (Haitay IoT project).

Creates a 5-sheet formula-driven workbook aligned with Chapter 3 (tab:bom,
tab:buyorder) and the 2,000,000 VND project ceiling:
  1. Tong_Quan          - Budget dashboard, 4-package progress (M1-M4), settlement
  2. BOM_Ke_Hoach       - Ceiling BOM (1,775,000) + BN16HF (180,000) = 1,955,000
  3. Nguon_Cung         - Supply and price check: two quotes per BOM line
  4. Chi_Phi_Hoa_Don    - Expense log linked to code/procurement/invoices/ photos
  5. Ban_Giao_Thiet_Bi  - Hardware custody & condition tracker

Purchasing runs as four packages M1-M4 (plan of 30-11-2026). Each package means:
compare prices in at least two shops, order, then file evidence. Set 1 goes to Giang
on M1's handover receipt and is powered up in G1; M6 checks sets 2 and 3.

Usage: python -I scripts/generate_procurement_xlsx.py
"""

import datetime
import math
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation


HAITAY_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = HAITAY_ROOT / "code" / "procurement" / "bom_and_expenses.xlsx"

# Palette
NAVY = "1F4E78"
LIGHT_BLUE = "D9E1F2"
SOFT_ROW = "F2F5FA"
GREEN_BG = "E2EFDA"
AMBER_BG = "FFF2CC"
GRAY_BORDER = "BFBFBF"

THIN_SIDE = Side(style="thin", color=GRAY_BORDER)
MED_NAVY = Side(style="medium", color=NAVY)
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
TOTAL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=MED_NAVY, bottom=MED_NAVY)

FONT_TITLE = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
FONT_SUB = Font(name="Calibri", size=10, italic=True, color="333333")
FONT_SEC = Font(name="Calibri", size=11, bold=True, color=NAVY)
FONT_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FONT_BOLD = Font(name="Calibri", size=10, bold=True)
FONT_BODY = Font(name="Calibri", size=10)

FILL_TITLE = PatternFill("solid", fgColor=NAVY)
FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_SUB = PatternFill("solid", fgColor=LIGHT_BLUE)
FILL_ALT = PatternFill("solid", fgColor=SOFT_ROW)
FILL_GREEN = PatternFill("solid", fgColor=GREEN_BG)
FILL_AMBER = PatternFill("solid", fgColor=AMBER_BG)

VND_FMT = '#,##0'
INT_FMT = '#,##0'
DATE_FMT = 'DD-MM-YYYY'

FONT_LINK = Font(name="Calibri", size=10, color="0563C1", underline="single")
FILL_NA = PatternFill("solid", fgColor="EDEDED")

# Package codes of the purchase plan (30-11-2026). "Phát sinh" covers extras.
PACKAGES = "M1,M2,M3,M4,Phát sinh"

# One source for the BOM lines, read by BOM_Ke_Hoach and Nguon_Cung.
# (code, name, spec, packages, ceiling qty, estimated unit price, note)
BOM_ROWS = [
    ("BOM-01", "Bo phát triển ESP32-S3", "Bluetooth 5 LE, 14 kênh chạm, USB-C", "M1 -> M2", 3, 295000, "Chốt bản N16 ngày 02-12 (265k, chịu 85°C); giá trần giữ N16R8 (295k, 65°C)"),
    ("BOM-02", "Màn hình TFT IPS 1,54 inch ST7789", "240x240, SPI", "M1 -> M4", 2, 85000, "Giá Hshop 29-11 là 105k; đọc rõ hơn OLED, không chiếm I2C"),
    ("BOM-03", "Phân vùng flash 12 KB trong module", "768 ô, xóa theo sector 4 KB", "Có sẵn", 3, 0, "Có sẵn trong mỗi bo ESP32-S3 (không dùng FRAM)"),
    ("BOM-04", "Module DS3231 kèm pin CR2032", "±2 ppm, I2C", "M1 -> M4", 2, 44000, "Giữ giờ thực khi rút cáp USB-C"),
    ("BOM-05", "Module MPR121 (linh kiện cứu)", "12 kênh chạm, I2C", "M4", 2, 25000, "Chỉ dùng nếu kênh chạm nội ESP32-S3 nhiễu"),
    ("BOM-06", "Lá đồng, dây nối, 3 nút nhấn", "Lá đồng dán, nút lõm 6 mm", "M1 -> M3", 3, 130000, "Hai pad chạm chính + 3 nút chức năng"),
    ("BOM-07", "Vỏ in 3D", "~120 g nhựa mỗi lần in", "M1 -> M4", 2, 96000, "Thân máy dạng thanh ngang"),
    ("BOM-08", "Nút bấm bệt BN16HF (pad thay thế)", "Vỏ kim loại phi 16 mm, đầu phẳng", "M1 -> M3", 6, 30000, "2 nút/máy x 3 máy; dựng UC1 trước, chốt tại cổng SG3 ngày 06-12"),
]


def add_note_row(ws, row_idx: int, end_col: int, text: str, height: float = 20) -> None:
    ws.merge_cells(start_row=row_idx, start_column=1, end_row=row_idx, end_column=end_col)
    cell = ws.cell(row=row_idx, column=1, value=text)
    cell.font = FONT_SUB
    cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[row_idx].height = height


def style_banner(ws, end_col: int, title: str, subtitle: str) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=end_col)
    c1 = ws.cell(row=1, column=1, value=title)
    c1.font = FONT_TITLE
    c1.fill = FILL_TITLE
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=end_col)
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c2.font = FONT_SUB
    c2.fill = FILL_SUB
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20


def style_header_row(ws, row_idx: int, headers: list[str]) -> None:
    ws.row_dimensions[row_idx].height = 26
    for col_idx, text in enumerate(headers, start=1):
        cell = ws.cell(row=row_idx, column=col_idx, value=text)
        cell.font = FONT_HDR
        cell.fill = FILL_HDR
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER


def set_col_widths(ws, widths: dict[int, float]) -> None:
    for col_idx, width in widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width


def build_tong_quan(wb: Workbook) -> None:
    ws = wb.active
    ws.title = "Tong_Quan"
    ws.views.sheetView[0].showGridLines = True

    style_banner(
        ws,
        6,
        "HAITAY — TỔNG QUAN NGÂN SÁCH & MUA SẮM (MINH PHỤ TRÁCH)",
        "Tự động tổng hợp từ BOM_Ke_Hoach và Chi_Phi_Hoa_Don | Trần dự án: 2.000.000 đ",
    )

    # Section 1: Budget KPIs
    ws.cell(row=4, column=1, value="1. TỔNG HỢP NGÂN SÁCH & CHỨNG TỪ").font = FONT_SEC
    style_header_row(ws, 5, ["Chỉ tiêu", "Giá trị", "Đơn vị", "Ghi chú"])

    kpis = [
        ("Trần ngân sách toàn dự án", 2000000, "đ", "Quyết định nhóm 29-11 (tối đa không vượt)", VND_FMT),
        ("Tổng dự toán BOM + Nút bấm bệt", "=BOM_Ke_Hoach!G13", "đ", "1.775.000 đ BOM + 180.000 đ (6 nút BN16HF)", VND_FMT),
        ("Tổng đã chi thực tế (gồm phí ship)", "=SUM(Chi_Phi_Hoa_Don!I5:I100)", "đ", "Tự cộng từ sheet Chi_Phi_Hoa_Don", VND_FMT),
        ("Ngân sách còn lại trong trần", "=B6-B8", "đ", "Dương = còn dư trong trần 2.000.000 đ", VND_FMT),
        ("Trạng thái trần ngân sách", '=IF(B8>B6,"VƯỢT TRẦN!","TRONG TRẦN (OK)")', "", "Cảnh báo tự động khi chi vượt 2 triệu", "@"),
        ("Số đơn hàng đã ghi nhận", "=COUNTA(Chi_Phi_Hoa_Don!A5:A100)", "đơn", "Đếm theo cột Mã đơn", INT_FMT),
        ("Số đơn CHƯA gắn tên file hóa đơn", '=COUNTIFS(Chi_Phi_Hoa_Don!A5:A100,"<>",Chi_Phi_Hoa_Don!L5:L100,"")', "đơn", "Cần bằng 0 để đủ chứng từ quyết toán", INT_FMT),
    ]
    for offset, (label, val, unit, note, num_fmt) in enumerate(kpis):
        r = 6 + offset
        ws.row_dimensions[r].height = 22
        c_lbl = ws.cell(row=r, column=1, value=label)
        c_val = ws.cell(row=r, column=2, value=val)
        c_unit = ws.cell(row=r, column=3, value=unit)
        c_note = ws.cell(row=r, column=4, value=note)
        ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=6)

        c_lbl.font = FONT_BOLD if offset in (0, 2, 3, 4) else FONT_BODY
        c_val.font = FONT_BOLD if offset in (0, 2, 3, 4) else FONT_BODY
        c_val.number_format = num_fmt
        c_val.alignment = Alignment(horizontal="right" if num_fmt != "@" else "center", vertical="center")
        c_unit.alignment = Alignment(horizontal="center", vertical="center")
        c_note.font = FONT_BODY

        fill = FILL_GREEN if offset == 4 else (FILL_ALT if offset % 2 == 1 else None)
        for col in range(1, 7):
            cell = ws.cell(row=r, column=col)
            cell.border = CELL_BORDER
            if fill:
                cell.fill = fill

    # Section 2: four purchase packages M1-M4 (+ extras row)
    ws.cell(row=14, column=1, value="2. TIẾN ĐỘ THEO 4 GÓI MUA (M1 - M4)").font = FONT_SEC
    style_header_row(ws, 15, ["Gói mua", "Nội dung chính", "Dự toán (đ)", "Thực chi (đ)", "Chênh lệch (đ)", "Mốc / Cổng"])

    packages = [
        ("M1", "1 ESP32-S3 N16 (265k) + 1 TFT (105k) + 1 DS3231 (44k) + 1 bộ pad (130k) + 1 vỏ in (96k) + 2 nút bệt BN16HF (60k)", 700000, "W48, trước 30-11 (SG2)"),
        ("M2", "2 ESP32-S3 N16 cho máy QA và máy dự phòng", 530000, "W49"),
        ("M3", "2 bộ pad (260k) + 4 nút bệt BN16HF (120k)", 380000, "W49"),
        ("M4", "TFT + DS3231 + vỏ in bản thứ hai (245k) + 2 MPR121 (50k, chỉ mua khi SG3 cần bậc cứu)", 295000, "W50 (SG3 ngày 06-12)"),
        ("Phát sinh", "Phí vận chuyển / vật tư tiêu hao ngoài bảng (nếu có)", 0, "Theo thực tế"),
    ]
    r_first = 16
    r_last = r_first + len(packages) - 1
    for idx, (pkg_code, desc, budget, ms) in enumerate(packages):
        r = r_first + idx
        ws.row_dimensions[r].height = 46 if len(desc) > 80 else 34
        ws.cell(row=r, column=1, value=pkg_code).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=2, value=desc).alignment = Alignment(vertical="center", wrap_text=True)
        c_bud = ws.cell(row=r, column=3, value=budget)
        c_act = ws.cell(row=r, column=4, value=f'=SUMIF(Chi_Phi_Hoa_Don!$C$5:$C$100,A{r},Chi_Phi_Hoa_Don!$I$5:$I$100)')
        c_dif = ws.cell(row=r, column=5, value=f"=D{r}-C{r}")
        ws.cell(row=r, column=6, value=ms).alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for c in (c_bud, c_act, c_dif):
            c.number_format = VND_FMT
            c.alignment = Alignment(horizontal="right", vertical="center")
        for col in range(1, 7):
            cell = ws.cell(row=r, column=col)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            if idx % 2 == 1:
                cell.fill = FILL_ALT

    r_tot = r_last + 1
    ws.row_dimensions[r_tot].height = 24
    ws.cell(row=r_tot, column=1, value="Tổng cộng").alignment = Alignment(horizontal="center", vertical="center")
    ws.cell(row=r_tot, column=2, value="Đối chiếu tổng dự toán và tổng thực chi")
    for col, letter in ((3, "C"), (4, "D"), (5, "E")):
        ws.cell(row=r_tot, column=col, value=f"=SUM({letter}{r_first}:{letter}{r_last})").number_format = VND_FMT
    ws.cell(row=r_tot, column=6, value="Trần: 2.000.000 đ").alignment = Alignment(horizontal="center", vertical="center")
    for col in range(1, 7):
        cell = ws.cell(row=r_tot, column=col)
        cell.font = FONT_BOLD
        cell.fill = FILL_SUB
        cell.border = TOTAL_BORDER

    add_note_row(
        ws,
        r_tot + 1,
        6,
        "Mỗi gói vừa 90 phút làm việc của người phụ trách: căn giá ở ít nhất hai shop (sheet Nguon_Cung), "
        "đặt hàng, rồi lưu chứng từ. Kiểm thiết bị không thuộc M1 - M4: bộ 1 được bật nguồn ở G1, bộ 2 và 3 được kiểm ở M6.",
        height=34,
    )

    # Section 3: Member settlement
    r_sec3 = r_tot + 3
    ws.cell(row=r_sec3, column=1, value="3. THEO DÕI ỨNG TRẢ & QUYẾT TOÁN THEO THÀNH VIÊN").font = FONT_SEC
    style_header_row(ws, r_sec3 + 1, ["Thành viên", "Vai trò", "Đã ứng trả (đ)", "Mức chia đều (nếu chia 4)", "Chênh lệch (+ nhận lại)", "Ghi chú"])

    members = [
        ("Minh", "QA & Mua sắm (chính)"),
        ("Hưng", "Lead / Report / Sim / Web"),
        ("Giang", "Firmware ESP32-S3"),
        ("Bảo", "PC Service"),
    ]
    for idx, (name, role) in enumerate(members):
        r = r_sec3 + 2 + idx
        ws.row_dimensions[r].height = 22
        ws.cell(row=r, column=1, value=name).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=2, value=role)
        c_paid = ws.cell(row=r, column=3, value=f'=SUMIF(Chi_Phi_Hoa_Don!$J$5:$J$100,A{r},Chi_Phi_Hoa_Don!$I$5:$I$100)')
        c_share = ws.cell(row=r, column=4, value="=$B$8/4")
        c_net = ws.cell(row=r, column=5, value=f"=C{r}-D{r}")
        ws.cell(row=r, column=6, value="Minh ứng chính theo thỏa thuận nhóm" if name == "Minh" else "")
        for c in (c_paid, c_share, c_net):
            c.number_format = VND_FMT
            c.alignment = Alignment(horizontal="right", vertical="center")
        for col in range(1, 7):
            cell = ws.cell(row=r, column=col)
            cell.font = FONT_BOLD if name == "Minh" else FONT_BODY
            cell.border = CELL_BORDER
            if name == "Minh":
                cell.fill = FILL_AMBER
            elif idx % 2 == 1:
                cell.fill = FILL_ALT

    set_col_widths(ws, {1: 30, 2: 46, 3: 18, 4: 20, 5: 20, 6: 26})


def build_bom_ke_hoach(wb: Workbook) -> None:
    ws = wb.create_sheet("BOM_Ke_Hoach")
    style_banner(
        ws,
        11,
        "DANH MỤC VẬT TƯ (BOM) & TRẦN SỐ LƯỢNG — HAITAY",
        "Nguồn: Báo cáo Chương 3 (tab:bom + tab:buyorder) | SL là trần mua (đã +1 dự phòng mỗi loại)",
    )

    headers = [
        "Mã BOM",
        "Tên linh kiện",
        "Thông số quyết định",
        "Gói mua",
        "SL trần",
        "Đơn giá dự toán (đ)",
        "Thành tiền dự toán (đ)",
        "SL đã mua",
        "SL còn lại",
        "Trạng thái mua",
        "Lý do chọn / Lưu ý giá",
    ]
    style_header_row(ws, 4, headers)

    for idx, (code, name, spec, pkg, qty, price, note) in enumerate(BOM_ROWS):
        r = 5 + idx
        ws.row_dimensions[r].height = 24
        ws.cell(row=r, column=1, value=code).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=2, value=name)
        ws.cell(row=r, column=3, value=spec)
        ws.cell(row=r, column=4, value=pkg).alignment = Alignment(horizontal="center", vertical="center")
        c_qty = ws.cell(row=r, column=5, value=qty)
        c_prc = ws.cell(row=r, column=6, value=price)
        c_tot = ws.cell(row=r, column=7, value=f"=E{r}*F{r}")
        c_bought = ws.cell(row=r, column=8, value=f'=SUMIF(Chi_Phi_Hoa_Don!$D$5:$D$100,A{r},Chi_Phi_Hoa_Don!$F$5:$F$100)')
        c_rem = ws.cell(row=r, column=9, value=f"=E{r}-H{r}")
        c_stat = ws.cell(
            row=r,
            column=10,
            value=f'=IF(F{r}=0,"Có sẵn",IF(H{r}=0,"Chưa mua",IF(H{r}<E{r},"Mua một phần",IF(H{r}=E{r},"Đủ trần","VƯỢT TRẦN SL"))))',
        )
        ws.cell(row=r, column=11, value=note)

        c_qty.number_format = INT_FMT
        c_bought.number_format = INT_FMT
        c_rem.number_format = INT_FMT
        c_prc.number_format = VND_FMT
        c_tot.number_format = VND_FMT
        for c in (c_qty, c_bought, c_rem):
            c.alignment = Alignment(horizontal="center", vertical="center")
        for c in (c_prc, c_tot):
            c.alignment = Alignment(horizontal="right", vertical="center")
        c_stat.alignment = Alignment(horizontal="center", vertical="center")

        for col in range(1, 12):
            cell = ws.cell(row=r, column=col)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            if idx % 2 == 1:
                cell.fill = FILL_ALT

    # Total row
    r_tot = 13
    ws.row_dimensions[r_tot].height = 25
    ws.cell(row=r_tot, column=1, value="TỔNG").alignment = Alignment(horizontal="center", vertical="center")
    ws.cell(row=r_tot, column=2, value="Tổng dự toán (BOM 1.775.000 + BN16HF 180.000)")
    ws.cell(row=r_tot, column=5, value="=SUM(E5:E12)").alignment = Alignment(horizontal="center", vertical="center")
    c_grand = ws.cell(row=r_tot, column=7, value="=SUM(G5:G12)")
    c_grand.number_format = VND_FMT
    c_grand.alignment = Alignment(horizontal="right", vertical="center")
    ws.cell(row=r_tot, column=8, value="=SUM(H5:H12)").alignment = Alignment(horizontal="center", vertical="center")
    ws.cell(row=r_tot, column=9, value="=SUM(I5:I12)").alignment = Alignment(horizontal="center", vertical="center")
    ws.cell(row=r_tot, column=11, value="Còn dư 45.000 đ so với trần 2.000.000 đ (chưa gồm ship)")
    for col in range(1, 12):
        cell = ws.cell(row=r_tot, column=col)
        cell.font = FONT_BOLD
        cell.fill = FILL_SUB
        cell.border = TOTAL_BORDER

    ws.freeze_panes = "A5"
    set_col_widths(ws, {1: 10, 2: 32, 3: 28, 4: 14, 5: 9, 6: 16, 7: 18, 8: 11, 9: 11, 10: 15, 11: 44})


# Verified quotes (all checked 29-11-2026, from writing/refs/hardware.bib).
# Only these cells are pre-filled; every other shop, link and price stays empty.
QUOTE_DATE = datetime.date(2026, 11, 29)
QUOTES_1 = {
    "BOM-01": (
        "hshop.vn",
        "https://hshop.vn/mach-phat-trien-mke-k01-esp32-s3-dev-kit",
        295000,
        "MKE-K01 (SKU HS2247V). Giá 1 là bản N16R8, giữ làm giá trần. Nhóm chốt bản N16 giá 265.000 đ ngày 02-12-2026; bốn gói mua tính theo giá này.",
    ),
    "BOM-02": (
        "hshop.vn",
        "https://hshop.vn/man-hinh-lcd-tft-ips-1-54-inch-st7789-spi-interface",
        105000,
        "Giá đã gồm VAT (SKU HS1865V). Dự toán BOM đang ghi 85.000 đ.",
    ),
    "BOM-08": (
        "linhkiendientu.vn",
        "https://linhkiendientu.vn/san-pham/bn16hf-nut-nhan-nha-vo-kim-loai-phi-16mm-dau-nut-phang-day-bat-vit",
        30000,
        "Giá bán lẻ 1 nút.",
    ),
}
NO_QUOTE_NOTES = {"BOM-03": "Có sẵn trong bo ESP32-S3, không mua riêng nên không cần báo giá."}


def build_nguon_cung(wb: Workbook) -> None:
    ws = wb.create_sheet("Nguon_Cung")
    style_banner(
        ws,
        14,
        "NGUỒN CUNG & CĂN GIÁ - HAITAY",
        "Mỗi dòng cần đủ 2 báo giá từ 2 shop trước khi đặt hàng (gói M1 - M4). Ô trống là việc của Minh; chỉ điền giá đã tự kiểm.",
    )
    add_note_row(
        ws,
        3,
        14,
        "Giá chọn tự lấy giá thấp nhất trong hai giá đã điền. Ngày kiểm viết theo DD-MM-YYYY. "
        "Báo giá điền sẵn lấy từ writing/refs/hardware.bib, kiểm ngày 29-11-2026.",
    )

    headers = [
        "Mã BOM", "Linh kiện", "Gói mua", "SL",
        "Shop 1", "Link 1", "Giá 1 (đ)", "Ngày kiểm 1",
        "Shop 2", "Link 2", "Giá 2 (đ)", "Ngày kiểm 2",
        "Giá chọn (đ)", "Ghi chú",
    ]
    style_header_row(ws, 4, headers)

    centered = Alignment(horizontal="center", vertical="center")
    for idx, (code, name, _spec, pkg, qty, _price, _note) in enumerate(BOM_ROWS):
        r = 5 + idx
        ws.row_dimensions[r].height = 24
        ws.cell(row=r, column=1, value=code)
        ws.cell(row=r, column=2, value=name)
        ws.cell(row=r, column=3, value=pkg)
        ws.cell(row=r, column=4, value=qty)

        note = NO_QUOTE_NOTES.get(code, "")
        if code in QUOTES_1:
            shop, link, price, note = QUOTES_1[code]
            ws.cell(row=r, column=5, value=shop)
            ws.cell(row=r, column=6, value=link).hyperlink = link
            ws.cell(row=r, column=7, value=price)
            ws.cell(row=r, column=8, value=QUOTE_DATE)

        ws.cell(row=r, column=13, value=f'=IF(COUNT(G{r},K{r})=0,"",MIN(G{r},K{r}))')
        ws.cell(row=r, column=14, value=note)

        for col in range(1, 15):
            cell = ws.cell(row=r, column=col)
            cell.font = FONT_LINK if (col == 6 and cell.value) else FONT_BODY
            cell.border = CELL_BORDER
            if code in NO_QUOTE_NOTES and 5 <= col <= 12:
                cell.fill = FILL_NA
            elif idx % 2 == 1:
                cell.fill = FILL_ALT
        for col in (1, 3, 4, 8, 12):
            ws.cell(row=r, column=col).alignment = centered
        for col in (7, 11, 13):
            ws.cell(row=r, column=col).number_format = VND_FMT
            ws.cell(row=r, column=col).alignment = Alignment(horizontal="right", vertical="center")
        for col in (8, 12):
            ws.cell(row=r, column=col).number_format = DATE_FMT
        ws.cell(row=r, column=14).alignment = Alignment(vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = max(24, 14 * math.ceil(len(note) / 55) + 4)

    dv_price = DataValidation(
        type="decimal",
        operator="greaterThanOrEqual",
        formula1="0",
        allow_blank=True,
        showErrorMessage=True,
        errorTitle="Giá không hợp lệ",
        error="Nhập giá là số (đồng), ví dụ 295000.",
    )
    ws.add_data_validation(dv_price)
    dv_price.add("G5:G12")
    dv_price.add("K5:K12")

    ws.freeze_panes = "C5"
    set_col_widths(ws, {1: 10, 2: 32, 3: 11, 4: 6, 5: 18, 6: 38, 7: 13, 8: 13, 9: 18, 10: 38, 11: 13, 12: 13, 13: 14, 14: 54})


def build_chi_phi_hoa_don(wb: Workbook) -> None:
    ws = wb.create_sheet("Chi_Phi_Hoa_Don")
    style_banner(
        ws,
        13,
        "SỔ CHI TIÊU THỰC TẾ & ĐỐI CHIẾU ẢNH HÓA ĐƠN (MINH ĐIỀN TẠI ĐÂY)",
        "Mỗi gói mua: lưu ảnh bill vào code/procurement/invoices/ rồi điền 1 dòng vào bảng dưới (cột Thành tiền tự tính). Cột Gói mua nhận M1 - M4 hoặc Phát sinh",
    )

    headers = [
        "Mã đơn",
        "Ngày mua",
        "Gói mua",
        "Mã BOM",
        "Tên linh kiện / Mô tả",
        "SL mua",
        "Đơn giá thực (đ)",
        "Phí ship (đ)",
        "Thành tiền (đ)",
        "Người trả",
        "Thanh toán",
        "File ảnh hóa đơn (invoices/)",
        "Shop & Ghi chú",
    ]
    style_header_row(ws, 4, headers)

    # Pre-format rows 5..100 with auto-formula in col I
    for r in range(5, 101):
        ws.row_dimensions[r].height = 20
        c_total = ws.cell(row=r, column=9, value=f'=IF(COUNTA(F{r}:H{r})=0,"",F{r}*G{r}+H{r})')
        c_total.number_format = VND_FMT
        c_total.alignment = Alignment(horizontal="right", vertical="center")
        ws.cell(row=r, column=6).number_format = INT_FMT
        ws.cell(row=r, column=6).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=7).number_format = VND_FMT
        ws.cell(row=r, column=7).alignment = Alignment(horizontal="right", vertical="center")
        ws.cell(row=r, column=8).number_format = VND_FMT
        ws.cell(row=r, column=8).alignment = Alignment(horizontal="right", vertical="center")
        ws.cell(row=r, column=1).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=2).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=3).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=4).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=10).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=11).alignment = Alignment(horizontal="center", vertical="center")

        for col in range(1, 14):
            cell = ws.cell(row=r, column=col)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            if r % 2 == 0:
                cell.fill = FILL_ALT

    # Dropdown validations
    dv_pkg = DataValidation(type="list", formula1=f'"{PACKAGES}"', allow_blank=True)
    dv_bom = DataValidation(type="list", formula1='"BOM-01,BOM-02,BOM-03,BOM-04,BOM-05,BOM-06,BOM-07,BOM-08,KHAC"', allow_blank=True)
    dv_payer = DataValidation(type="list", formula1='"Minh,Hưng,Giang,Bảo"', allow_blank=True)
    dv_pay = DataValidation(type="list", formula1='"Đã thanh toán,Chờ thanh toán,Đã hoàn tiền"', allow_blank=True)

    ws.add_data_validation(dv_pkg)
    ws.add_data_validation(dv_bom)
    ws.add_data_validation(dv_payer)
    ws.add_data_validation(dv_pay)
    dv_pkg.add("C5:C100")
    dv_bom.add("D5:D100")
    dv_payer.add("J5:J100")
    dv_pay.add("K5:K100")

    ws.freeze_panes = "A5"
    ws.auto_filter.ref = "A4:M100"
    set_col_widths(ws, {1: 11, 2: 12, 3: 12, 4: 10, 5: 30, 6: 9, 7: 15, 8: 13, 9: 16, 10: 11, 11: 15, 12: 34, 13: 28})


def build_ban_giao_thiet_bi(wb: Workbook) -> None:
    ws = wb.create_sheet("Ban_Giao_Thiet_Bi")
    style_banner(
        ws,
        8,
        "SỔ THEO DÕI & BÀN GIAO THIẾT BỊ — HAITAY",
        "Theo dõi từng bộ phần cứng: ai đang giữ (Giang bàn hàn / Minh bàn QA / Dự phòng demo) và tình trạng thực tế",
    )
    add_note_row(
        ws,
        3,
        8,
        "Gói M1 ghi biên nhận khi giao bộ đầu cho Giang, và Giang bật nguồn nó ở G1. Gói M6 kiểm nhận bộ 2 và 3 (hàng gói M2 đến M4), gắn mã thiết bị và bàn giao. "
        "M1 và M6 điền cột Tình trạng; ngoài biên nhận, gói M1 - M4 chỉ mua và lưu chứng từ.",
        height=34,
    )

    headers = [
        "Mã thiết bị",
        "Mã BOM",
        "Tên linh kiện",
        "Vai trò dự kiến",
        "Người đang giữ",
        "Ngày bàn giao",
        "Tình trạng",
        "Mã đơn / Ảnh kiểm đếm & Ghi chú",
    ]
    style_header_row(ws, 4, headers)

    assets = [
        ("ESP32-01", "BOM-01", "Bo ESP32-S3 #1", "Bàn hàn / phát triển firmware (Giang)", "Chưa mua", "", "Chưa mua", "Mua gói M1; biên nhận M1, G1 bật nguồn"),
        ("ESP32-02", "BOM-01", "Bo ESP32-S3 #2", "Bàn QA của Minh ở W49, bench của Bảo từ W50", "Chưa mua", "", "Chưa mua", "Mua gói M2; M6 kiểm nhận"),
        ("ESP32-03", "BOM-01", "Bo ESP32-S3 #3", "Giữ nguyên dự phòng buổi demo", "Chưa mua", "", "Chưa mua", "Mua gói M2; M6 kiểm nhận"),
        ("TFT-01", "BOM-02", "Màn TFT IPS 1,54\" ST7789 #1", "Lắp máy chính #1", "Chưa mua", "", "Chưa mua", "Mua gói M1; biên nhận M1, G1 bật nguồn"),
        ("TFT-02", "BOM-02", "Màn TFT IPS 1,54\" ST7789 #2", "Dự phòng / máy QA #2", "Chưa mua", "", "Chưa mua", "Mua gói M4; M6 kiểm nhận"),
        ("DS3231-01", "BOM-04", "Module DS3231 + CR2032 #1", "Lắp máy chính #1", "Chưa mua", "", "Chưa mua", "Mua gói M1; biên nhận M1, G1 bật nguồn"),
        ("DS3231-02", "BOM-04", "Module DS3231 + CR2032 #2", "Dự phòng / máy QA #2", "Chưa mua", "", "Chưa mua", "Mua gói M4; M6 kiểm nhận"),
        ("MPR121-01", "BOM-05", "Module MPR121 #1", "Linh kiện cứu nhánh lá đồng", "Chưa mua", "", "Chưa mua", "Mua gói M4 nếu SG3 cần; M6 kiểm nhận"),
        ("MPR121-02", "BOM-05", "Module MPR121 #2", "Dự phòng nhánh lá đồng", "Chưa mua", "", "Chưa mua", "Mua gói M4 nếu SG3 cần; M6 kiểm nhận"),
        ("PAD-01", "BOM-06", "Bộ lá đồng + dây + 3 nút #1", "Lắp máy chính #1 (Giang)", "Chưa mua", "", "Chưa mua", "Mua gói M1; biên nhận M1, G1 bật nguồn"),
        ("PAD-02", "BOM-06", "Bộ lá đồng + dây + 3 nút #2", "Thử lá đồng ở M5 trên bo 2, rồi máy QA #2", "Chưa mua", "", "Chưa mua", "Mua gói M3; M6 kiểm nhận"),
        ("PAD-03", "BOM-06", "Bộ lá đồng + dây + 3 nút #3", "Dự phòng demo #3", "Chưa mua", "", "Chưa mua", "Mua gói M3; M6 kiểm nhận"),
        ("BN16HF-SET1", "BOM-08", "2 nút bấm bệt BN16HF (cặp #1)", "Dựng UC1 đầu tiên (Giang G2)", "Chưa mua", "", "Chưa mua", "Mua gói M1 (60.000 đ); biên nhận M1, G1 bật nguồn"),
        ("BN16HF-SET2", "BOM-08", "4 nút bấm bệt BN16HF (cặp #2-3)", "Máy QA & dự phòng demo", "Chưa mua", "", "Chưa mua", "Mua gói M3 (120.000 đ); M6 kiểm nhận"),
        ("CASE-01", "BOM-07", "Vỏ in 3D #1", "Thân máy thanh ngang #1", "Chưa mua", "", "Chưa mua", "Mua gói M1 (vỏ in); biên nhận M1, G1 bật nguồn"),
        ("CASE-02", "BOM-07", "Vỏ in 3D #2", "Thân máy dự phòng #2", "Chưa mua", "", "Chưa mua", "Mua gói M4 (vỏ in); M6 kiểm nhận"),
    ]

    for idx, row_vals in enumerate(assets):
        r = 5 + idx
        ws.row_dimensions[r].height = 22
        for col_idx, val in enumerate(row_vals, start=1):
            c = ws.cell(row=r, column=col_idx, value=val)
            c.font = FONT_BODY
            c.border = CELL_BORDER
            if col_idx in (1, 2, 5, 6, 7):
                c.alignment = Alignment(horizontal="center", vertical="center")
            if idx % 2 == 1:
                c.fill = FILL_ALT

    dv_holder = DataValidation(type="list", formula1='"Chưa mua,Minh,Giang,Hưng,Bảo,Lưu kho demo"', allow_blank=True)
    dv_cond = DataValidation(type="list", formula1='"Chưa mua,Mới nhận,Đang dùng,Hỏng,Lưu kho dự phòng"', allow_blank=True)
    ws.add_data_validation(dv_holder)
    ws.add_data_validation(dv_cond)
    dv_holder.add("E5:E50")
    dv_cond.add("G5:G50")

    ws.freeze_panes = "A5"
    ws.auto_filter.ref = "A4:H50"
    set_col_widths(ws, {1: 14, 2: 10, 3: 30, 4: 32, 5: 15, 6: 14, 7: 16, 8: 42})


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    build_tong_quan(wb)
    build_bom_ke_hoach(wb)
    build_nguon_cung(wb)
    build_chi_phi_hoa_don(wb)
    build_ban_giao_thiet_bi(wb)
    wb.save(OUT_PATH)
    print(f"Generated: {OUT_PATH.relative_to(HAITAY_ROOT).as_posix()}")


if __name__ == "__main__":
    main()
