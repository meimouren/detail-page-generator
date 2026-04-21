"""
G · 赛事 SKU 骨架生成器
按标准品类 × 维度矩阵为新赛事快速产出 catalog skeleton,之后由 Claude 或人工填入赛事特异内容。

使用:
    python src/scaffold_contest.py <code> "<display_name>" [--grade 11,12] [--theme azure]

示例:
    python src/scaffold_contest.py amc12 "AMC12 美国数学竞赛 · 12 年级组" --grade 11,12
"""
from __future__ import annotations

import argparse
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "config" / "competitions"


def build_mock_tests(code: str, name: str) -> list[dict]:
    base_title = name.split("·")[0].strip() if "·" in name else name
    matrix = [
        ("entry", 25, [9.9, 19.9], 60, "入门摸底 25题", f"{base_title} 水平摸底测试 · 入门 25 题"),
        ("entry", 50, [19.9, 39.9], 120, "入门完整 50题", f"{base_title} 完整水平测试 · 入门 50 题"),
        ("progressive", 25, [19.9, 39.9], 60, "进阶摸底 25题", f"{base_title} 进阶水平测试 · 25 题 · 重点题型"),
        ("progressive", 50, [39.9, 69.9], 120, "进阶完整 50题", f"{base_title} 进阶水平测试 · 50 题 · 全题型"),
        ("sprint", 25, [29.9, 59.9], 45, "冲刺模拟 25题", f"{base_title} 冲刺模拟测试 · 25 题 · 限时高压"),
        ("sprint", 50, [59.9, 99.9], 150, "冲刺双套 50题", f"{base_title} 冲刺模拟测试 · 50 题 · 双套赛前演练"),
    ]
    st_tag = {"entry": "ENTRY", "progressive": "PROG", "sprint": "SPRINT"}
    return [
        {
            "id": f"{code.upper()}-MOCK-{st_tag[st]}-{qty}",
            "subtype": st, "title": title, "short_title": short,
            "price_range": pr, "duration_min": dur, "delivery": "online",
            "selling_points": ["TODO: 题量卖点", "TODO: 诊断报告卖点", "TODO: 补弱机制卖点"],
            "target_audience": "TODO: 按 subtype 填写目标人群",
        }
        for st, qty, pr, dur, short, title in matrix
    ]


def build_past_papers(code: str, name: str) -> list[dict]:
    base_title = name.split("·")[0].strip() if "·" in name else name
    year_ranges = [("2010-2014", [49, 79]), ("2015-2019", [59, 89]), ("2020-2024", [79, 109])]
    forms = [("paper", True, "纸质版 · 含详解", 0),
             ("paper", False, "纸质版 · 纯题", -20),
             ("pdf", True, "电子版 · 含详解", -20),
             ("pdf", False, "电子版 · 纯题", -40)]
    out = []
    for yr, base_pr in year_ranges:
        for form, with_sol, suffix, adj in forms:
            pr = [max(9, base_pr[0] + adj), max(19, base_pr[1] + adj)]
            form_tag = "FULL" if with_sol else "ONLY"
            out.append({
                "id": f"{code.upper()}-PAST-{yr}-{form.upper()}-{form_tag}",
                "year_range": yr, "form": form, "with_solutions": with_sol,
                "title": f"{base_title} 真题合集 {yr} · {suffix}",
                "price_range": pr,
                "selling_points": ["TODO: 覆盖范围卖点", "TODO: 内容形态卖点", "TODO: 使用场景卖点"],
            })
    return out


def build_registrations(code: str, name: str) -> list[dict]:
    base_title = name.split("·")[0].strip() if "·" in name else name
    matrix = [
        ("online", "spring", [199, 299]),
        ("online", "autumn", [199, 299]),
        ("beijing", "spring", [299, 499]),
        ("shanghai", "spring", [299, 499]),
        ("guangzhou", "spring", [299, 499]),
        ("shenzhen", "spring", [299, 499]),
        ("other", "spring", [399, 599]),
        ("other", "autumn", [399, 599]),
    ]
    region_cn = {"online": "线上", "beijing": "北京", "shanghai": "上海", "guangzhou": "广州",
                 "shenzhen": "深圳", "other": "其他城市"}
    batch_cn = {"spring": "春季", "autumn": "秋季"}
    return [
        {
            "id": f"{code.upper()}-REG-{reg.upper()[:2] if reg not in ('online','other') else reg.upper()}-{batch.upper()}",
            "region": reg, "batch": batch,
            "title": f"{base_title} 2025 {batch_cn[batch]} · {region_cn[reg]}考位保留服务",
            "price_range": pr, "delivery": "service",
            "selling_points": ["TODO: 官方渠道卖点", "TODO: 代办服务卖点", "TODO: 考前支持卖点"],
            "target_audience": "TODO: 按 region + batch 填写目标人群",
        }
        for reg, batch, pr in matrix
    ]


