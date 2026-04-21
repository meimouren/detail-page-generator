"""
F1 · SKU 内容扩写器
读 config/competitions/<contest>.yaml 的元数据 → 输出 config/generated/<sku>.yaml
每个商品类型按 subtype/scope/form 维度差异化生成详情页全字段。
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CFG_DIR = ROOT / "config"
OUT_DIR = CFG_DIR / "generated"


# ==========================================================================
# 共享工具
# ==========================================================================
def sku_filename(sku_id: str) -> str:
    return sku_id.lower().replace("-", "_") + ".yaml"


def write_yaml(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True, sort_keys=False, width=1000)


def load_catalog(contest_code: str) -> dict:
    path = CFG_DIR / "competitions" / f"{contest_code.lower()}.yaml"
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def base_sku(entry: dict, meta: dict, product_type: str) -> dict:
    return {
        "sku_id": entry["id"],
        "product_type": product_type,
        "theme": entry.get("theme", meta.get("default_theme", "azure")),
        "title": entry["title"],
    }


# ==========================================================================
# mock_test 扩写器
# ==========================================================================
MOCK_SUBTYPE_COPY = {
    "entry": {
        "chip": "入门诊断 · 摸底测试",
        "tagline_suffix": "先摸底 · 再决定怎么备考",
        "pains_bad": [
            "刚接触 AMC · 不知道自己在什么水平",
            "网上一堆资料 · 不知道从哪本开始",
            "不确定要不要投入正式备考",
            "没有基线数据 · 计划无从谈起",
        ],
        "pains_good": [
            "25/50 题覆盖常考知识点分布",
            "出分即知道当前水平段",
            "附知识点薄弱清单 · 下一步有方向",
            "决定要不要备考 · 有数据依据",
        ],
    },
    "progressive": {
        "chip": "进阶摸底 · 题型诊断",
        "tagline_suffix": "按题型给诊断 · 找到提升空间",
        "pains_bad": [
            "刷过一轮基础题 · 不知道还差什么",
            "错题不少 · 但看不出是哪个题型的短板",
            "难度跨度大 · 自己评估不准",
            "不确定该加强什么方向",
        ],
        "pains_good": [
            "题型覆盖全面 · 分项给掌握度",
            "诊断报告按 7 大题型打分",
            "找到短板题型 · 针对性补",
            "为下一阶段计划提供依据",
        ],
    },
    "sprint": {
        "chip": "赛前冲刺 · 实战演练",
        "tagline_suffix": "模拟赛场节奏 · 出拿奖概率预测",
        "pains_bad": [
            "赛前紧张 · 不知道状态如何",
            "平时做题不限时 · 怕临场失速",
            "不清楚离奖项线差几题",
            "只剩 1-2 个月 · 想更精准地补",
        ],
        "pains_good": [
            "严格限时 · 完全模拟赛场压力",
            "按分数段对标历届分数线",
            "出拿奖概率预测 · 定位差距",
            "补弱建议指向具体题型",
        ],
    },
}


def gen_mock_test(entry: dict, meta: dict) -> dict:
    st = entry["subtype"]
    copy = MOCK_SUBTYPE_COPY[st]
    q_count = 50 if "50" in entry["id"] else 25
    duration = entry.get("duration_min", 60)

    sku = base_sku(entry, meta, "mock_test")
    sku.update({
        "hero": {
            "url": f"mock-test / {st}",
            "chip": copy["chip"],
            "title": entry["short_title"] + " · AMC10",
            "tagline": f"{entry['selling_points'][0]} · {copy['tagline_suffix']}",
            "features": [
                {"ico": "题", "title": "题量足", "desc": entry["selling_points"][0]},
                {"ico": "断", "title": "即时诊断", "desc": entry["selling_points"][1] if len(entry["selling_points"]) > 1 else "出分即出诊断报告"},
                {"ico": "补", "title": "补弱方向", "desc": entry["selling_points"][2] if len(entry["selling_points"]) > 2 else "生成弱项清单"},
            ],
            "kvs": [
                f"{q_count} 题 · {duration} 分钟",
                "即测即出报告",
                entry["target_audience"].split("/")[0].strip(),
            ],
        },
        "pains": {"bad": copy["pains_bad"], "good": copy["pains_good"]},
        "composition": [
            {"ico": str(q_count), "title": f"{q_count} 题全真", "desc": entry["selling_points"][0]},
            {"ico": str(duration), "title": f"{duration} 分钟", "desc": "限时作答 · 模拟赛场节奏" if st == "sprint" else "合理时长 · 不急不赶"},
            {"ico": "7", "title": "7 大题型", "desc": "代数 / 几何 / 数论 / 组合 / 概率 / 函数 / 应用题"},
            {"ico": "报", "title": "诊断报告", "desc": "总分 + 题型分 + 补弱建议"},
        ],
        "report": [
            {"title": "总分与分数段", "desc": "对标历届分数线 · 告诉你在哪个水平段"},
            {"title": "题型得分率", "desc": "7 大题型逐个给分率 · 弱项精准定位"},
            {"title": "补弱建议", "desc": "按弱项给下一步学习方向 · 不是只给分数"},
        ],
        "flow": [
            {"title": "领卷开测", "desc": "下单后开通账号 · 任意时间开启"},
            {"title": "限时作答" if st == "sprint" else "按节奏作答",
             "desc": "严格限时模拟赛场" if st == "sprint" else f"{duration} 分钟内完成 · 保持节奏"},
            {"title": "自动出分", "desc": "交卷即时批改 · 总分 + 题型分一键生成"},
            {"title": "诊断建议", "desc": "系统推送诊断报告 + 补弱方向指引"},
        ],
        "audience": [
            {"tag": st.upper(), "txt": entry["target_audience"]},
            {"tag": "想知基线", "txt": "刚启动备考 / 想有数据再做计划"},
            {"tag": "针对性补", "txt": "不想盲目刷 / 想按弱项定向训练"},
        ],
        "faq": [
            {"q": "和其他难度的测试有什么区别?",
             "a": f"这套是{copy['chip'].split('·')[0].strip()}难度,适合{entry['target_audience']}。入门/进阶/冲刺三档按备考阶段选。"},
            {"q": "必须限时做吗?",
             "a": "冲刺套强烈建议限时 · 入门/进阶可按自己节奏,但限时做诊断数据更有参考价值。"},
            {"q": "报告多久出?", "a": "交卷后系统即时批改 · 10 分钟内生成完整诊断报告。"},
            {"q": "可以看解析吗?", "a": "可以。每题含详细解析 · 错题会单独整理供后续复习。"},
            {"q": "分数不理想怎么办?", "a": "诊断报告会指出具体弱项 · 可配合教材或规划服务针对性补。客服可推荐下一步方案。"},
            {"q": "有电子答题本吗?", "a": "全程在线作答 · 无需打印。系统记录答题时间与修改轨迹。"},
        ],
        "cta": {
            "title": f"{copy['chip'].split('·')[0].strip()} · 知道自己差多少",
            "sub": f"{q_count} 题 · {duration} 分钟 · 即测即诊断",
            "btn": "点击咨询客服 →",
        },
    })
    return sku


# ==========================================================================
# past_papers 扩写器
# ==========================================================================
def gen_past_papers(entry: dict, meta: dict) -> dict:
    yr = entry["year_range"]
    form = entry["form"]
    with_sol = entry["with_solutions"]
    form_cn = "纸质版" if form == "paper" else "电子版"
    sol_cn = "含详解" if with_sol else "纯题"

    sku = base_sku(entry, meta, "past_papers")

    paper_or_pdf_block = {}
    if form == "paper":
        paper_or_pdf_block["paper"] = ["印刷清晰 · 可直接书写批注", "按年度装订 · 查阅方便", "翻阅不累眼 · 长时间刷题更稳定", "适合打草稿 + 反复刷"]
        paper_or_pdf_block["pdf"] = ["本商品为纸质版发货", "如需电子版请选对应 PDF SKU", "电子版支持搜索 + 打印", "纸质 + 电子按习惯二选一"]
    else:
        paper_or_pdf_block["paper"] = ["本商品为电子版发货", "如需纸质版请选对应 Paper SKU", "纸质适合书写批注", "按习惯二选一"]
        paper_or_pdf_block["pdf"] = ["即买即下载 · 不等快递", "支持全文搜索与打印", "可拷贝到 iPad 学习", "勘误更新推送电子版"]

    sku.update({
        "hero": {
            "url": f"past-papers / {yr}",
            "chip": f"{yr} 真题 · {form_cn}{sol_cn}",
            "title": f"AMC10 真题合集 {yr}",
            "tagline": f"{entry['selling_points'][0]} · {form_cn}{sol_cn}",
            "features": [
                {"ico": "5", "title": "5 年完整", "desc": entry["selling_points"][0]},
                {"ico": "新" if "2020" in yr else "真", "title": "贴近考情" if "2020" in yr else "经典真题", "desc": entry["selling_points"][1] if len(entry["selling_points"]) > 1 else "全部官方真题"},
                {"ico": "析" if with_sol else "题", "title": "详解到位" if with_sol else "纯题练习", "desc": entry["selling_points"][2] if len(entry["selling_points"]) > 2 else ("每题配三栏解析" if with_sol else "干净做题 + 标准答案")},
            ],
            "kvs": [f"{yr} 真题", form_cn, sol_cn],
        },
        "content": [
            {"ico": "10", "title": "10 套真题", "desc": f"{yr} 每年 A/B 卷齐全 · 共 10 套"},
            {"ico": "250", "title": "250 道题", "desc": "全部官方真题 · 无模拟题填充"},
            {"ico": "析" if with_sol else "答", "title": "详解" if with_sol else "答案", "desc": "每题含三栏详解" if with_sol else "独立答案页 · 不打扰做题"},
            {"ico": "索", "title": "题型索引", "desc": "附题型 × 年份交叉索引 · 专项好找题"},
        ],
        "solution": [
            {"title": "审题要点", "desc": "题干关键信息怎么抓 · 陷阱在哪"},
            {"title": "解题步骤", "desc": "为什么选这条思路 · 判断依据是什么"},
            {"title": "易错提醒", "desc": "常见错法标注 · 计算陷阱点"},
        ] if with_sol else [
            {"title": "干净做题", "desc": "纯题无干扰 · 适合模考式刷题"},
            {"title": "标准答案", "desc": "独立答案页 · 不会一翻就看见"},
            {"title": "需要配详解", "desc": "对解析有需求请选含详解版本"},
        ],
        "usage": [
            {"title": "限时刷", "desc": "按真题时长限时作答 · 模拟赛场节奏"},
            {"title": "对答案", "desc": "先对客观分数 · 错题先重想再看解析"},
            {"title": "看详解" if with_sol else "查答案", "desc": ("三栏解析重点看'为什么这样想'" if with_sol else "确认对错 · 错题标记待补")},
            {"title": "补弱项", "desc": "错题按题型归类 · 找对应章节补 · 再回头重刷"},
        ],
        "audience": [
            {"tag": "启动阶段", "txt": f"建议从 {yr.split('-')[0]}-{int(yr.split('-')[0])+1} 两年开始 · 熟悉题风"},
            {"tag": "强化阶段", "txt": f"全 {yr} 按年份顺练 · 关注题型稳定性"},
            {"tag": "冲刺阶段", "txt": "限时刷近年真题 · 严格模拟赛场"},
        ],
        "form": paper_or_pdf_block,
        "shipping": (
            [{"tag": "发货形式", "txt": "纸质快递 · 默认韵达/京东 · 偏远包邮"},
             {"tag": "发货时效", "txt": "付款 48 小时内发出 · 3-5 天送达"},
             {"tag": "版本说明", "txt": "按店铺当前版本 · 勘误通过店铺消息推送"}]
            if form == "paper" else
            [{"tag": "交付形式", "txt": "付款后即获取下载链接 · 无需等待"},
             {"tag": "文件格式", "txt": "PDF 格式 · 支持电脑/iPad/手机查阅"},
             {"tag": "版本更新", "txt": "勘误与补充材料通过店铺消息推送"}]
        ),
        "faq": [
            {"q": "和其他年段合集有什么不同?", "a": f"这版是 {yr} 真题 · {'最贴近当下考情' if '2020' in yr else '经典真题打基础'}。按备考阶段选年段。"},
            {"q": f"详解到什么程度?" if with_sol else "纯题版和含详解版区别?",
             "a": "每题都有完整三栏解析(审题/步骤/易错)· 不是只给答案。重点讲'为什么这样想'。" if with_sol else "纯题版只有题 + 独立答案页 · 适合模考式刷题。如需学方法建议选含详解版。"},
            {"q": "需要搭配教材吗?", "a": "真题练战力 · 教材学体系。建议先用教材搭知识框架 · 再用真题实战训练。"},
            {"q": "是中文还是英文?", "a": "真题为英文原题(AMC 官方语言)· " + ("详解为中文 · 帮你读懂题的同时训练英文数学术语。" if with_sol else "答案为标准答案(字母选项)。")},
            {"q": "购买后可咨询题目吗?", "a": "购买后遇到不懂的题可找客服 · 复杂题会安排老师回复。"},
            {"q": "有勘误怎么处理?", "a": "通过店铺消息通知 · 提供补充说明。重大更新会整理成补丁 PDF。"},
        ],
        "cta": {
            "title": f"{yr} 真题 · {('贴近当前考情' if '2020' in yr else '打基础选经典')}",
            "sub": f"{form_cn} · {sol_cn} · 10 套完整真题",
            "btn": "点击咨询客服 →",
        },
    })
    return sku


# ==========================================================================
# registration 扩写器
# ==========================================================================
REGION_CN = {"online": "线上", "beijing": "北京", "shanghai": "上海", "guangzhou": "广州",
             "shenzhen": "深圳", "other": "其他城市"}
BATCH_CN = {"spring": "春季", "autumn": "秋季"}


def gen_registration(entry: dict, meta: dict) -> dict:
    region = entry["region"]
    batch = entry["batch"]
    region_cn = REGION_CN[region]
    batch_cn = BATCH_CN[batch]
    is_online = region == "online"

    sku = base_sku(entry, meta, "registration")
    sku.update({
        "hero": {
            "url": f"registration / {region}-{batch}",
            "chip": f"官方渠道 · 考位保留",
            "title": f"AMC10 2025 {batch_cn} · {region_cn}考位",
            "tagline": entry["selling_points"][0] + " · 全流程代办 · 考前到考后一路陪跑",
            "features": [
                {"ico": "官", "title": "官方渠道", "desc": "AMC 授权合作报名 · 考位可查"},
                {"ico": "省", "title": "省心代办", "desc": "从填表到缴费全程代劳"},
                {"ico": "陪", "title": "全程陪跑", "desc": "考前指引 · 平台操作 · 考后答疑"},
            ],
            "kvs": [f"AMC10 · 2025 {batch_cn}", f"{region_cn}考试", "官方渠道 · 考位保留"],
        },
        "pains": {
            "bad": ["官方网站全英文 · 报名表填到怀疑人生", "考位有限 · 犹豫一天就抢不到",
                    "支付美元信用卡 · 流程走不通", "考前通知容易漏 · 临考慌"],
            "good": ["代报表单我们来填 · 你只需确认", "付款即锁考位 · 不用盯时间抢",
                     "人民币付款 · 美元费用我们处理", "关键节点主动提醒 · 不怕漏邮件"],
        },
        "service": [
            {"ico": "报", "title": "考位锁定", "desc": "官方平台考位保留 · 付款即确认"},
            {"ico": "表", "title": "信息代填", "desc": "报名表全程代填 · 你只需确认"},
            {"ico": "付", "title": "费用代付", "desc": "人民币付款 · 美元考试费我们处理"},
            {"ico": "答", "title": "考前答疑", "desc": "平台/考场/注意事项 全程答疑"},
        ],
        "flow": [
            {"title": "下单确认", "desc": "提交考生基本信息 · 24 小时内锁位"},
            {"title": "官方报名", "desc": "代填表单 · 代付考试费 · 返回确认邮件截图"},
            {"title": "考前准备",
             "desc": "考前 1 周推送平台登录教程" if is_online else f"考前推送{region_cn}考场地址与路线"},
            {"title": "考试当天",
             "desc": "全程在线客服待命 · 随时处理突发问题" if is_online else f"{region_cn}考场现场协助"},
        ],
        "timeline": [
            {"tag": "即刻", "txt": "下单后 24 小时内完成考位锁定"},
            {"tag": "考前 4 周", "txt": "推送考试平台账号与登录教程" if is_online else f"确认{region_cn}考场信息"},
            {"tag": "考前 1 周", "txt": "平台模拟操作 · 熟悉界面" if is_online else "考场路线 + 证件清单确认"},
            {"tag": "考试当天", "txt": "客服全程在线 · 随时处理突发问题"},
            {"tag": "考后 2 周", "txt": "官方出分推送 · 协助获取电子证书"},
        ],
        "audience": [
            {"tag": "首次参赛", "txt": "不了解 AMC 报名流程 · 需要全流程代办"},
            {"tag": "怕踩坑", "txt": "英文表格 / 美元付款 / 平台操作 怕出错"},
            {"tag": region_cn, "txt": entry["target_audience"]},
        ],
        "faq": [
            {"q": "考位真的能保证吗?", "a": "付款后 24 小时内完成官方平台考位锁定 · 确认邮件截图发你。如遇不可抗力无法锁位 · 全额退款。"},
            {"q": "什么时候可以开始报名?", "a": f"{batch_cn}批次官方一般开放在{'1-2 月' if batch == 'spring' else '9-10 月'} · 我们提前接单 · 越早下单越稳。"},
            {"q": "在哪里考试?",
             "a": "线上考在家或安静房间即可 · 需带摄像头的电脑。考前发详细设备清单与操作手册。" if is_online else f"{region_cn}官方考点 · 考前会确认具体考场地址与路线。"},
            {"q": "需要额外付费吗?", "a": "本服务已含官方考试费与代办费 · 不需再额外付考试费。"},
            {"q": "考试当天出问题怎么办?", "a": "考试时段有专人在线 · 登录/系统/突发问题随时联系客服。大多数问题 5 分钟内解决。"},
            {"q": "成绩什么时候出?", "a": "官方一般考后 2-3 周出分 · 第一时间推送并协助下载电子证书。"},
            {"q": "可以退款吗?", "a": "未完成官方锁位前 100% 退款;已锁位后按官方规则处理(官方一般不允许退考)。"},
        ],
        "cta": {
            "title": "报名只是第一步 · 我们陪你到考完",
            "sub": f"官方考位保留 · 全流程代办 · {region_cn}考试",
            "btn": "点击咨询客服 →",
        },
    })
    return sku


# ==========================================================================
# trial_class 扩写器
# ==========================================================================
TRIAL_COPY = {
    "live": {"chip": "1 小时直播 · 名师体验", "title": "AMC10 体验课 · 1h 直播", "duration": 60},
    "trial": {"chip": "2 小时直播 · 系统试听", "title": "AMC10 试听课 · 2h 直播", "duration": 120},
    "record": {"chip": "录播回放 · 随时看", "title": "AMC10 体验课 · 录播", "duration": 60},
}


def gen_trial_class(entry: dict, meta: dict) -> dict:
    st = entry["subtype"]
    copy = TRIAL_COPY[st]
    is_live = st in ("live", "trial")
    sku = base_sku(entry, meta, "trial_class")
    sku.update({
        "hero": {
            "url": f"trial-class / {st}",
            "chip": copy["chip"],
            "title": copy["title"],
            "tagline": entry["selling_points"][0] + " · 先试再定要不要报正式课",
            "features": [
                {"ico": f"{copy['duration']//60}h", "title": "完整体验", "desc": entry["selling_points"][0]},
                {"ico": "真", "title": "正式课风格", "desc": entry["selling_points"][1] if len(entry["selling_points"]) > 1 else "对标正式课讲法"},
                {"ico": "讲", "title": "配套讲义", "desc": entry["selling_points"][2] if len(entry["selling_points"]) > 2 else "课后讲义/回放"},
            ],
            "kvs": [f"{copy['duration']} 分钟", "直播互动" if is_live else "录播随时看", "含讲义"],
        },
        "why": {
            "bad": ["看介绍 · 还是不知道老师讲得怎样", "报了才发现风格不合 · 退课麻烦",
                    "一对一试听贵 · 群课又不确定", "录播看不出真实课堂氛围"] if is_live else
                   ["直播时间冲突 · 错过了没办法", "想先看看风格 · 不想被时段绑死"],
            "good": [f"{copy['duration']//60} 小时完整一节 · 节奏风格全感受",
                     "先试再定 · 合适再报正式课",
                     f"{entry['price_range'][0]}-{entry['price_range'][1]} 元低门槛 · 试错成本小",
                     "直播互动 · 和正式课体验一致" if is_live else "录播回放 · 随时暂停反复看"],
        },
        "content": [
            {"ico": "1", "title": "真题演练", "desc": "选近年高频题 · 带做 · 展示思考过程"},
            {"ico": "2", "title": "方法总结", "desc": "这类题怎么识别 · 套路是什么"},
            {"ico": "3", "title": "易错提醒", "desc": "大家最容易踩的坑 · 计算陷阱"},
            {"ico": "4", "title": "备考建议", "desc": "这道题在 AMC 备考中的位置 · 后续怎么练"},
        ],
        "teacher": [
            {"title": "讲'为什么'", "desc": "不是背公式 · 每一步讲背后的判断依据"},
            {"title": "节奏稳", "desc": "不急不躁 · 照顾基础不同的同学"},
            {"title": "互动多" if is_live else "条理清", "desc": "随时互动答疑 · 不会了立刻解决" if is_live else "录播节奏清晰 · 关键点字幕标注"},
        ],
        "flow": [
            {"title": "预约" if is_live else "购买", "desc": "下单后客服对接 · 选适合你的时段" if is_live else "付款即开通 · 无需预约"},
            {"title": "课前准备", "desc": "发送直播链接 + 讲义" if is_live else "发送观看链接 + 讲义"},
            {"title": "上课" if is_live else "观看", "desc": f"{copy['duration']} 分钟完整课 · 直播互动" if is_live else f"{copy['duration']} 分钟录播 · 不限次回看"},
            {"title": "课后回放" if is_live else "讲义下载", "desc": "48 小时内提供回放 · 讲义 PDF 长期保留" if is_live else "讲义 PDF 长期保留"},
        ],
        "vs": {
            "trial": [
                f"{copy['duration']//60} 小时完整一节",
                "固定主题 · 按设定大纲讲",
                "低价试水 · 先看风格",
                "课后讲义 + " + ("回放" if is_live else "长期观看权限"),
            ],
            "formal": ["完整课程包 · 多节串联", "按考试周期系统设计大纲",
                       "含练习 · 作业 · 反馈", "配套答疑群 · 长期陪跑"],
        },
        "audience": [
            {"tag": "犹豫报课", "txt": entry["target_audience"]},
            {"tag": "第一次接触", "txt": "还没上过 AMC 培训课 · 想先试试"},
            {"tag": "比价中", "txt": "在看几家机构 · 想对比风格再决定"},
        ],
        "faq": [
            {"q": "体验课和试听课有什么区别?", "a": f"本课为{copy['chip']} · {copy['duration']} 分钟。体验课偏快速感受 · 试听课对标正式课完整一节。"},
            {"q": "上完可以直接报正式课吗?", "a": "可以。体验课费用在 7 天内报正式课时可抵扣(以店铺当前活动为准)。"},
            {"q": "时间可以选吗?", "a": "可以选常规直播场次(每周 2-3 场)" if is_live else "录播随时观看 · 不限时段。"},
            {"q": "错过直播能看吗?", "a": "直播结束后 48 小时内提供回放 · 有效期 7 天。讲义 PDF 长期下载。" if is_live else "本课为录播 · 不存在错过问题。"},
            {"q": "需要准备什么?", "a": "一台能开摄像头 + 麦克风的电脑,建议配耳机。" if is_live else "一台能播放视频的设备即可 · 建议配耳机。"},
            {"q": "可以退吗?", "a": "预约后超过 24 小时未上课前可退 · 已上课后不支持退款。" if is_live else "未观看前 7 天内可退 · 已开始观看不支持退款。"},
        ],
        "cta": {
            "title": f"{copy['duration']//60} 小时 · 判断要不要报正式课",
            "sub": copy["chip"] + " · 讲思路不讲答案",
            "btn": "点击预约试听 →" if is_live else "点击立即购买 →",
        },
    })
    return sku


# ==========================================================================
# textbook 扩写器
# ==========================================================================
VOLUME_COPY = {
    "basic": {"chip": "基础册 · 打底教材", "title_suffix": "基础册", "focus": "知识点分层 + 题型库构建"},
    "advanced": {"chip": "进阶册 · 冲刺教材", "title_suffix": "进阶册", "focus": "中高难度专项 + 题型策略"},
    "set": {"chip": "套装 · 完整教材", "title_suffix": "基础 + 进阶套装", "focus": "打底到冲刺一套走完"},
}


def gen_textbook(entry: dict, meta: dict) -> dict:
    vol = entry["volume"]
    form = entry["form"]
    form_cn = "纸质版" if form == "paper" else "电子版"
    copy = VOLUME_COPY[vol]

    sku = base_sku(entry, meta, "textbook")
    sku.update({
        "hero": {
            "url": f"textbook / {vol}-{form}",
            "chip": copy["chip"] + " · " + form_cn,
            "title": f"AMC10 备考教材 · {copy['title_suffix']}",
            "tagline": entry["selling_points"][0] + f" · {copy['focus']}",
            "features": [
                {"ico": "体", "title": "体系清晰", "desc": "章节 × 题型 × 难度梯度"},
                {"ico": "析", "title": "解析到位", "desc": entry["selling_points"][1] if len(entry["selling_points"]) > 1 else "关键步骤 + 易错点 + 方法总结"},
                {"ico": "径", "title": "路线可执行", "desc": copy["focus"]},
            ],
            "kvs": [copy["title_suffix"], form_cn, entry["target_audience"].split("/")[0].strip()],
        },
        "pains": {
            "bad": ["资料一堆 · 不知道从哪一章开始", "题做了不少 · 错题反复错 · 方法没沉淀",
                    "解析只给答案 · 不讲'为什么这样想'", "知识点会了 · 换个题型就不会"],
            "good": ["章节结构清晰 · 先会再练", "每题配方法总结 · 错题变资产",
                     "三栏解析:审题/步骤/易错", "题型策略卡 · 快速识别套路"],
        },
        "roadmap": [
            {"title": "打底阶段", "desc": "核心知识点梳理 + 基础题型熟练度训练 · 建立题型库"},
            {"title": "提升阶段", "desc": "题型策略化 — 识别常见套路与变式 · 进入方法论训练"},
            {"title": "冲刺阶段", "desc": "综合与限时训练 — 速度 × 准确率 × 稳定性三维提升"},
        ],
        "structure": [
            {"ico": "章", "title": "章节结构", "desc": "知识点分层梳理 · 先会再练"},
            {"ico": "型", "title": "题型覆盖", "desc": "常考题型集中训练 · 降低懵题率"},
            {"ico": "难", "title": "难度梯度", "desc": "由易到难阶梯上升 · 稳步提升命中率"},
            {"ico": "错", "title": "错题沉淀", "desc": "每章配易错提醒 · 错题不反复踩坑"},
        ],
        "evidence": [
            {"title": "审题要点", "desc": "题干关键信息怎么抓 · 隐藏条件在哪"},
            {"title": "关键步骤", "desc": "为什么用这个方法 · 方法选择判断依据"},
            {"title": "易错提醒", "desc": "常见陷阱与计算失误点集中标注"},
        ],
        "strategy": [
            {"ico": "数", "title": "计数题", "desc": "分类讨论 / 容斥原理 / 构造映射"},
            {"ico": "率", "title": "概率题", "desc": "样本空间拆解 / 条件概率 / 期望"},
            {"ico": "论", "title": "数论题", "desc": "同余 / 质因数分解 / 构造反证"},
            {"ico": "几", "title": "几何题", "desc": "相似比例 / 圆幂角度 / 坐标化"},
        ],
        "audience": [
            {"tag": "基础打底", "txt": "先从基础建立知识点 + 题型库"},
            {"tag": "中等提升", "txt": "查漏补缺 + 强化题型策略"},
            {"tag": "冲刺进阶", "txt": entry["target_audience"]},
        ],
        "choose": [
            {"k": "适合阶段", "a10": "打底 / 入门" if vol == "basic" else ("冲刺 / 进阶" if vol == "advanced" else "打底到冲刺"), "a12": "后续 AMC12 衔接"},
            {"k": "侧重内容", "a10": copy["focus"], "a12": "综合题 + 难度上探"},
            {"k": "推荐顺序", "a10": "先基础后进阶" if vol != "set" else "套装一步到位", "a12": "AMC10 后进阶"},
            {"k": "不确定怎么选", "a10": "优先 AMC10 更稳", "a12": "已有基础可直接上"},
        ],
        "box": (
            [f"AMC10 教材({form_cn}) × {'2 本(基础+进阶)' if vol == 'set' else '1 本'}",
             "配套答案 / 解析册",
             "学习计划表(赠品 · 可打印)",
             "错题本模板(赠品 · 可打印)",
             "勘误更新通过店铺消息同步"]
            if form == "paper" else
            [f"AMC10 教材 PDF × {'2 份(基础+进阶)' if vol == 'set' else '1 份'}",
             "答案解析 PDF(单独文件)",
             "学习计划表 PDF(赠品)",
             "错题本模板 PDF(赠品)",
             "勘误更新通过店铺消息推送"]
        ),
        "shipping": (
            [{"tag": "发货形式", "txt": "纸质书快递 · 默认韵达 / 京东"},
             {"tag": "发货时效", "txt": "付款后 48 小时内发出 · 偏远包邮"},
             {"tag": "版本说明", "txt": "按店铺当前版本发货 · 勘误另补充"}]
            if form == "paper" else
            [{"tag": "交付形式", "txt": "付款后即获取下载链接 · 无需等待"},
             {"tag": "文件格式", "txt": "PDF 格式 · 支持电脑 / iPad / 手机"},
             {"tag": "版本更新", "txt": "勘误与补充材料通过店铺消息推送"}]
        ),
        "support": [
            {"ico": "选", "title": "选购咨询", "desc": "按年级与目标推荐 · 不确定可先聊"},
            {"ico": "下", "title": "资料获取", "desc": "配套资料获取与下载问题协助处理"},
            {"ico": "版", "title": "版本勘误", "desc": "按规则提供更新说明与补充材料"},
            {"ico": "退", "title": "售后保障", "desc": "收货后 7 天内支持无忧退换"},
        ],
        "faq": [
            {"q": "基础一般能学吗?", "a": "可以。建议从 AMC10 基础册开始 · 先把核心知识点与常考题型打牢。"},
            {"q": "和套装比单买怎么选?",
             "a": "零基础一路备考选套装更省心;只差某一册选单册。" if vol != "set" else "套装覆盖基础到进阶 · 打包价比单买优惠。"},
            {"q": f"{form_cn}和{'电子版' if form == 'paper' else '纸质版'}区别?",
             "a": "纸质适合书写批注 · 电子适合搜索与打印。按学习习惯选。"},
            {"q": "建议用多久?", "a": "可按自己节奏分阶段推进:打底 → 强化 → 冲刺。"},
            {"q": "有答案解析吗?", "a": "按发货清单实际为准 · 解析风格参考三栏讲法。"},
            {"q": "适合哪个年级?", "a": "可按基础与目标选。拿不准可咨询客服 · 我们按情况给建议。"},
        ],
        "cta": {
            "title": "系统化教材 · 开启 AMC 备考之路",
            "sub": copy["focus"] + f" · {form_cn}",
            "btn": "点击咨询客服 →",
        },
    })
    return sku


# ==========================================================================
# planning 扩写器
# ==========================================================================
DURATION_CN = {"month": "月度", "quarter": "季度", "year": "年度"}
SCOPE_CN = {"contest": "赛事专项", "college": "留学综合"}


def gen_planning(entry: dict, meta: dict) -> dict:
    scope = entry["scope"]
    dur = entry["duration"]
    dur_cn = DURATION_CN[dur]
    scope_cn = SCOPE_CN[scope]

    sku = base_sku(entry, meta, "planning")
    sku.update({
        "hero": {
            "url": f"planning / {scope}-{dur}",
            "chip": f"{dur_cn}{scope_cn} · 1 对 1",
            "title": f"AMC10 {scope_cn} · {dur_cn}规划",
            "tagline": entry["selling_points"][0] + f" · 按基础 × 目标 × 时间定制路径",
            "features": [
                {"ico": dur_cn[0], "title": f"{dur_cn}陪跑", "desc": ("1 个月" if dur == "month" else ("3 个月" if dur == "quarter" else "12 个月")) + "完整护航"},
                {"ico": "1", "title": "1 对 1 定制", "desc": "按个人基础与目标专属规划"},
                {"ico": "跟", "title": "全程追踪", "desc": "周度任务 + 阶段复盘"},
            ],
            "kvs": [f"{dur_cn}{scope_cn}", "1 对 1 定制", entry["target_audience"].split("/")[0].strip()],
        },
        "pains": {
            "bad": ["资料一堆 · 不知道先看哪本 · 顺序怎么排", "做题凭感觉 · 进度没人盯",
                    "做对做错自己判断 · 不知道弱在哪", "考前临时抱佛脚 · 节奏乱"],
            "good": ["入学诊断后定制路径 · 每月任务明确", "周度追踪 + 阶段复盘 · 节奏不散",
                     "规划师按诊断数据指方向 · 不靠感觉", "按节点推演 · 临场不慌"],
        },
        "service": [
            {"ico": "诊", "title": "入学诊断", "desc": "测评 + 知识点扫描 + 目标对齐"},
            {"ico": "规", "title": "路径定制", "desc": "按基础 × 目标 × 时间给学习地图"},
            {"ico": "跟", "title": "周度追踪", "desc": "每周任务 + 进度反馈"},
            {"ico": "复", "title": "阶段复盘", "desc": "定期复盘会议 · 动态调整节奏"},
        ],
        "methodology": [
            {"title": "诊断先行", "desc": "先做全面诊断 · 拿到客观基线 · 再谈规划"},
            {"title": "路径推演", "desc": "从目标倒推 · 分解到 月 → 周 → 日 的可执行任务"},
            {"title": "闭环追踪", "desc": "学 → 测 → 反馈 → 调整 · 每一步有数据"},
        ],
        "flow": [
            {"title": "入学诊断", "desc": "首次深度沟通 + 能力测评 · 建立基线数据"},
            {"title": "规划交付", "desc": f"5 个工作日内交付{dur_cn}规划书"},
            {"title": "执行陪跑", "desc": "每周任务推送 + 答疑响应 · 规划师全程在线"},
            {"title": "阶段复盘", "desc": "定期复盘会议 · 调整节奏 · 关键节点专题会"},
        ],
        "deliverables": (
            [f"{dur_cn}规划书(PDF · 含目标 + 知识点分布 + 题型训练)",
             "月度/周度任务清单",
             "诊断报告(入学 + 期中 + 期末)",
             "复盘会议纪要",
             "私域答疑通道"]
            if scope == "contest" else
            [f"{dur_cn}留学背景规划书",
             "AMC 与其他活动协同表",
             "文书素材预埋清单",
             "诊断报告(背景综合评估)",
             "复盘会议纪要",
             "私域答疑通道"]
        ) + ([ "AMC10 → AMC12 进阶衔接路线图"] if dur == "year" and scope == "contest" else []),
        "audience": [
            {"tag": dur_cn + ("短期" if dur == "month" else ("标准" if dur == "quarter" else "长线")),
             "txt": entry["target_audience"]},
            {"tag": "需要督促", "txt": "学习能力不差 · 但缺节奏 · 需要外部追踪"},
            {"tag": "系统派", "txt": "不靠感觉驱动 · 希望用数据和计划推进"},
        ],
        "faq": [
            {"q": "规划师是谁?", "a": "授课老师 + 规划师搭档 · 规划师多为 AMC/AIME 奖项或竞赛教研背景。下单后客服匹配。"},
            {"q": "答疑响应快吗?", "a": "微信私域答疑 · 响应时间工作时段 2 小时内 · 非工作时段 24 小时内。"},
            {"q": "学生不够自律能推动吗?", "a": "规划师负责任务推送 + 复盘 · 节奏不会散。但最终学习需学生自己完成 · 我们是路径 + 督促 + 反馈。"},
            {"q": "中途可以换规划师吗?", "a": "可以。匹配度不合适 · 服务期内可免费更换一次规划师。"},
            {"q": "和培训课冲突吗?", "a": "不冲突 · 互补。培训课讲方法 · 规划服务定路径与追踪执行。"},
            {"q": f"和其他{dur_cn}规划区别?", "a": f"月/季/年规划按备考周期选。月度适合短期冲刺 · 季度标准备考 · 年度含完整衔接与长线护航。"},
            {"q": "能退款吗?", "a": "入学诊断完成前 7 天内无理由退款 · 诊断完成后按已使用时长扣除后退差额。"},
        ],
        "cta": {
            "title": f"{dur_cn}护航 · {scope_cn}不掉线",
            "sub": "入学诊断 → 路径定制 → 全程陪跑 → 阶段复盘",
            "btn": "点击预约咨询 →",
        },
    })
    return sku


# ==========================================================================
# bundle 扩写器
# ==========================================================================
def _lookup_component(component_id: str, catalog: dict) -> str:
    for category in ("mock_tests", "past_papers", "registrations", "trial_classes", "textbooks", "plannings"):
        for item in catalog.get(category, []):
            if item["id"] == component_id:
                return item.get("short_title") or item["title"].split("·")[-1].strip()
    return component_id.replace("AMC10-", "").replace("-", " ")


def gen_bundle(entry: dict, meta: dict, catalog: dict | None = None) -> dict:
    components = entry.get("components", [])
    n = len(components)
    comp_titles = [_lookup_component(c, catalog) if catalog else c for c in components]

    sku = base_sku(entry, meta, "bundle")
    sku.update({
        "hero": {
            "url": "bundle / " + entry["id"].lower().split("-")[-1],
            "chip": "打包组合 · " + (entry.get("discount_hint", "限时优惠")),
            "title": entry["title"],
            "tagline": entry["selling_points"][0] + " · " + entry.get("discount_hint", "打包更划算"),
            "features": [
                {"ico": str(n), "title": f"{n} 件配齐", "desc": "按备考闭环搭配 · 一站下单"},
                {"ico": "省", "title": "打包更划算", "desc": entry.get("discount_hint", "相比单买更优惠")},
                {"ico": "闭", "title": "闭环覆盖", "desc": "学 · 练 · 测 / 报 · 试 全流程"},
            ],
            "kvs": ["限时打包价", entry.get("discount_hint", "打包优惠"), "一站配齐"],
        },
        "components": [
            {"ico": str(i + 1), "title": comp_titles[i], "desc": "子 SKU · 详见店铺对应页面"}
            for i in range(min(n, 4))
        ] + ([{"ico": "+", "title": f"共 {n} 件", "desc": "完整清单见商品描述"}] if n > 4 else []),
        "savings": [
            {"title": "打包总价", "desc": f"限时打包 {entry['price_range'][0]}-{entry['price_range'][1]} 元"},
            {"title": "省钱力度", "desc": entry.get("discount_hint", "相比单买更优惠")},
            {"title": "额外福利", "desc": "含赠品与后续抵扣券(以活动为准)"},
        ],
        "fit": {
            "single": ["需要逐个下单 · 凑配耗时", "错过某一件后路径断链",
                       "按原价付全款 · 无折扣", "无配套赠品与抵扣券"],
            "bundle": [f"一次配齐 · {n} 件按备考闭环搭配", "整体打包 · 一次到位不返工",
                       "打包折扣 · " + entry.get("discount_hint", "更划算"),
                       "含赠品与抵扣权益"],
        },
        "flow": [
            {"title": "下单打包", "desc": "一次下单获取全部子 SKU"},
            {"title": "分批交付", "desc": "纸质发快递 · 电子即时开通 · 服务类客服对接"},
            {"title": "按顺序使用", "desc": "建议先基础后进阶 · 先教材后真题 · 按闭环推进"},
            {"title": "后续升级", "desc": "含抵扣券 · 可用于后续正式课或进阶服务"},
        ],
        "audience": [
            {"tag": "完整备考", "txt": entry["target_audience"]},
            {"tag": "省心派", "txt": "不想逐个比价 · 直接一次搞定"},
            {"tag": "家长代购", "txt": "给孩子准备完整资源包 · 不想研究细节"},
        ],
        "shipping": [
            {"tag": "纸质部分", "txt": "48 小时内发出 · 默认韵达 / 京东 · 偏远包邮"},
            {"tag": "电子/服务", "txt": "开通账号即时生效 · 客服对接服务类事项"},
            {"tag": "整体时效", "txt": "全部子 SKU 最迟 48 小时内齐备"},
        ],
        "faq": [
            {"q": "打包内容可以拆开买吗?", "a": "单独 SKU 都有单卖版。但全家桶已按备考闭环搭配 · 整体折扣力度最大。"},
            {"q": "可以替换其中某一件吗?", "a": "可以小幅调换(如教材纸质换电子)· 价格按差额调整 · 客服协助处理。"},
            {"q": "什么时候交付?", "a": "纸质部分 48 小时内发出 · 电子与服务部分同步开通。"},
            {"q": "赠品都是什么?", "a": "学习计划表 + 错题本模板 + 抵扣券(以活动为准)· 客服会一并推送。"},
            {"q": "可以退款吗?", "a": "未开启服务前 7 天内可退 · 已开启按实际使用扣除后退差额。纸质未拆封可退。"},
            {"q": "比单买到底省多少?", "a": entry.get("discount_hint", "打包后相比单买有明显优惠") + " · 加上赠品与抵扣券实际更划算。"},
        ],
        "cta": {
            "title": "一次配齐 · 备考不缺漏",
            "sub": f"{n} 件配齐 · {entry.get('discount_hint', '打包更划算')}",
            "btn": "点击抢购组合 →",
        },
    })
    return sku


# ==========================================================================
# 主入口
# ==========================================================================
GENERATORS = {
    "mock_tests": gen_mock_test,
    "past_papers": gen_past_papers,
    "registrations": gen_registration,
    "trial_classes": gen_trial_class,
    "textbooks": gen_textbook,
    "plannings": gen_planning,
    "bundles": gen_bundle,
}


def main(contest_code: str) -> None:
    catalog = load_catalog(contest_code)
    meta = catalog["meta"]
    total = 0
    for category, gen in GENERATORS.items():
        entries = catalog.get(category, [])
        for entry in entries:
            sku = gen(entry, meta, catalog) if category == "bundles" else gen(entry, meta)
            filename = sku_filename(entry["id"])
            write_yaml(OUT_DIR / filename, sku)
            total += 1
            print(f"  [gen] {filename}")
    print(f"\n[OK] {total} SKU yamls -> {OUT_DIR}")


if __name__ == "__main__":
    contest = sys.argv[1] if len(sys.argv) > 1 else "amc10"
    main(contest)
