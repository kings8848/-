# -*- coding: utf-8 -*-
"""
킹스양조장 | 리큐르 품목제조보고(원재료) 중 '추출액·청·농축액' 사용 제품 찾기
- 식품안전나라 Open API (서비스 C002: 식품(첨가물)품목제조보고(원재료)) 사용
- 국내 PC에서 실행하세요 (해외 접속은 차단될 수 있음)
- 사용법:
    1) 식품안전나라(foodsafetykorea.go.kr) > 공공데이터 활용 > 인증키 발급
    2) pip install requests openpyxl
    3) python liqueur_extract_search.py 발급받은키
- 결과: 리큐르_추출액_원재료.xlsx
"""
import sys, time, requests
from openpyxl import Workbook

KEY = sys.argv[1] if len(sys.argv) > 1 else "sample"
SVC = "C002"
TYPES = ["리큐르", "일반증류주", "기타주류"]          # 비교용으로 함께 조회
WORDS = ["추출액", "추출물", "청", "당침", "농축액", "원액", "엑기스", "발효액"]
STEP = 1000

def fetch(dtype, start, end):
    url = f"https://openapi.foodsafetykorea.go.kr/api/{KEY}/{SVC}/json/{start}/{end}/PRDLST_DCNM={dtype}"
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    body = r.json().get(SVC, {})
    code = body.get("RESULT", {}).get("CODE", "")
    return body.get("row", []) or [], int(body.get("total_count", 0) or 0), code

wb = Workbook(); ws = wb.active; ws.title = "추출액사용"
ws.append(["식품유형", "업체명", "제품명", "품목제조번호", "보고일자", "매칭단어", "원재료"])
allws = wb.create_sheet("전체"); allws.append(["식품유형", "업체명", "제품명", "품목제조번호", "보고일자", "원재료"])

for t in TYPES:
    start, total = 1, None
    while True:
        rows, cnt, code = fetch(t, start, start + STEP - 1)
        total = cnt if total is None else total
        if not rows:
            print(t, "종료", code); break
        for x in rows:
            raw = x.get("RAWMTRL_NM", "") or ""
            base = [x.get("PRDLST_DCNM",""), x.get("BSSH_NM",""), x.get("PRDLST_NM",""),
                    x.get("PRDLST_REPORT_NO",""), x.get("PRMS_DT","")]
            allws.append(base + [raw])
            hit = [w for w in WORDS if w in raw]
            if hit:
                ws.append(base + [",".join(hit), raw])
        print(f"{t}: {start}~{start+len(rows)-1} / {total}")
        start += STEP
        if start > total or KEY == "sample": break
        time.sleep(0.5)

wb.save("리큐르_추출액_원재료.xlsx")
print("저장 완료: 리큐르_추출액_원재료.xlsx")
