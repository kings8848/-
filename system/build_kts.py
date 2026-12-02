import datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as L

OUT = "/home/user/-/system/킹스_주세신고시스템_2026Q3-Q4.xlsx"
F = "Arial"
BLUE = Font(name=F, color="0000FF")
BOLD = Font(name=F, bold=True)
BASE = Font(name=F)
GREEN = Font(name=F, color="008000")
TITLE = Font(name=F, bold=True, size=14)
YEL = PatternFill("solid", fgColor="FFFF00")
HDR = PatternFill("solid", fgColor="DDD5EE")   # 연보라(자색옥수수 톤) 헤더
WARN = PatternFill("solid", fgColor="FDE2E2")
thin = Side(style="thin", color="BBBBBB")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WON = '#,##0;(#,##0);"-"'
WON1 = '#,##0.0;(#,##0.0);"-"'
PCT = '0.0%;(0.0%);"-"'
DATE = "yyyy-mm-dd"

wb = Workbook()

def hdr(ws, row, labels, widths=None):
    for i, t in enumerate(labels, 1):
        c = ws.cell(row=row, column=i, value=t)
        c.font = BOLD; c.fill = HDR; c.border = BOX
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[L(i)].width = w

# ───────────────────────── 1. 사용법
ws = wb.active; ws.title = "사용법"
lines = [
    ("킹스양조장 주세 신고 시스템 (2026년 9~12월 반출분 → 2027.1.25. 4분기 신고)", TITLE),
    ("", BASE),
    ("■ 입력하는 칸: 노란 칸 + 파란 글씨만 입력합니다. 검은 글씨는 자동 계산(수식)이므로 건드리지 않습니다.", BOLD),
    ("1) 기준정보: 교육세율, 경감 자격, '반출대장 첫 입력일 전까지의 올해 누적 반출량(L)'을 확인·입력", BASE),
    ("2) 제품마스터: 제품별 통상가격(신고 출고가격)·용기포장비를 확인. 새 제품·선물세트는 행을 추가", BASE),
    ("3) 반출대장: 출고할 때마다 1줄씩 입력(날짜 순서대로). 6행은 예시이므로 실제 자료로 덮어씁니다", BASE),
    ("4) 분기집계: 4분기(2026-Q4) 표의 값을 주세 과세표준 신고서에 옮겨 적습니다", BASE),
    ("5) 과거신고검증: 2024~2026 3분기 신고서의 실제 납부세액을 입력 → 과다납부(경정청구 후보) 자동 계산", BASE),
    ("6) 체크리스트: 1월 24일까지 할 일", BASE),
    ("", BASE),
    ("■ 계산 원칙 (2026-12-02 법령·고시 원문 확인)", BOLD),
    ("· 과세표준 = 제조장판매가격 × (1 − 기준판매비율)  [주세법 시행령 제5조①, 제5조의2]", BASE),
    ("· 기준판매비율(리큐르): 20.9% (2024.2.1.~2025.12.31., 국세청고시 제2024-6호) / 22.7% (2026.1.1.~, 국세청고시 제2025-29호)", BASE),
    ("· 통상가격 기준 과세: 할인·대량납품(나목), 무상(라목), 직매장(마목), 전통주 통신판매(아목)는 모두 통상가격으로 신고", BASE),
    ("· 전통주 용기·포장비는 과세표준에서 제외(시행령 제6조③3호). 단 주류 가격과 구분 계산 + 원가 증빙 필수", BASE),
    ("· 전통주 경감(증류주류): 주조연도(1/1~12/31) 누적 100kL까지 50%, 100~200kL 30% [시행령 제7조]", BASE),
    ("· 역산식: 병당 X = (단가÷1.1 − 용기포장비) ÷ (1 + 주세율×(1−기준판매비율)×(1+교육세율)), 과세표준 = X×(1−기준판매비율)", BASE),
    ("", BASE),
    ("■ 확정되지 않은 값 (서면질의로 확정 후 기준정보 수정)", BOLD),
    ("· 교육세율: 기존 원가계산서는 10% 적용. 교육세법 제5조①4호 나목 해석(경감 후 36%가 기준인지)은 서면질의 대상", BASE),
    ("· 통상가격: 제품마스터의 신고 출고가격(7,700/11,000/16,500)을 통상가격으로 가정. 실제 도매가가 더 높으면 반출대장 '점검' 열에 경고", BASE),
    ("· 2024년 1월 반출분의 리큐르 기준판매비율(고시 제2024-6호 시행 전): 확인 필요 → 이 시스템은 0%로 계산", BASE),
    ("· 원 미만 처리는 국세청 신고서 서식 기준을 따릅니다(이 표는 반올림 표시만)", BASE),
    ("", BASE),
    ("■ 이 파일은 세무사 검증용 근거자료입니다. 신고 전 세무사 확인을 권장합니다.", BOLD),
]
for i, (t, f) in enumerate(lines, 1):
    c = ws.cell(row=i, column=1, value=t); c.font = f
