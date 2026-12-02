#!/usr/bin/env python3
"""국가법령정보센터(law.go.kr) 현행 법령 원문을 텍스트로 저장하고 조문을 찾는다.

사용 예
  python3 fetch_law.py 주세법시행령 --grep "제5조(" --after 25
  python3 fetch_law.py 교육세법 --out /tmp/edu.txt
  python3 fetch_law.py 조세특례제한법 --grep "농업회사법인"

동작
1) https://www.law.go.kr/법령/<법령명> 에서 lsiSeq(현행본 일련번호)와 efYd(시행일)를 얻고
2) /LSW/lsInfoR.do?lsiSeq=..&efYd=.. 로 본문 전체를 받아 텍스트로 변환한다.
3) 세율표처럼 이미지로 게시된 표는 텍스트에 없다 → --images 로 이미지 URL을 출력해 따로 내려받아 확인.

네트워크: 이 환경 허용 도메인에 law.go.kr / www.law.go.kr 이 있어야 한다.
"""
import argparse, html, re, subprocess, sys, urllib.parse

UA = "Mozilla/5.0"


def curl(url, timeout=120):
    r = subprocess.run(["curl", "-sL", "--max-time", str(timeout), "-A", UA, url],
                       capture_output=True)
    return r.stdout.decode("utf-8", "ignore")


def to_text(t):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    s = re.sub(r"<br\s*/?>|</p>|</div>", "\n", s)
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    s = re.sub(r"[ \t\xa0]+", " ", s)
    return re.sub(r"\n\s*\n+", "\n", s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name", help="법령명(띄어쓰기 없이). 예: 주세법, 주세법시행령, 교육세법")
    ap.add_argument("--out", help="본문 텍스트 저장 경로")
    ap.add_argument("--grep", help="찾을 문자열(정규식)")
    ap.add_argument("--after", type=int, default=15, help="--grep 일치 후 출력할 줄 수")
    ap.add_argument("--images", action="store_true", help="본문 속 이미지(세율표 등) URL 출력")
    a = ap.parse_args()

    page = curl("https://www.law.go.kr/%EB%B2%95%EB%A0%B9/" + urllib.parse.quote(a.name))
    seq = re.search(r"lsiSeq\s*[:=]\s*['\"]?(\d+)", page)
    ef = re.search(r'name="efYd" value="(\d{8})"', page)
    ver = re.search(r"\[시행 [^\]]*\]\s*\[[^\]]*\]", page)
    if not seq:
        sys.exit("lsiSeq를 찾지 못함: 법령명 확인 또는 네트워크 허용 여부 확인")
    print(f"# {a.name} {ver.group(0) if ver else ''} (lsiSeq={seq.group(1)}, efYd={ef.group(1) if ef else '?'})")
    url = (f"https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq={seq.group(1)}"
           f"&efYd={ef.group(1) if ef else ''}&chrClsCd=010202&ancYnChk=0")
    body = ""
    for _ in range(4):  # law.go.kr 은 간헐적으로 짧은 오류 페이지를 반환 → 재시도
        body = curl(url)
        if len(body) >= 2000:
            break
    if len(body) < 2000:
        sys.exit("본문 조회 실패(서버 응답이 짧음). 잠시 후 재시도")
    text = to_text(body)
    if a.out:
        open(a.out, "w").write(text)
        print(f"저장: {a.out} ({len(text):,}자)")
    if a.images:
        for m in sorted(set(re.findall(r"flDownload\.do\?flSeq=\d+", body))):
            print("이미지/첨부:", "https://www.law.go.kr/LSW/" + m)
    if a.grep:
        lines = text.split("\n")
        for i, ln in enumerate(lines):
            if re.search(a.grep, ln):
                print("\n".join(lines[i:i + a.after]))
                print("-----")


if __name__ == "__main__":
    main()
