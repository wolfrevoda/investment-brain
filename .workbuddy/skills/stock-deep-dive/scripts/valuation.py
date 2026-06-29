#!/usr/bin/env python3
"""个股估值辅助计算脚本 — stock-deep-dive skill 使用。

故意做成无第三方依赖、纯标准库，方便在任何环境直接跑。
计算：PEG、简易两阶段 DCF 内在价值、安全边际、估值历史分位。

用法示例:
  python valuation.py peg --pe 25 --growth 20
  python valuation.py dcf --fcf 100 --growth 12 --years 10 --terminal 3 \
                          --discount 10 --shares 50 --net-cash 0
  python valuation.py margin --price 30 --value 45
  python valuation.py percentile --current 25 --history 18 20 22 30 28 15
"""
import argparse
import json
import sys


def calc_peg(pe: float, growth: float) -> dict:
    """PEG = PE / 盈利增速(%)。<1 通常视为相对低估（仅参考）。"""
    if growth == 0:
        return {"error": "增速为 0，PEG 无意义"}
    peg = pe / growth
    if peg < 1:
        hint = "PEG<1，相对增速看估值不贵（仅参考，需结合增速可持续性）"
    elif peg <= 1.5:
        hint = "PEG 适中"
    else:
        hint = "PEG 偏高，为成长支付的溢价较多，注意证伪风险"
    return {"pe": pe, "growth_pct": growth, "peg": round(peg, 2), "hint": hint}


def calc_dcf(fcf: float, growth: float, years: int, terminal: float,
             discount: float, shares: float, net_cash: float = 0.0) -> dict:
    """简易两阶段自由现金流折现。

    fcf: 当前自由现金流(亿) ; growth: 高速增长期年增速(%)
    years: 高速增长年数 ; terminal: 永续增长率(%)
    discount: 折现率/WACC(%) ; shares: 总股本(亿股)
    net_cash: 净现金(亿，负数表示净负债)
    """
    g = growth / 100.0
    tg = terminal / 100.0
    r = discount / 100.0
    if r <= tg:
        return {"error": "折现率必须大于永续增长率"}

    pv_sum = 0.0
    cf = fcf
    schedule = []
    for year in range(1, years + 1):
        cf = cf * (1 + g)
        pv = cf / ((1 + r) ** year)
        pv_sum += pv
        schedule.append({"year": year, "fcf": round(cf, 2), "pv": round(pv, 2)})

    # 永续期价值（戈登增长模型），折现回现值
    terminal_cf = cf * (1 + tg)
    terminal_value = terminal_cf / (r - tg)
    pv_terminal = terminal_value / ((1 + r) ** years)

    enterprise_value = pv_sum + pv_terminal
    equity_value = enterprise_value + net_cash
    per_share = equity_value / shares if shares else None

    return {
        "assumptions": {
            "fcf_start": fcf, "growth_pct": growth, "years": years,
            "terminal_pct": terminal, "discount_pct": discount,
            "shares": shares, "net_cash": net_cash,
        },
        "pv_explicit": round(pv_sum, 2),
        "pv_terminal": round(pv_terminal, 2),
        "enterprise_value": round(enterprise_value, 2),
        "equity_value": round(equity_value, 2),
        "intrinsic_value_per_share": round(per_share, 2) if per_share else None,
        "note": "简易模型，结果对假设极度敏感，请务必做乐观/中性/悲观三档",
    }


def calc_margin(price: float, value: float) -> dict:
    """安全边际 = (内在价值 - 价格) / 内在价值。"""
    if value <= 0:
        return {"error": "内在价值需为正"}
    margin = (value - price) / value
    if margin >= 0.3:
        hint = "安全边际充足(>=30%)"
    elif margin >= 0:
        hint = "有一定安全边际，但不够厚"
    else:
        hint = "价格高于估值，无安全边际，注意风险"
    return {"price": price, "intrinsic_value": value,
            "margin_of_safety_pct": round(margin * 100, 1), "hint": hint}


def calc_percentile(current: float, history: list) -> dict:
    """当前估值在历史样本中的分位（越低越便宜）。"""
    if not history:
        return {"error": "需提供历史样本"}
    below = sum(1 for h in history if h <= current)
    pct = below / len(history) * 100
    if pct <= 30:
        hint = "处于历史低位区间，相对便宜"
    elif pct <= 70:
        hint = "处于历史中枢"
    else:
        hint = "处于历史高位区间，相对偏贵"
    return {"current": current, "samples": len(history),
            "percentile": round(pct, 1), "hint": hint}


def main():
    p = argparse.ArgumentParser(description="个股估值辅助计算")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("peg"); a.add_argument("--pe", type=float, required=True); a.add_argument("--growth", type=float, required=True)

    b = sub.add_parser("dcf")
    b.add_argument("--fcf", type=float, required=True)
    b.add_argument("--growth", type=float, required=True)
    b.add_argument("--years", type=int, default=10)
    b.add_argument("--terminal", type=float, default=2.5)
    b.add_argument("--discount", type=float, default=10)
    b.add_argument("--shares", type=float, required=True)
    b.add_argument("--net-cash", type=float, default=0.0)

    c = sub.add_parser("margin"); c.add_argument("--price", type=float, required=True); c.add_argument("--value", type=float, required=True)

    d = sub.add_parser("percentile"); d.add_argument("--current", type=float, required=True); d.add_argument("--history", type=float, nargs="+", required=True)

    args = p.parse_args()
    if args.cmd == "peg":
        out = calc_peg(args.pe, args.growth)
    elif args.cmd == "dcf":
        out = calc_dcf(args.fcf, args.growth, args.years, args.terminal,
                       args.discount, args.shares, args.net_cash)
    elif args.cmd == "margin":
        out = calc_margin(args.price, args.value)
    elif args.cmd == "percentile":
        out = calc_percentile(args.current, args.history)
    else:
        p.print_help(); sys.exit(1)

    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