ws.column_dimensions["A"].width = 150

# ───────────────────────── 2. 기준정보
g = wb.create_sheet("기준정보")
g["A1"] = "기준정보 (세율·비율·경감)"; g["A1"].font = TITLE
hdr(g, 3, ["항목", "값", "근거 / 메모"], [38, 16, 90])
rows = [
    ("기본 주세율(리큐르, 증류주류)", 0.72, PCT, False, "주세법 제8조①3호 (리큐르는 제5조①3호마목 증류주류)"),
    ("교육세율", 0.10, PCT, True, "기존 출고가격 원가계산서 적용값 10%. 교육세법 제5조①4호(70% 초과 주류 30%) 해석 확정 전 — 서면질의 후 수정"),
    ("부가가치세율", 0.10, PCT, False, "부가가치세법"),
    ("전통주 경감 자격(Y/N)", "Y", None, True, "직전 주조연도 과세 반출량 500kL 이하 (시행령 제7조②2호)"),
    ("50% 경감 누적 상한(L)", 100000, '#,##0', False, "시행령 제7조⑤2호가목: 먼저 반출된 100kL"),
    ("30% 경감 누적 상한(L)", 200000, '#,##0', False, "시행령 제7조⑤2호나목: 100kL 초과 200kL 이하"),
    ("이월 누적 연도", 2026, '0', True, "아래 이월 누적 반출량이 속한 주조연도"),
    ("이월 누적 반출량(L)", 0, '#,##0.0', True, "반출대장 첫 입력일 전까지 그 해 과세 반출량 합계(예: 2026.1.1.~8.31.). 대표님 입력"),
]
for i, (k, v, fmt, inp, note) in enumerate(rows, 4):
    g.cell(row=i, column=1, value=k).font = BASE
    c = g.cell(row=i, column=2, value=v); c.font = BLUE
    if fmt: c.number_format = fmt
    if inp: c.fill = YEL
    g.cell(row=i, column=3, value=note).font = BASE
# 참조 주소
RATE, EDU, VAT, ELIG, B1, B2, CYEAR, CARRY = ("기준정보!$B$4", "기준정보!$B$5", "기준정보!$B$6", "기준정보!$B$7",
                                               "기준정보!$B$8", "기준정보!$B$9", "기준정보!$B$10", "기준정보!$B$11")
g["A14"] = "기준판매비율 (리큐르)"; g["A14"].font = BOLD
hdr_r = 15
for i, t in enumerate(["시작일", "종료일", "리큐르 비율", "근거(국가법령정보센터 원문 확인 2026-12-02)"], 1):
    c = g.cell(row=hdr_r, column=i, value=t); c.font = BOLD; c.fill = HDR; c.border = BOX
ratio_rows = [
    (dt.date(2024, 2, 1), dt.date(2025, 12, 31), 0.209, "국세청고시 제2024-6호(2024.1.31., 시행 2024.2.1.) 제3조②1호마목"),
    (dt.date(2026, 1, 1), None, 0.227, "국세청고시 제2025-29호(2025.12.31., 시행 2026.1.1.) 제3조②1호마목 — 종료일: 다음 고시 전까지"),
]
for i, (s, e, r, src) in enumerate(ratio_rows, hdr_r + 1):
    g.cell(row=i, column=1, value=s).number_format = DATE
    c = g.cell(row=i, column=2, value=e if e else "다음 고시 전까지")
    if e: c.number_format = DATE
    c = g.cell(row=i, column=3, value=r); c.number_format = PCT; c.font = BLUE
    g.cell(row=i, column=4, value=src)
    for col in (1, 2):
        g.cell(row=i, column=col).font = BLUE
