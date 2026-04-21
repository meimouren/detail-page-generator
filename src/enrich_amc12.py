"""
G · AMC12 骨架填充脚本(一次性)
读 config/competitions/amc12.yaml · 按 AMC12 赛事特性替换所有 TODO 占位 · 写回原文件
AMC12 核心卖点:冲 AIME · 难度高于 AMC10 · 11-12 年级留学冲刺 · 含三角/对数/复数/极坐标
"""
from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "config" / "competitions" / "amc12.yaml"


MOCK_BY_SUBTYPE = {
    "entry": {
        "sp": [
            "25/50 题覆盖 AMC12 高频题型 · 含三角 / 对数 / 复数 / 极坐标",
            "出分即诊断 · 定位当前水平段 · 参照历年 AIME 晋级线",
            "生成薄弱知识点清单 · 告诉你离 100 分 / AIME 还差几步",
        ],
        "ta": "刚从 AMC10 升 AMC12 / 高一高二第一次摸底 / 不确定要不要冲 AIME",
    },
    "progressive": {
        "sp": [
            "按 AMC12 七大题型分项诊断 · 覆盖代数 / 三角 / 数论 / 几何 / 组合 / 概率 / 复杂度",
            "进阶难度 · 对标往年真题 12-20 题水平 · 拉开单项得分差距",
            "诊断报告给出每个题型的掌握度 · 指向要强化的 2-3 个题型",
        ],
        "ta": "已刷过 AMC10 高分 / 正系统备考 AMC12 · 需要阶段性体检",
    },
    "sprint": {
        "sp": [
            "严格 75 分钟限时 · 完全模拟 AMC12 赛场压力与题序",
            "按分数段对标历年 AIME 晋级线(≥100 或前 5%)· 出晋级概率预测",
            "补弱建议指向 22-25 题高分段 · 精准补到分数线附近的薄弱题型",
        ],
        "ta": "赛前 1-2 个月冲刺 / 目标冲 AIME 或 Distinguished Honor Roll",
    },
}


PAST_COPY = {
    "sp": [
        "AMC12 官方真题原卷 · 含历年 AIME 晋级分数线与题型分布",
        "紧贴近年考情 · 含 2022 起三角/对数/复数占比提升的新趋势",
        "每题配三栏解析:思路 + 关键步骤 + 易错点 · 对标冲 AIME 标准",
    ],
}


REG_BY_REGION = {
    "online": {
        "sp": [
            "官方渠道 · MAA 授权国内考点线上考位代报",
            "全流程代办 · 报名 / 确认 / 准考证 / 成绩单 / 证书原件一条龙",
            "考前一周提供 AMC12 赛场 Tips + AIME 晋级对标",
        ],
        "ta": "异地 / 无法到场 · 目标冲 AIME 的 11-12 年级同学",
    },
    "beijing": {
        "sp": [
            "北京线下考点考位保留 · 含交通路线 + 考场平面图",
            "全流程代办 · 含考前集合 + 考后交卷回收",
            "考前一周发放 AMC12 高频题型速览 + 临场策略",
        ],
        "ta": "北京 11-12 年级 · 冲 AIME / 大学申请加分",
    },
    "shanghai": {
        "sp": ["上海线下考点考位保留 · 含交通路线 + 考场平面图",
               "全流程代办 · 含考前集合 + 考后交卷回收",
               "考前一周发放 AMC12 高频题型速览 + 临场策略"],
        "ta": "上海 11-12 年级 · 冲 AIME / 大学申请加分",
    },
    "guangzhou": {
        "sp": ["广州线下考点考位保留 · 含交通路线 + 考场平面图",
               "全流程代办 · 含考前集合 + 考后交卷回收",
               "考前一周发放 AMC12 高频题型速览 + 临场策略"],
        "ta": "广州 11-12 年级 · 冲 AIME / 大学申请加分",
    },
    "shenzhen": {
        "sp": ["深圳线下考点考位保留 · 含交通路线 + 考场平面图",
               "全流程代办 · 含考前集合 + 考后交卷回收",
               "考前一周发放 AMC12 高频题型速览 + 临场策略"],
        "ta": "深圳 11-12 年级 · 冲 AIME / 大学申请加分",
    },
    "other": {
        "sp": [
            "其他城市考点 · 协助定位最近考场 · 含到考场指引",
            "全流程代办 · 异地考务咨询专人对接",
            "考前一周发放 AMC12 高频题型速览 + 临场策略",
        ],
        "ta": "其他城市 11-12 年级 · 需要异地考务支持",
    },
}


