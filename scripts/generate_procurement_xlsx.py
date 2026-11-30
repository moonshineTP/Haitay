"""Generate code/procurement/bom_and_expenses.xlsx for Minh (Haitay IoT project).

Creates a 4-sheet formula-driven workbook aligned with Chapter 3 (tab:bom,
tab:buyorder) and the 2,000,000 VND project ceiling:
  1. Tong_Quan          - Budget dashboard, 3-step progress, settlement
  2. BOM_Ke_Hoach       - Ceiling BOM (1,775,000) + BN16HF (180,000) = 1,955,000
  3. Chi_Phi_Hoa_Don    - Expense log linked to code/procurement/invoices/ photos
  4. Ban_Giao_Thiet_Bi  - Hardware custody & condition tracker
"""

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

    # Section 2: 3-step plan
    ws.cell(row=14, column=1, value="2. TIẾN ĐỘ THEO 3 BƯỚC MUA HÀNG").font = FONT_SEC
    style_header_row(ws, 15, ["Bước mua", "Nội dung chính", "Dự toán (đ)", "Thực chi (đ)", "Chênh lệch (đ)", "Mốc / Cổng"])

    steps = [
        ("Bước 1", "1 bộ chạy được (650k) + 2 nút bệt BN16HF (60k)", 710000, "30-11 (M1, SG2)"),
        ("Bước 2", "2 ESP32-S3 (590k) + 2 bộ pad (260k) + 4 nút bệt (120k)", 970000, "10-12 (W49)"),
        ("Bước 3", "1 TFT (85k) + 1 DS3231 (44k) + 1 vỏ in (96k) + 2 MPR121 (50k)", 275000, "10-12 -> 20-12"),
        ("Phát sinh", "Phí vận chuyển / vật tư tiêu hao ngoài bảng (nếu có)", 0, "Theo thực tế"),
    ]
    for idx, (step_name, desc, budget, ms) in enumerate(steps):
        r = 16 + idx
        ws.row_dimensions[r].height = 22
        ws.cell(row=r, column=1, value=step_name).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=2, value=desc)
        c_bud = ws.cell(row=r, column=3, value=budget)
        c_act = ws.cell(row=r, column=4, value=f'=SUMIF(Chi_Phi_Hoa_Don!$C$5:$C$100,A{r},Chi_Phi_Hoa_Don!$I$5:$I$100)')
        c_dif = ws.cell(row=r, column=5, value=f"=D{r}-C{r}")
        ws.cell(row=r, column=6, value=ms).alignment = Alignment(horizontal="center", vertical="center")
        for c in (c_bud, c_act, c_dif):
            c.number_format = VND_FMT
            c.alignment = Alignment(horizontal="right", vertical="center")
        for col in range(1, 7):
            cell = ws.cell(row=r, column=col)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            if idx % 2 == 1:
                cell.fill = FILL_ALT

    r_tot = 20
    ws.row_dimensions[r_tot].height = 24
    ws.cell(row=r_tot, column=1, value="Tổng cộng").alignment = Alignment(horizontal="center", vertical="center")
    ws.cell(row=r_tot, column=2, value="Đối chiếu tổng dự toán và tổng thực chi")
    ws.cell(row=r_tot, column=3, value="=SUM(C16:C19)").number_format = VND_FMT
    ws.cell(row=r_tot, column=4, value="=SUM(D16:D19)").number_format = VND_FMT
    ws.cell(row=r_tot, column=5, value="=SUM(E16:E19)").number_format = VND_FMT
    ws.cell(row=r_tot, column=6, value="Trần: 2.000.000 đ").alignment = Alignment(horizontal="center", vertical="center")
    for col in range(1, 7):
        cell = ws.cell(row=r_tot, column=col)
        cell.font = FONT_BOLD
        cell.fill = FILL_SUB
        cell.border = TOTAL_BORDER

    # Section 3: Member settlement
    ws.cell(row=22, column=1, value="3. THEO DÕI ỨNG TRẢ & QUYẾT TOÁN THEO THÀNH VIÊN").font = FONT_SEC
    style_header_row(ws, 23, ["Thành viên", "Vai trò", "Đã ứng trả (đ)", "Mức chia đều (nếu chia 4)", "Chênh lệch (+ nhận lại)", "Ghi chú"])

    members = [
        ("Minh", "QA & Mua sắm (chính)"),
        ("Hưng", "Lead / Report / Sim / Web"),
        ("Giang", "Firmware ESP32-S3"),
        ("Bảo", "PC Service"),
    ]
    for idx, (name, role) in enumerate(members):
        r = 24 + idx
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

    set_col_widths(ws, {1: 30, 2: 36, 3: 18, 4: 20, 5: 20, 6: 26})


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
        "Bước ưu tiên",
        "SL trần",
        "Đơn giá dự toán (đ)",
        "Thành tiền dự toán (đ)",
        "SL đã mua",
        "SL còn lại",
        "Trạng thái mua",
        "Lý do chọn / Lưu ý giá",
    ]
    style_header_row(ws, 4, headers)

    bom_rows = [
        ("BOM-01", "Bo phát triển ESP32-S3", "Bluetooth 5 LE, 14 kênh chạm, USB-C", "Bước 1 -> 2", 3, 295000, "Đề xuất bản N16 (265k, chịu 85°C) thay N16R8 (295k, 65°C)"),
        ("BOM-02", "Màn hình TFT IPS 1,54 inch ST7789", "240x240, SPI", "Bước 1 -> 3", 2, 85000, "Giá Hshop 29-11 là 105k; đọc rõ hơn OLED, không chiếm I2C"),
        ("BOM-03", "Phân vùng flash 12 KB trong module", "768 ô, xóa theo sector 4 KB", "Có sẵn", 3, 0, "Có sẵn trong mỗi bo ESP32-S3 (không dùng FRAM)"),
        ("BOM-04", "Module DS3231 kèm pin CR2032", "±2 ppm, I2C", "Bước 1 -> 3", 2, 44000, "Giữ giờ thực khi rút cáp USB-C"),
        ("BOM-05", "Module MPR121 (linh kiện cứu)", "12 kênh chạm, I2C", "Bước 3", 2, 25000, "Chỉ dùng nếu kênh chạm nội ESP32-S3 nhiễu"),
        ("BOM-06", "Lá đồng, dây nối, 3 nút nhấn", "Lá đồng dán, nút lõm 6 mm", "Bước 1 -> 2", 3, 130000, "Hai pad chạm chính + 3 nút chức năng"),
        ("BOM-07", "Vỏ in 3D", "~120 g nhựa mỗi lần in", "Bước 1 -> 3", 2, 96000, "Thân máy dạng thanh ngang"),
        ("BOM-08", "Nút bấm bệt BN16HF (pad thay thế)", "Vỏ kim loại phi 16 mm, đầu phẳng", "Bước 1 -> 2", 6, 30000, "2 nút/máy x 3 máy; dựng UC1 trước, chốt cuối mốc 10-12"),
    ]

    for idx, (code, name, spec, step, qty, price, note) in enumerate(bom_rows):
        r = 5 + idx
        ws.row_dimensions[r].height = 24
        ws.cell(row=r, column=1, value=code).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=2, value=name)
        ws.cell(row=r, column=3, value=spec)
        ws.cell(row=r, column=4, value=step).alignment = Alignment(horizontal="center", vertical="center")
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