RSTART, RVAL = "기준정보!$A$16:$A$17", "기준정보!$C$16:$C$17"
g["A19"] = "※ 새 고시가 나오면 18행에 추가하고, 반출대장·과거신고검증의 LOOKUP 범위(A16:A17, C16:C17)를 18행까지 늘립니다."
g["A19"].font = Font(name=F, italic=True)

# ───────────────────────── 3. 제품마스터
p = wb.create_sheet("제품마스터")
p["A1"] = "제품마스터 (통상가격은 같은 용량·용기·포장 규격 기준)"; p["A1"].font = TITLE
hdr(p, 3, ["제품코드", "제품명", "도수", "용량(mL)", "통상가격\n(신고 출고가격, 부가세 포함)", "용기·포장비\n(병당, 부가세 별도, 분리제외분)",
           "소비자가\n(참고)", "기존 원가계산서 과세표준\n(병당, 검산용)", "출처 / 메모"], [12, 18, 8, 10, 18, 20, 12, 20, 70])
prods = [
    ("KB17", "금배주 17도", 17, 375, 7700, 0, 14500, 5014.33),
    ("KB25", "금배주 25도", 25, 375, 11000, 0, 19500, 7163.32),
    ("KB40", "금배주 40도", 40, 375, 16500, 0, 29500, 10744.99),
]
for i, row in enumerate(prods, 4):
    for j, v in enumerate(row, 1):
        c = p.cell(row=i, column=j, value=v); c.font = BLUE; c.border = BOX
        if j in (5, 6, 7): c.number_format = WON
        if j == 8: c.number_format = '#,##0.00'
        if j in (5, 6): c.fill = YEL
    p.cell(row=i, column=9, value="대표님 제공: 출고가격신고용 원가계산서(주세 36%·교육세 10%·기준판매비율 미반영). 용기·포장비는 원가 증빙 확보 후 입력").font = BASE
for r in range(7, 16):
    for j in range(1, 9):
        c = p.cell(row=r, column=j); c.border = BOX; c.font = BLUE
        if j in (5, 6, 7): c.number_format = WON
p["A17"] = "※ 7~15행: 봉신설주·선물세트 등 추가 제품 입력란. 포장이 다르면 별도 제품코드로 만듭니다."
p["A17"].font = Font(name=F, italic=True)
PM_CODE, PM_ML, PM_PRICE, PM_CONT, PM_NAME = ("제품마스터!$A$4:$A$15", "제품마스터!$D$4:$D$15", "제품마스터!$E$4:$E$15",
                                              "제품마스터!$F$4:$F$15", "제품마스터!$B$4:$B$15")

# ───────────────────────── 4. 반출대장
d = wb.create_sheet("반출대장")
d["A1"] = "반출대장 (출고할 때마다 1줄, 날짜 순서대로 입력)"; d["A1"].font = TITLE
d["A2"] = "노란 열(A~G)만 입력. H열부터는 자동 계산. 6행은 예시 — 실제 자료로 덮어쓰세요."; d["A2"].font = BASE
d["A3"] = "거래유형: 도매 / 통신판매 / 직매장·방문판매 / 할인·대량납품 / 무상·시음 / 외상고가"; d["A3"].font = BASE
heads = ["반출일", "제품코드", "수량(병)", "거래유형", "실제 판매단가\n(부가세 포함)", "거래처", "증빙번호\n(세금계산서·주문)",
         "연도", "분기", "월", "용량\n(L/병)", "반출량(L)", "이번 반출 전\n주조연도 누적(L)", "경감률", "적용 주세율",
         "기준판매비율", "신고 기준단가\n(부가세 포함)", "용기·포장비\n(병당)", "병당 X\n(주세·교육세 제외)", "과세표준\n(합계)",
         "주세", "교육세", "주세+교육세", "기존방식 주세+교육세\n(기준판매비율·용기비 미적용)", "차이(절감)", "점검"]
