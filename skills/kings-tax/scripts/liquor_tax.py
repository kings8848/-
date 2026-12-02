#!/usr/bin/env python3
"""킹스양조장 주세·교육세 계산기 (종가세 주류: 리큐르·일반증류주·소주·약주·청주·과실주).

법령 근거 (2026-12-02 원문 확인, references/statutes.md 참조)
- 주세법 제7조②③: 과세표준 = 제조장 반출가격(주세액 제외)
- 시행령 제5조①: 과세표준 = 제조장판매가격 × (1 - 기준판매비율)
- 시행령 제6조③3호·④: 전통주 용기대금·포장비용은 가격과 구분해 제외
- 주세법 제8조, 시행령 제7조: 전통주 경감(증류주류 100kL까지 50%, 100~200kL 30%;
  발효주류 200kL까지 50%, 200~400kL 30%)
- 교육세법 제5조①4호: 주세액 × 10% (주세율 70% 초과 주류 30%) / 약주는 교육세 없음(제3조4호)

역산식 (가격에 주세·교육세가 포함된 경우)
  X = (P_ex_vat - 용기포장비) / (1 + r*(1-s)*(1+e))
  과세표준 B = X*(1-s),  주세 T = B*r,  교육세 E = T*e
※ 교육세까지 반출가격에서 빼는 방식은 실무 관행. 서면질의로 확정할 항목.

사용 예
  python3 liquor_tax.py --price 10500 --vat-included --qty 3000 --ml 375
  python3 liquor_tax.py --compare 7700,10500,14500 --vat-included --ml 375
  python3 liquor_tax.py --price 10500 --vat-included --container 1500 --qty 3000
"""
import argparse

CATEGORIES = {
    # base_rate, band1_L, band2_L, eligible_limit_L(직전 주조연도), default_ratio, edu_mode
    "liqueur":   (0.72, 100_000, 200_000, 500_000, 0.227, "high"),   # 리큐르 (증류주류)
    "spirits":   (0.72, 100_000, 200_000, 500_000, 0.213, "high"),   # 일반증류주
    "soju":      (0.72, 100_000, 200_000, 500_000, 0.232, "high"),   # 소주
    "yakju":     (0.30, 200_000, 400_000, 1_000_000, 0.211, "none"), # 약주: 교육세 없음
    "cheongju":  (0.30, 200_000, 400_000, 1_000_000, 0.235, "low"),  # 청주
    "fruit":     (0.30, 200_000, 400_000, 1_000_000, 0.200, "low"),  # 과실주
}
# default_ratio(기준판매비율)는 2026 보도 기준 '미검증값'. 고시 원문 확인 전에는 --ratio로 덮어쓸 것.


def reduction_for(cum_l, band1, band2, eligible):
    if not eligible:
        return 0.0
    if cum_l < band1:
        return 0.5
    if cum_l < band2:
        return 0.3
    return 0.0


def per_bottle(price, vat_included, container, r, s, e):
    p = price / 1.1 if vat_included else price
    x = (p - container) / (1 + r * (1 - s) * (1 + e))
    b = x * (1 - s)
    t = b * r
    ed = t * e
    vat = p * 0.1
    return dict(supply=p, x=x, base=b, liquor=t, edu=ed, vat=vat, container=container)


def edu_rates(mode, r, edu_arg):
    if edu_arg is not None:
        return [edu_arg]
    if mode == "none":
        return [0.0]
    if mode == "low":
        return [0.1]
    # 증류주류: 기본세율 72% → 30%, 경감 후 세율(36%·50.4%)은 해석 미확정 → 두 시나리오
    return [0.3, 0.1] if r <= 0.70 else [0.3]