def build_trial_classes(code: str, name: str) -> list[dict]:
    base_title = name.split("·")[0].strip() if "·" in name else name
    matrix = [
        ("live", "AMC10-TRIAL-LIVE-1H", "1 小时直播体验", [0, 9.9], 60, "live"),
        ("trial", "AMC10-TRIAL-LIVE-2H", "2 小时系统试听", [9.9, 29.9], 120, "live"),
        ("record", "AMC10-TRIAL-RECORD", "录播回放", [0, 9.9], 60, "record"),
    ]
    return [
        {
            "id": tmpl_id.replace("AMC10", code.upper()),
            "subtype": st,
            "title": f"{base_title} 体验课 · {short}",
            "price_range": pr, "duration_min": dur, "delivery": delivery,
            "selling_points": ["TODO: 时长与形态卖点", "TODO: 讲课风格卖点", "TODO: 配套资源卖点"],
            "target_audience": "TODO: 按试听类型填写目标人群",
        }
        for st, tmpl_id, short, pr, dur, delivery in matrix
    ]


def build_textbooks(code: str, name: str) -> list[dict]:
    base_title = name.split("·")[0].strip() if "·" in name else name
    matrix = [
        ("basic", "paper", "基础册 · 纸质版", [68, 108]),
        ("basic", "pdf", "基础册 · 电子版", [39, 69]),
        ("advanced", "paper", "进阶册 · 纸质版", [88, 128]),
        ("advanced", "pdf", "进阶册 · 电子版", [59, 89]),
        ("set", "paper", "基础 + 进阶套装 · 纸质版", [138, 198]),
        ("set", "pdf", "基础 + 进阶套装 · 电子版", [79, 139]),
    ]
    vol_tag = {"basic": "BASIC", "advanced": "ADV", "set": "SET"}
    return [
        {
            "id": f"{code.upper()}-BOOK-{vol_tag[vol]}-{form.upper()}",
            "volume": vol, "form": form,
            "title": f"{base_title} 备考教材 · {short}",
            "price_range": pr,
            "selling_points": ["TODO: 结构卖点", "TODO: 解析卖点", "TODO: 使用场景卖点"],
            "target_audience": "TODO: 按 volume × form 填写目标人群",
        }
        for vol, form, short, pr in matrix
    ]


def build_plannings(code: str, name: str) -> list[dict]:
    base_title = name.split("·")[0].strip() if "·" in name else name
    matrix = [
        ("contest", "month", [999, 1999], "月度专项 · 1 对 1", None),
        ("contest", "quarter", [2999, 4999], "季度专项 · 1 对 1", None),
        ("contest", "year", [8999, 15999], "年度专项 · 1 对 1 · 不限时", "crimson"),
        ("college", "month", [1499, 2999], "月度 · 含 AMC 方向", None),
        ("college", "quarter", [3999, 6999], "季度 · 含 AMC 方向", None),
        ("college", "year", [12999, 29999], "年度 · 含 AMC 方向 · 不限时", "crimson"),
    ]
    return [
        {
            "id": f"{code.upper()}-PLAN-{scope.upper()}-{dur.upper()}",
            "scope": scope, "duration": dur,
            "title": f"{('留学背景规划 · 含 ' + base_title + ' 方向') if scope == 'college' else (base_title + ' 赛事规划 · ' + short)}",
            "price_range": pr, "delivery": "service",
            **({"theme": theme} if theme else {}),
            "selling_points": ["TODO: 陪跑周期卖点", "TODO: 服务强度卖点", "TODO: 交付物卖点"],
            "target_audience": f"TODO: 按 {scope} + {dur} 填写目标人群",
        }
        for scope, dur, pr, short, theme in matrix
    ]