widths = [12, 10, 9, 14, 14, 16, 16, 7, 9, 9, 8, 10, 14, 8, 9, 10, 13, 11, 12, 14, 12, 11, 13, 18, 12, 52]
hdr(d, 5, heads, widths)
d.row_dimensions[5].height = 45
N0, N1 = 6, 505
dv_code = DataValidation(type="list", formula1="=제품마스터!$A$4:$A$15", allow_blank=True)
dv_type = DataValidation(type="list", formula1='"도매,통신판매,직매장·방문판매,할인·대량납품,무상·시음,외상고가"', allow_blank=True)
d.add_data_validation(dv_code); d.add_data_validation(dv_type)
dv_code.add(f"B{N0}:B{N1}"); dv_type.add(f"D{N0}:D{N1}")
for r in range(N0, N1 + 1):
    E = f'IF($A{r}="","",'
    f = {
        "H": f'={E}YEAR($A{r}))',
        "I": f'={E}YEAR($A{r})&"-Q"&ROUNDUP(MONTH($A{r})/3,0))',
        "J": f'={E}YEAR($A{r})&"-"&TEXT(MONTH($A{r}),"00"))',
        "K": f'={E}INDEX({PM_ML},MATCH($B{r},{PM_CODE},0))/1000)',
        "L": f'={E}$C{r}*$K{r})',
        "M": f'={E}IF($H{r}={CYEAR},{CARRY},0)+SUMIFS(L$5:L{r-1},H$5:H{r-1},$H{r}))',
        "N": f'={E}IF({ELIG}="Y",IF($M{r}<{B1},0.5,IF($M{r}<{B2},0.3,0)),0))',
        "O": f'={E}{RATE}*(1-$N{r}))',
        "P": f'={E}IFERROR(LOOKUP($A{r},{RSTART},{RVAL}),0))',
        "Q": f'={E}IF(AND($D{r}="외상고가",N($E{r})>INDEX({PM_PRICE},MATCH($B{r},{PM_CODE},0))),$E{r},INDEX({PM_PRICE},MATCH($B{r},{PM_CODE},0))))',
        "R": f'={E}INDEX({PM_CONT},MATCH($B{r},{PM_CODE},0)))',
        "S": f'={E}($Q{r}/(1+{VAT})-$R{r})/(1+$O{r}*(1-$P{r})*(1+{EDU})))',
        "T": f'={E}$S{r}*(1-$P{r})*$C{r})',
        "U": f'={E}$T{r}*$O{r})',
        "V": f'={E}$U{r}*{EDU})',
        "W": f'={E}$U{r}+$V{r})',
        "X": f'={E}($Q{r}/(1+{VAT}))/(1+$O{r}*(1+{EDU}))*$O{r}*(1+{EDU})*$C{r})',
        "Y": f'={E}$X{r}-$W{r})',
        "Z": (f'={E}IF(ISNA(MATCH($B{r},{PM_CODE},0)),"⚠ 제품코드 없음",'
              f'IF(AND($D{r}="도매",N($E{r})>$Q{r}),"⚠ 실제 도매가가 통상가격보다 높음 → 통상가격 재검토(과소신고 위험)",'
              f'IF($D{r}="할인·대량납품","통상가격으로 과세(시행령 제5조①2호나목)",'
              f'IF($D{r}="무상·시음","통상가격으로 과세(라목)",'
              f'IF($D{r}="직매장·방문판매","통상가격으로 과세(마목)",'
              f'IF($D{r}="통신판매","통상가격으로 과세(아목)",'
              f'IF($P{r}=0,"⚠ 기준판매비율 적용기간 밖 — 확인",""))))))))'),
    }
    for col, formula in f.items():
        c = d[f"{col}{r}"]; c.value = formula; c.font = BASE
    for col in "ABCDEFG":
        c = d[f"{col}{r}"]; c.fill = YEL; c.font = BLUE
    d[f"A{r}"].number_format = DATE
    d[f"C{r}"].number_format = '#,##0'
    d[f"E{r}"].number_format = WON
    for col in "LM": d[f"{col}{r}"].number_format = '#,##0.0'
    d[f"K{r}"].number_format = '0.000'
    for col in "NOP": d[f"{col}{r}"].number_format = PCT
    for col in "QRTUVWXY": d[f"{col}{r}"].number_format = WON
    d[f"S{r}"].number_format = '#,##0.00'