TRIAL_BY_SUBTYPE = {
    "live": {
        "sp": [
            "1 小时 AMC12 主讲直播体验 · 含三角 / 对数一道真题详讲",
            "对标正式课风格 · 看讲师节奏与讲法再决定要不要报",
            "课后送 AMC12 高频题型速览 + AIME 晋级路径图",
        ],
        "ta": "犹豫要不要报 AMC12 正式课 · 先试再决定",
    },
    "trial": {
        "sp": [
            "2 小时系统试听 · 覆盖 AMC12 代数 / 三角 / 数论三大模块",
            "对标正式课第一周内容 · 讲完含 5 题随堂练",
            "课后送本次讲义 + 录播回放 + AIME 晋级路径图",
        ],
        "ta": "基本决定报课 · 想先验证讲师与班型合不合适",
    },
    "record": {
        "sp": [
            "AMC12 录播样片 · 真实上课录像无删减",
            "覆盖一道三角真题完整讲解 · 含思路 + 关键步骤 + 易错点",
            "随时观看 · 可反复看到理解为止",
        ],
        "ta": "时差 / 时间不合 · 想自己节奏看看讲课风格",
    },
}


BOOK_BY_KEY = {
    ("basic", "paper"): {
        "sp": [
            "AMC12 基础册 · 覆盖代数 / 几何 / 数论 / 组合四大板块基础题型",
            "每章配诊断小测 + 详解 · 对标 AMC12 真题 1-15 题难度",
            "纸质印刷 · 适合标注 + 反复翻阅 · 附官方真题配套索引",
        ],
        "ta": "刚开始备考 AMC12 / AMC10 升级 · 先补齐基础再上进阶",
    },
    ("basic", "pdf"): {
        "sp": [
            "AMC12 基础册电子版 · 覆盖四大板块基础题型",
            "即买即下载 · 可打印 · 可在 iPad 上批注",
            "对标 AMC12 真题 1-15 题难度 · 含章末诊断小测",
        ],
        "ta": "备考时间紧 · 希望立刻开始 · 习惯电子阅读",
    },
    ("advanced", "paper"): {
        "sp": [
            "AMC12 进阶册 · 聚焦三角 / 对数 / 复数 / 极坐标等 AMC12 独有题型",
            "对标真题 16-25 题难度 · 每类题型含解题套路总结",
            "纸质印刷 · 含 AIME 过渡题型预热 · 为晋级 AIME 做准备",
        ],
        "ta": "基础已过关 · 冲 100 分 / AIME · 要补 AMC12 独有题型",
    },
    ("advanced", "pdf"): {
        "sp": [
            "AMC12 进阶册电子版 · 聚焦三角 / 对数 / 复数 / 极坐标",
            "对标真题 16-25 题难度 · 含 AIME 过渡题型预热",
            "即买即下载 · 支持批注 + 多设备同步",
        ],
        "ta": "已有基础 · 想快速切入高分段训练",
    },
    ("set", "paper"): {
        "sp": [
            "基础 + 进阶 两册套装 · AMC12 完整知识体系一套搞定",
            "两册联动 · 基础→进阶→AIME 过渡无缝衔接",
            "纸质印刷 · 附完整章节索引 + 往年真题对照表",
        ],
        "ta": "完整备考刚需 · 一次配齐基础与进阶",
    },
    ("set", "pdf"): {
        "sp": [
            "基础 + 进阶 两册电子套装 · 一次拿齐",
            "即买即下载 · 跨设备同步 · 可打印",
            "附真题配套索引 + AIME 过渡题型预热",
        ],
        "ta": "完整备考 · 习惯电子阅读或需要反复搜索",
    },
}