def build_chi_phi_hoa_don(wb: Workbook) -> None:
    ws = wb.create_sheet("Chi_Phi_Hoa_Don")
    style_banner(
        ws,
        13,
        "SỔ CHI TIÊU THỰC TẾ & ĐỐI CHIẾU ẢNH HÓA ĐƠN (MINH ĐIỀN TẠI ĐÂY)",
        "Mỗi lần mua hàng: lưu ảnh bill vào code/procurement/invoices/ rồi điền 1 dòng vào bảng dưới (cột Thành tiền tự tính)",
    )

    headers = [
        "Mã đơn",
        "Ngày mua",
        "Bước mua",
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
    dv_step = DataValidation(type="list", formula1='"Bước 1,Bước 2,Bước 3,Phát sinh"', allow_blank=True)
    dv_bom = DataValidation(type="list", formula1='"BOM-01,BOM-02,BOM-03,BOM-04,BOM-05,BOM-06,BOM-07,BOM-08,KHAC"', allow_blank=True)
    dv_payer = DataValidation(type="list", formula1='"Minh,Hưng,Giang,Bảo"', allow_blank=True)
    dv_pay = DataValidation(type="list", formula1='"Đã thanh toán,Chờ thanh toán,Đã hoàn tiền"', allow_blank=True)

    ws.add_data_validation(dv_step)
    ws.add_data_validation(dv_bom)
    ws.add_data_validation(dv_payer)
    ws.add_data_validation(dv_pay)
    dv_step.add("C5:C100")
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
        ("ESP32-01", "BOM-01", "Bo ESP32-S3 #1", "Bàn hàn / phát triển firmware (Giang)", "Chưa mua", "", "Chưa mua", "Ưu tiên mua Bước 1 (M1)"),
        ("ESP32-02", "BOM-01", "Bo ESP32-S3 #2", "Bàn kiểm thử QA (Minh)", "Chưa mua", "", "Chưa mua", "Mua Bước 2"),
        ("ESP32-03", "BOM-01", "Bo ESP32-S3 #3", "Giữ nguyên dự phòng buổi demo", "Chưa mua", "", "Chưa mua", "Mua Bước 2"),
        ("TFT-01", "BOM-02", "Màn TFT IPS 1,54\" ST7789 #1", "Lắp máy chính #1", "Chưa mua", "", "Chưa mua", "Mua Bước 1"),
        ("TFT-02", "BOM-02", "Màn TFT IPS 1,54\" ST7789 #2", "Dự phòng / máy QA #2", "Chưa mua", "", "Chưa mua", "Mua Bước 3"),
        ("DS3231-01", "BOM-04", "Module DS3231 + CR2032 #1", "Lắp máy chính #1", "Chưa mua", "", "Chưa mua", "Mua Bước 1"),
        ("DS3231-02", "BOM-04", "Module DS3231 + CR2032 #2", "Dự phòng / máy QA #2", "Chưa mua", "", "Chưa mua", "Mua Bước 3"),
        ("MPR121-01", "BOM-05", "Module MPR121 #1", "Linh kiện cứu nhánh lá đồng", "Chưa mua", "", "Chưa mua", "Mua Bước 3 nếu cần"),
        ("MPR121-02", "BOM-05", "Module MPR121 #2", "Dự phòng nhánh lá đồng", "Chưa mua", "", "Chưa mua", "Mua Bước 3 nếu cần"),
        ("PAD-01", "BOM-06", "Bộ lá đồng + dây + 3 nút #1", "Thử pad lá đồng & máy #1", "Chưa mua", "", "Chưa mua", "Mua Bước 1"),
        ("PAD-02", "BOM-06", "Bộ lá đồng + dây + 3 nút #2", "Máy QA #2", "Chưa mua", "", "Chưa mua", "Mua Bước 2"),
        ("PAD-03", "BOM-06", "Bộ lá đồng + dây + 3 nút #3", "Dự phòng demo #3", "Chưa mua", "", "Chưa mua", "Mua Bước 2"),
        ("BN16HF-SET1", "BOM-08", "2 nút bấm bệt BN16HF (cặp #1)", "Dựng UC1 đầu tiên (Giang G2)", "Chưa mua", "", "Chưa mua", "Mua Bước 1 (60.000 đ)"),
        ("BN16HF-SET2", "BOM-08", "4 nút bấm bệt BN16HF (cặp #2-3)", "Máy QA & dự phòng demo", "Chưa mua", "", "Chưa mua", "Mua Bước 2 (120.000 đ)"),
        ("CASE-01", "BOM-07", "Vỏ in 3D #1", "Thân máy thanh ngang #1", "Chưa mua", "", "Chưa mua", "In Bước 1"),
        ("CASE-02", "BOM-07", "Vỏ in 3D #2", "Thân máy dự phòng #2", "Chưa mua", "", "Chưa mua", "In Bước 3"),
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
    set_col_widths(ws, {1: 14, 2: 10, 3: 30, 4: 32, 5: 15, 6: 14, 7: 16, 8: 34})


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    build_tong_quan(wb)
    build_bom_ke_hoach(wb)
    build_chi_phi_hoa_don(wb)
    build_ban_giao_thiet_bi(wb)
    wb.save(OUT_PATH)
    print(f"Generated: {OUT_PATH}")


if __name__ == "__main__":
    main()