# 예시 1행
for col, v in zip("ABCDEFG", [dt.date(2026, 9, 15), "KB17", 120, "도매", 7700, "예시(덮어쓰기)", "예시"]):
    d[f"{col}{N0}"] = v
d[f"A{N0}"].comment = Comment("예시 행입니다. 실제 9월 첫 반출 자료로 덮어쓰세요.", "Claude")
d.freeze_panes = "B6"

# ───────────────────────── 5. 분기집계
s = wb.create_sheet("분기집계")
s["A1"] = "분기·월별 집계 (주세 과세표준 신고서 옮겨 적기용)"; s["A1"].font = TITLE
s["A2"] = "신고기한: 분기 종료 다음 달 25일(주세법 제9조·제11조). 2026-Q3분 기한(2026.10.25.)은 지났으므로 차이는 경정청구·수정신고 검토 대상"
hdr(s, 4, ["분기", "제품코드", "제품명", "반출 병수", "반출량(L)", "과세표준", "주세", "교육세", "주세+교육세",
           "기존방식 주세+교육세", "차이(절감·환급 후보)", "신고기한"], [10, 10, 14, 11, 11, 14, 13, 12, 14, 18, 18, 12])
quarters = [("2026-Q3", dt.date(2026, 10, 25)), ("2026-Q4", dt.date(2027, 1, 25)), ("2027-Q1", dt.date(2027, 4, 25))]
codes = ["KB17", "KB25", "KB40"]
r = 5
D = "반출대장!"
rng = lambda c: f"{D}${c}${N0}:${c}${N1}"
for q, due in quarters:
    first = r
    for code in codes + ["(기타)"]:
        s.cell(row=r, column=1, value=q).font = BASE
        if code == "(기타)":
            s.cell(row=r, column=2, value="기타 제품").font = BASE
            s.cell(row=r, column=3, value="제품마스터 7행 이후").font = BASE
            crit = f'{rng("I")},$A{r}'
            # 기타 = 분기 전체 − 3개 제품
            for j, colsrc in zip(range(4, 12), ["C", "L", "T", "U", "V", "W", "X", "Y"]):
                c = s.cell(row=r, column=j,
                           value=f'=SUMIFS({rng(colsrc)},{crit})-SUM({L(j)}{first}:{L(j)}{r-1})')
                c.number_format = WON if j != 5 else '#,##0.0'; c.font = BASE
        else:
            s.cell(row=r, column=2, value=code).font = BASE
            s.cell(row=r, column=3, value=f'=INDEX({PM_NAME},MATCH($B{r},{PM_CODE},0))').font = GREEN
            for j, colsrc in zip(range(4, 12), ["C", "L", "T", "U", "V", "W", "X", "Y"]):
                c = s.cell(row=r, column=j, value=f'=SUMIFS({rng(colsrc)},{rng("I")},$A{r},{rng("B")},$B{r})')
                c.number_format = WON if j != 5 else '#,##0.0'; c.font = BASE
        c = s.cell(row=r, column=12, value=due); c.number_format = DATE
        r += 1
    s.cell(row=r, column=1, value=q).font = BOLD
    s.cell(row=r, column=2, value="합계").font = BOLD
    for j in range(4, 12):
        c = s.cell(row=r, column=j, value=f"=SUM({L(j)}{first}:{L(j)}{r-1})")
        c.font = BOLD; c.number_format = WON if j != 5 else '#,##0.0'
    for j in range(1, 13):
        s.cell(row=r, column=j).fill = HDR
    r += 2
s.cell(row=r, column=1, value="월별 합계 (9~12월)").font = BOLD
r += 1
for i, t in enumerate(["월", "", "", "반출 병수", "반출량(L)", "과세표준", "주세", "교육세", "주세+교육세", "기존방식", "차이"], 1):
    c = s.cell(row=r, column=i, value=t); c.font = BOLD; c.fill = HDR