def run(price, a, cat):
    base_rate, b1, b2, lim, dratio, mode = CATEGORIES[cat]
    s = a.ratio if a.ratio is not None else dratio
    liters_each = a.ml / 1000
    rows = []
    # 반출 수량을 경감 구간별로 분할
    remaining, cum = a.qty, a.cumulative_l
    segments = []
    while remaining > 0:
        k = reduction_for(cum, b1, b2, not a.not_eligible)
        nxt = b1 if cum < b1 else (b2 if cum < b2 else float("inf"))
        if k == 0.0:
            nxt = float("inf")
        cap = int((nxt - cum) // liters_each) if nxt != float("inf") else remaining
        n = max(1, min(remaining, cap))
        if segments and segments[-1][0] == k:
            segments[-1] = (k, segments[-1][1] + n)  # 같은 경감구간은 한 줄로 합침
        else:
            segments.append((k, n))
        remaining -= n
        cum += n * liters_each
    for e_mode in edu_rates(mode, base_rate if a.not_eligible else base_rate * 0.5, a.edu):
        tot = dict(liquor=0.0, edu=0.0, vat=0.0, n=0)
        detail = []
        for k, n in segments:
            r = base_rate * (1 - k)
            e = e_mode if mode != "high" or a.edu is not None else (0.3 if r > 0.70 else e_mode)
            pb = per_bottle(price, a.vat_included, a.container, r, s, e)
            tot["liquor"] += pb["liquor"] * n
            tot["edu"] += pb["edu"] * n
            tot["vat"] += pb["vat"] * n
            tot["n"] += n
            detail.append((k, r, e, n, pb))
        rows.append((e_mode, s, detail, tot))
    return rows


def fmt(v):
    return f"{v:,.0f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--price", type=float, help="통상가격(병당). 주세·교육세 포함 가격")
    ap.add_argument("--compare", help="여러 가격 비교. 예: 7700,10500,14500")
    ap.add_argument("--vat-included", action="store_true", help="가격이 부가세 포함이면 지정")
    ap.add_argument("--container", type=float, default=0.0, help="병당 용기·포장비(부가세 별도). 전통주는 과세표준에서 제외")
    ap.add_argument("--qty", type=int, default=1, help="반출 병 수")
    ap.add_argument("--ml", type=float, default=375, help="병 용량 mL")
    ap.add_argument("--cumulative-l", type=float, default=0.0, help="이번 반출 전 해당 주조연도 누적 과세 반출량(L)")
    ap.add_argument("--category", default="liqueur", choices=CATEGORIES.keys())
    ap.add_argument("--ratio", type=float, help="기준판매비율(예 0.227). 고시 원문값으로 지정 권장")
    ap.add_argument("--edu", type=float, help="교육세율 강제 지정(0.1 또는 0.3). 미지정 시 시나리오 표시")
    ap.add_argument("--not-eligible", action="store_true", help="전통주 경감 요건 미충족")
    ap.add_argument("--shortfall", type=float, help="과소신고 부족세액(주세+교육세). 가산세 추정 모드")
    ap.add_argument("--days", type=int, default=365, help="--shortfall: 납부기한 다음 날부터 납부일까지 일수")
    ap.add_argument("--fraud", action="store_true", help="--shortfall: 부정행위(40%) 적용")
    a = ap.parse_args()

    if a.shortfall is not None:
        # 국세기본법 제47조의3(과소신고 10%, 부정 40%), 제47조의4(납부지연 1일 22/100,000) — 🟡 원문 재확인 대상
        rate = 0.40 if a.fraud else 0.10
        under = a.shortfall * rate
        late = a.shortfall * 0.00022 * a.days
        print("| 항목 | 금액 | 근거(🟡) |\n|---|---|---|")
        print(f"| 부족세액 | {fmt(a.shortfall)} | 추징 |")
        print(f"| 과소신고가산세 {rate*100:.0f}% | {fmt(under)} | 국세기본법 제47조의3 |")
        print(f"| 납부지연가산세 {a.days}일×0.022% | {fmt(late)} | 국세기본법 제47조의4 |")
        print(f"| **합계** | **{fmt(a.shortfall + under + late)}** | |")
        print("\n※ 수정신고 시 기간에 따라 과소신고가산세 감면 가능(국세기본법 제48조). 원문 확인 후 적용.")
        return

    prices = [float(p) for p in a.compare.split(",")] if a.compare else [a.price]
    if prices == [None]:
        ap.error("--price 또는 --compare 필요")

    print(f"[조건] 주종={a.category} 용량={a.ml:.0f}mL 수량={a.qty:,}병 누적반출={a.cumulative_l:,.0f}L "
          f"가격={'부가세포함' if a.vat_included else '부가세별도'} 용기포장비제외={fmt(a.container)}원")
    if a.ratio is None:
        print("[주의] 기준판매비율 기본값은 보도 기준 미검증값입니다. 고시 원문 확인 후 --ratio 지정.")
    print()
    print("| 기준가격 | 교육세율 | 기준판매비율 | 경감구간 | 적용주세율 | 병당 과세표준 | 병당 주세 | 병당 교육세 | 병당 주세+교육세 | 합계 주세+교육세 |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for p in prices:
        for e_mode, s, detail, tot in run(p, a, a.category):
            for k, r, e, n, pb in detail:
                print(f"| {fmt(p)} | {e*100:.0f}% | {s*100:.1f}% | 경감{k*100:.0f}%×{n:,}병 | {r*100:.1f}% | "
                      f"{fmt(pb['base'])} | {fmt(pb['liquor'])} | {fmt(pb['edu'])} | {fmt(pb['liquor']+pb['edu'])} | "
                      f"{fmt((pb['liquor']+pb['edu'])*n)} |")
    print()
    print("※ 원 단위 반올림 표시. 실제 신고서는 국세청 서식의 단수 처리 기준을 따를 것.")


if __name__ == "__main__":
    main()