def build_bundles(code: str, name: str) -> list[dict]:
    CODE = code.upper()
    return [
        {
            "id": f"{CODE}-BUNDLE-BOOK-REG",
            "title": f"{CODE} 教材 + 报名 · 打包",
            "components": [f"{CODE}-BOOK-SET-PAPER", f"{CODE}-REG-ONLINE-SPRING"],
            "price_range": [299, 399],
            "discount_hint": "TODO: 折扣幅度",
            "selling_points": ["TODO: 教材 + 考位 组合价值"],
            "target_audience": "确定参赛 / 需要教材与报名一起搞定",
        },
        {
            "id": f"{CODE}-BUNDLE-BOOK-PAST",
            "title": f"{CODE} 教材 + 真题 · 打包",
            "components": [f"{CODE}-BOOK-SET-PAPER", f"{CODE}-PAST-2020-2024-PAPER-FULL"],
            "price_range": [199, 279],
            "discount_hint": "TODO: 折扣幅度",
            "selling_points": ["TODO: 教材 + 真题 组合价值"],
            "target_audience": "刷题派 / 想学完立刻练真题",
        },
        {
            "id": f"{CODE}-BUNDLE-BOOK-TRIAL",
            "title": f"{CODE} 教材 + 体验课 · 打包",
            "components": [f"{CODE}-BOOK-BASIC-PAPER", f"{CODE}-TRIAL-LIVE-2H"],
            "price_range": [79, 129],
            "discount_hint": "TODO: 折扣幅度",
            "selling_points": ["TODO: 教材 + 试听 组合价值"],
            "target_audience": "犹豫要不要报课 / 先试再决定",
        },
        {
            "id": f"{CODE}-BUNDLE-BOOK-PLAN",
            "title": f"{CODE} 教材 + 赛事规划 · 打包",
            "components": [f"{CODE}-BOOK-SET-PAPER", f"{CODE}-PLAN-CONTEST-QUARTER"],
            "price_range": [3099, 5099],
            "discount_hint": "TODO: 折扣幅度",
            "selling_points": ["TODO: 规划 + 教材 组合价值"],
            "target_audience": "高投入备考 / 要规划 + 教材全套",
        },
        {
            "id": f"{CODE}-BUNDLE-PAST-TRIAL",
            "title": f"{CODE} 真题 + 体验课 · 打包",
            "components": [f"{CODE}-PAST-2020-2024-PDF-FULL", f"{CODE}-TRIAL-LIVE-1H"],
            "price_range": [49, 79],
            "discount_hint": "TODO: 折扣幅度",
            "selling_points": ["TODO: 真题 + 试听 组合价值"],
            "target_audience": "轻量备考 / 低预算快速启动",
        },
        {
            "id": f"{CODE}-BUNDLE-FULL",
            "title": f"{CODE} 备考全家桶",
            "components": [
                f"{CODE}-BOOK-SET-PAPER", f"{CODE}-PAST-2020-2024-PAPER-FULL",
                f"{CODE}-MOCK-SPRINT-50", f"{CODE}-REG-ONLINE-SPRING",
                f"{CODE}-TRIAL-LIVE-2H",
            ],
            "price_range": [599, 899],
            "discount_hint": "TODO: 折扣幅度",
            "selling_points": ["TODO: 全家桶组合价值"],
            "target_audience": "完整备考刚需 / 一次配齐省心",
            "theme": "crimson",
        },
    ]


def scaffold(code: str, name: str, grade: list[int], theme: str) -> dict:
    return {
        "meta": {
            "competition_code": code.upper(),
            "competition_name": name,
            "category": "math",
            "target_grade": grade,
            "default_theme": theme,
            "total_products": 41,
            "total_bundles": 6,
            "total_skus": 47,
        },
        "mock_tests": build_mock_tests(code, name),
        "registrations": build_registrations(code, name),
        "past_papers": build_past_papers(code, name),
        "trial_classes": build_trial_classes(code, name),
        "textbooks": build_textbooks(code, name),
        "plannings": build_plannings(code, name),
        "bundles": build_bundles(code, name),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("code", help="赛事代号(小写),例如 amc12 / aime / hmmt")
    ap.add_argument("name", help='完整赛事名,例如 "AMC12 美国数学竞赛 · 12 年级组"')
    ap.add_argument("--grade", default="11,12", help="适用年级,逗号分隔,默认 11,12")
    ap.add_argument("--theme", default="azure", help="默认主题,azure/crimson/indigo")
    args = ap.parse_args()

    grade = [int(g) for g in args.grade.split(",")]
    data = scaffold(args.code, args.name, grade, args.theme)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{args.code.lower()}.yaml"
    with path.open("w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True, sort_keys=False, width=1000)
    total = sum(len(data[k]) for k in ("mock_tests","registrations","past_papers",
                                        "trial_classes","textbooks","plannings","bundles"))
    print(f"[OK] scaffolded {total} SKUs -> {path}")
    print("     TODO: fill in selling_points / target_audience / discount_hint 等字段")


if __name__ == "__main__":
    main()