r += 1
for m in ["2026-09", "2026-10", "2026-11", "2026-12"]:
    s.cell(row=r, column=1, value=m).font = BASE
    for j, colsrc in zip(range(4, 12), ["C", "L", "T", "U", "V", "W", "X", "Y"]):
        c = s.cell(row=r, column=j, value=f'=SUMIFS({rng(colsrc)},{rng("J")},$A{r})')
        c.number_format = WON if j != 5 else '#,##0.0'; c.font = BASE
    r += 1
r += 1
s.cell(row=r, column=1, value="주조연도 누적 반출량(L, 경감 구간 확인)").font = BOLD
s.cell(row=r + 1, column=1, value="2026년").font = BASE
c = s.cell(row=r + 1, column=4, value=f'={CARRY}*({CYEAR}=2026)+SUMIFS({rng("L")},{rng("H")},2026)')
c.number_format = '#,##0.0'
s.cell(row=r + 1, column=5, value=f'=IF(D{r+1}<{B1},"50% 경감 구간",IF(D{r+1}<{B2},"30% 경감 구간","경감 한도 초과"))')

# ───────────────────────── 6. 과거신고검증
h = wb.create_sheet("과거신고검증")
h["A1"] = "과거 신고 검증 — 기준판매비율 미적용 과다납부(경정청구 후보) 계산"; h["A1"].font = TITLE
h["A2"] = ("노란 칸에 각 분기 주세 신고서의 '제품별 반출 병수'와 '실제 납부한 주세·교육세'를 입력합니다. "
           "정당세액은 제품마스터 통상가격·기준정보 교육세율·적용 주세율(기본 36%)로 다시 계산합니다.")
h["A3"] = "경정청구 기한: 법정신고기한 후 5년(국세기본법 제45조의2 — 🟡 원문 재확인 대상). 2024-Q1은 1월분(고시 시행 전)을 분리해야 하므로 별도 확인"
hdr(h, 5, ["분기", "제품코드", "분기말일", "신고기한", "반출 병수", "적용 주세율", "기준판매비율\n(분기말 기준)",
           "실제 신고 주세", "실제 신고 교육세", "실제 합계", "정당 주세+교육세", "과다납부\n(환급 후보)", "경정청구 기한(5년)", "메모"],
    [10, 10, 12, 12, 11, 10, 12, 14, 14, 14, 16, 16, 16, 40])
qs = []
for y in (2024, 2025, 2026):
    for qn in (1, 2, 3, 4):
        if y == 2026 and qn == 4:
            break
        end = dt.date(y, qn * 3, [31, 30, 30, 31][qn - 1])
        due = dt.date(y + (1 if qn == 4 else 0), 1 if qn == 4 else qn * 3 + 1, 25)
        qs.append((f"{y}-Q{qn}", end, due))
r = 6
for q, end, due in qs:
    for code in codes:
        h.cell(row=r, column=1, value=q)
        h.cell(row=r, column=2, value=code)
        c = h.cell(row=r, column=3, value=end); c.number_format = DATE
        c = h.cell(row=r, column=4, value=due); c.number_format = DATE
        for j in (5, 8, 9):
            c = h.cell(row=r, column=j); c.fill = YEL; c.font = BLUE; c.number_format = WON
        c = h.cell(row=r, column=6, value=0.36); c.font = BLUE; c.fill = YEL; c.number_format = PCT
        c = h.cell(row=r, column=7, value=f'=IFERROR(LOOKUP($C{r},{RSTART},{RVAL}),0)'); c.number_format = PCT
        c = h.cell(row=r, column=10, value=f'=N(H{r})+N(I{r})'); c.number_format = WON
        c = h.cell(row=r, column=11, value=(f'=IF(N(E{r})=0,0,(INDEX({PM_PRICE},MATCH($B{r},{PM_CODE},0))/(1+{VAT})'
                                             f'-INDEX({PM_CONT},MATCH($B{r},{PM_CODE},0)))/(1+F{r}*(1-G{r})*(1+{EDU}))'
                                             f'*(1-G{r})*F{r}*(1+{EDU})*E{r})'))
        c.number_format = WON
        c = h.cell(row=r, column=12, value=f'=IF(J{r}=0,0,J{r}-K{r})'); c.number_format = WON
        c = h.cell(row=r, column=13, value=f'=DATE(YEAR(D{r})+5,MONTH(D{r}),DAY(D{r}))'); c.number_format = DATE
        if q == "2024-Q1":
            h.cell(row=r, column=14, value="1월분은 기준판매비율 0%로 분리 계산 필요")
        r += 1