PLAN_BY_KEY = {
    ("contest", "month"): {
        "sp": [
            "AMC12 月度 1 对 1 陪跑 · 每周 1 次 + 24h 答疑",
            "按当前真题模考成绩制定 4 周补弱路径",
            "月末出阶段报告 · 对标 AIME 晋级分数线",
        ],
        "ta": "短期集中补弱 / 赛前 1 个月冲分",
    },
    ("contest", "quarter"): {
        "sp": [
            "AMC12 季度 1 对 1 陪跑 · 12 周完整训练周期",
            "基础→进阶→模考 三阶段推进 · 每阶段含诊断+复盘",
            "赛前 2 周安排 3 次限时全真模拟 · 出 AIME 晋级概率预测",
        ],
        "ta": "稳定备考 / 目标冲 AIME · 需要系统陪跑",
    },
    ("contest", "year"): {
        "sp": [
            "AMC12 年度 1 对 1 · 不限时答疑 · 贯穿全备考周期",
            "含 AMC10 → AMC12 → AIME 三阶段完整陪跑",
            "交付物含个人备考档案 / 月度报告 / 真题解析库",
        ],
        "ta": "目标冲 AIME / USAMO · 家长希望全程托管",
    },
    ("college", "month"): {
        "sp": [
            "月度留学背景规划 · 含 AMC12 方向定位",
            "1 次选校规划会 + 1 次 AMC 备考路径会 + 每周进度跟进",
            "输出当月申请节奏表 + AMC12 阶段目标",
        ],
        "ta": "美本申请季 · 同时需要 AMC12 加持",
    },
    ("college", "quarter"): {
        "sp": [
            "季度留学规划 + AMC12 方向陪跑",
            "含选校 / 文书 / 活动 / AMC12 四条线统筹推进",
            "季度报告 · 对标梦校数学相关录取要求",
        ],
        "ta": "留学冲刺期 · 要申请与 AMC12 同步推进",
    },
    ("college", "year"): {
        "sp": [
            "年度留学规划 · AMC12 / AIME 全程托管",
            "顾问 + 学科老师双人配置 · 不限时答疑",
            "交付物含个人申请档案 + AMC 成绩提升报告 + 季度复盘",
        ],
        "ta": "目标前 30 美本 · 需要顶级陪跑与资源",
    },
}


BUNDLE_BY_SUFFIX = {
    "BOOK-REG": {
        "sp": ["AMC12 教材套装 + 考位代报 · 一次配齐备考与报名"],
        "hint": "单买共 ~468 · 打包 349 · 省约 100",
    },
    "BOOK-PAST": {
        "sp": ["AMC12 教材套装 + 5 年真题 · 学完立刻练最新考情"],
        "hint": "单买共 ~276 · 打包 229 · 省约 50",
    },
    "BOOK-TRIAL": {
        "sp": ["AMC12 基础册 + 2h 系统试听 · 书+课一起体验再定"],
        "hint": "单买共 ~118 · 打包 99 · 省约 20",
    },
    "BOOK-PLAN": {
        "sp": ["AMC12 教材套装 + 季度 1v1 规划 · 教材与陪跑一次到位"],
        "hint": "单买共 ~5099 · 打包 4499 · 省约 600",
    },
    "PAST-TRIAL": {
        "sp": ["AMC12 近 5 年真题 PDF + 1h 直播体验 · 低预算快速启动"],
        "hint": "单买共 ~99 · 打包 69 · 省约 30",
    },
    "FULL": {
        "sp": ["AMC12 备考全家桶 · 教材 + 真题 + 模考 + 考位 + 试听 一次配齐"],
        "hint": "单买共 ~999 · 打包 749 · 省约 250",
    },
}


def enrich() -> None:
    data = yaml.safe_load(CAT.read_text(encoding="utf-8"))

    for it in data["mock_tests"]:
        copy = MOCK_BY_SUBTYPE[it["subtype"]]
        it["selling_points"] = copy["sp"]
        it["target_audience"] = copy["ta"]

    for it in data["past_papers"]:
        it["selling_points"] = PAST_COPY["sp"]

    for it in data["registrations"]:
        copy = REG_BY_REGION[it["region"]]
        it["selling_points"] = copy["sp"]
        it["target_audience"] = copy["ta"]

    for it in data["trial_classes"]:
        copy = TRIAL_BY_SUBTYPE[it["subtype"]]
        it["selling_points"] = copy["sp"]
        it["target_audience"] = copy["ta"]

    for it in data["textbooks"]:
        copy = BOOK_BY_KEY[(it["volume"], it["form"])]
        it["selling_points"] = copy["sp"]
        it["target_audience"] = copy["ta"]

    for it in data["plannings"]:
        copy = PLAN_BY_KEY[(it["scope"], it["duration"])]
        it["selling_points"] = copy["sp"]
        it["target_audience"] = copy["ta"]

    for it in data["bundles"]:
        suffix = it["id"].split("BUNDLE-", 1)[1]
        copy = BUNDLE_BY_SUFFIX[suffix]
        it["selling_points"] = copy["sp"]
        it["discount_hint"] = copy["hint"]

    with CAT.open("w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True, sort_keys=False, width=1000)
    print(f"[OK] enriched AMC12 catalog -> {CAT}")


if __name__ == "__main__":
    enrich()