h.cell(row=r, column=1, value="합계").font = BOLD
for j in (5, 8, 9, 10, 11, 12):
    c = h.cell(row=r, column=j, value=f"=SUM({L(j)}6:{L(j)}{r-1})"); c.font = BOLD; c.number_format = WON
h.cell(row=r + 1, column=1, value="※ 실제 신고 합계가 0인 행은 과다납부를 0으로 표시합니다. 가격 변경 이력이 있으면 해당 분기 행의 통상가격을 별도 검토하세요.").font = Font(name=F, italic=True)
h.freeze_panes = "C6"

# ───────────────────────── 7. 체크리스트
k = wb.create_sheet("체크리스트")
k["A1"] = "2027.1.24.까지 체크리스트 (4분기 신고 2027.1.25.)"; k["A1"].font = TITLE
hdr(k, 3, ["순위", "할 일", "기한", "완료(O)", "필요 자료 / 근거"], [6, 60, 12, 9, 70])
tasks = [
    (1, "2026년 3분기 주세 신고서 확인: 기준판매비율 적용 여부, 교육세율, 신고 가격", dt.date(2026, 12, 10), "홈택스 신고서 사본, 주류 반출명세"),
    (2, "2026.1.1.~8.31. 누적 과세 반출량(L) → 기준정보 B11 입력", dt.date(2026, 12, 10), "1~3분기 신고서 반출 수량"),
    (3, "9~12월 반출 자료를 반출대장에 입력(날짜순)", dt.date(2027, 1, 10), "세금계산서, 거래명세표, 온라인 주문내역"),
    (4, "반출대장 '점검' 열 ⚠ 경고 0건 확인(특히 도매가 > 통상가격)", dt.date(2027, 1, 12), "거래처별 실제 단가"),
    (5, "과거신고검증 시트에 2024-Q1~2026-Q3 신고값 입력 → 과다납부 금액 확인", dt.date(2027, 1, 15), "2024~2026 주세 신고서"),
    (6, "교육세율·통상가격 서면질의 접수(회신 전에는 현행 신고 기준 유지)", dt.date(2026, 12, 20), "kings-tax 스킬 템플릿 A·B"),
    (7, "용기·포장비 원가표 작성(병·마개·라벨·박스 매입 증빙) → 제품마스터 F열", dt.date(2027, 1, 15), "매입 세금계산서. 기존 원가계산서에 포함됐는지 먼저 확인(중복 차감 금지)"),
    (8, "세무사에게 분기집계·과거신고검증 시트 검토 요청", dt.date(2027, 1, 20), "이 파일"),
    (9, "4분기 주세 과세표준 신고·납부(분기집계 2026-Q4 합계 사용)", dt.date(2027, 1, 24), "주세법 제9조·제11조, 기한 1.25."),
    (10, "과다납부 확인 시 경정청구서 제출(3분기 이전분)", dt.date(2027, 1, 31), "국세기본법 제45조의2"),
]
for i, (n, t, due, src) in enumerate(tasks, 4):
    k.cell(row=i, column=1, value=n)
    k.cell(row=i, column=2, value=t)
    c = k.cell(row=i, column=3, value=due); c.number_format = DATE
    c = k.cell(row=i, column=4); c.fill = YEL
    k.cell(row=i, column=5, value=src)
k.cell(row=15, column=2, value="완료 개수").font = BOLD
k.cell(row=15, column=4, value='=COUNTIF(D4:D13,"O")&" / 10"').font = BOLD

for wsx in wb.worksheets:
    for row in wsx.iter_rows():
        for c in row:
            if c.font is None or c.font.name != F:
                c.font = Font(name=F, bold=c.font.bold if c.font else False, color=c.font.color if c.font else None,
                              size=c.font.size if c.font else 11, italic=c.font.italic if c.font else False)

import os
os.makedirs(os.path.dirname(OUT), exist_ok=True)
wb.save(OUT)
print("saved", OUT)
