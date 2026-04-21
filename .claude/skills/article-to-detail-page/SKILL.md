---
name: article-to-detail-page
description: 把一篇公众号/小红书文章或营销素材转成电商商品详情页(淘宝 750 长图 / 小红书 1242 九宫格 / 微信小店复用淘宝产物)。用于基于已有文案快速产出 SKU 详情页图片。调用方式:用户提供文章路径 + 要做成的子主题 + 主题色。
---

# Article → E-commerce Detail Page

把一篇文章(公众号推文 / 小红书 / 产品介绍 Markdown 等)转成一张电商商品详情页。产出 PNG 图片,可直接上淘宝 / 微信小店 / 小红书。

**必须分四步走 · 每步都把产物给用户看 · 用户确认后再进入下一步。不要一步到位。**

---

## 触发方式(用户输入格式)

典型输入:
> "把 <文章路径> 里的【<子主题>】做成一个 <颜色> 主题的详情页"

如果用户没给齐,要主动问:
- 文章路径(HTML / MD / 直接粘贴文本都行)
- 要包装的子主题(一篇文章可能有多个卖点块,让用户指定)
- 商品类型(可按文章内容推断,但推断结果要告诉用户)
- 主题色:`azure`(日常蓝)/ `crimson`(红金高端)/ `indigo`(深蓝稳重)
- 是否需要小红书九宫格(默认只做淘宝)

---

## Step 1 · 核心内容提炼

**目标:从原文抽出详情页能用的素材 · 丢掉导流 / 无关竞品 List 等杂质。**

HTML 文章用 BeautifulSoup 提取正文(公众号正文在 `div#js_content`)。微信推文通常是 4MB 单文件,不能直接 Read,要走脚本:

```python
import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from bs4 import BeautifulSoup
html = open('<path>', encoding='utf-8').read()
content = BeautifulSoup(html, 'html.parser').find('div', id='js_content')
text = re.sub(r'\n{2,}', '\n', content.get_text(separator='\n', strip=True))
open('D:/tmp_article.txt', 'w', encoding='utf-8').write(text)
```

然后 Read `D:/tmp_article.txt` 看纯文字。

从文本里抽出(每类 3-8 条即可,多了反而不聚焦):
- **商品定位**:一句话讲这个 SKU 是什么
- **赛事 / 产品背书**:主办方 / 参赛规模 / 名校认可等权威信号
- **核心卖点**:差异化的利益点(考位 / 福利 / 代办 / 陪跑 等)
- **受众分层**:不同用户怎么选
- **关键时间 / 价格**
- **常见疑问素材**:选赛 / 资格 / 费用 / 售后

**呈现给用户 → 等确认再走 Step 2。**

---

## Step 2 · 大纲

**目标:按 product_type 映射到现成模板,给出 section × 要点表。**

现有 7 种 `product_type`(对应 `templates/detail_*.html`):

| product_type | 何时用 | Section 结构 |
|---|---|---|
| `textbook` | 教材 / 图书 | hero / overview / highlights / structure / strategy / comparison / audience / faq / shipping / cta(13 屏) |
| `mock_test` | 水平测试 / 诊断 | hero / pains / composition / report / flow / audience / faq / cta(8 屏) |
| `past_papers` | 真题合集 | hero / content / solution / usage / audience / form / shipping / faq / cta(9 屏) |
| `registration` | 考位 / 报名服务 | hero / pains / service / flow / timeline / audience / faq / cta(8 屏 · audience 可省略) |
| `trial_class` | 体验课 / 试听 | hero / why / content / teacher / flow / vs / audience / faq / cta(9 屏) |
| `planning` | 赛事规划 / 留学陪跑 | hero / pains / service / methodology / flow / deliverables / audience / faq / cta(9 屏 · 推荐 crimson) |
| `bundle` | 打包组合 | hero / components / savings / fit / flow / audience / shipping / faq / cta(9 屏 · 推荐 crimson) |

**推断规则**:
- 有"报名 / 考位 / 代办" → `registration`
- 有"模考 / 诊断 / 水平测试" → `mock_test`
- 有"真题 / 试卷" → `past_papers`
- 有"体验课 / 试听 / 1 小时直播" → `trial_class`
- 有"1 对 1 / 规划 / 陪跑 / 年度 / 季度" → `planning`
- 有"打包 / 组合 / 全家桶 / 套餐" → `bundle`
- 其余"教材 / 图书" → `textbook`

**输出 section × 要点表**,例如:

| # | Section | 内容点 |
|---|---|---|
| S01 | Hero | chip = xxx / title = xxx / tagline = xxx / features 3 格 / kvs 3 条 |
| S02 | Pains | bad 5 条 / good 5 条 |
| ... |

同时把"可选微调项"列给用户拍板(要不要保留 audience 屏 / 要不要加对比屏 / FAQ 放 N 问 等)。

**呈现 → 等确认再走 Step 3。**

---

## Step 3 · 文案填充

**目标:把 Step 2 的要点填成具体 copy。**

### 业务规则(必须遵守)

1. **无物流语言**:这个项目是"付款后联系客服获取资料"模式 · 绝对不要写"发货 / 快递 / 物流 / 包邮 / 顺丰 / 48 小时内发出"。纸质教材可写"确认地址后寄出",但时效不承诺具体天数。
2. **CTA 不用"立即购买"**:用"联系客服 →" / "扫码咨询顾问 →" 等适配私域引流的措辞。
3. **FAQ 4-5 问刚好**:10 问会挤 · 优先选差异化最强的(选赛 / 资格 / 福利 / 紧迫感 / 退款)。一些可合并(如"成绩 + 退款" 合一问)。
4. **Pains bad/good 一一对应 5 条**:bad 5 条痛点 / good 5 条对应解法。
5. **Hero features 正好 3 格**:再多会挤。
6. **Service / Components grid-4 正好 4 格**。
7. **Flow roadmap 4-6 步**:多于 6 步会超屏。
8. **Timeline 4-6 个节点**。

### 每个字段长度参考

- `hero.title`:12-20 字 · 最大信息密度
- `hero.tagline`:20-40 字 · 一句话讲清价值
- `features[i].desc`:10-18 字 · 一眼能读
- `pains.bad[i] / good[i]`:15-25 字 · 口语化
- `service[i].desc`:15-25 字
- `flow[i].desc`:20-35 字
- `timeline[i].txt`:15-25 字
- `faq[i].a`:60-120 字 · 可较长但要有信息增量

**呈现文案 → 等确认再走 Step 4。**

---

## Step 4 · 写 YAML + 渲染

### YAML 位置
- **手写样本 SKU**:`config/<sku_name>.yaml`
- **从 catalog 批量扩写**:`config/generated/<sku_name>.yaml`(由 `src/generate_skus.py` 生成)

SKU 文件名规则(kebab_case 下划线):`<contest>_<product>_<dimension>.yaml`,例如 `amc10_reg_online_spring.yaml`。

### YAML 顶层必填字段

```yaml
sku_id: AMC10-REG-ONLINE-SPRING     # 大写 · 短横线
product_type: registration           # 决定用哪个模板
theme: crimson                       # azure / crimson / indigo
title: 2026 AMC10/12 新赛季预报名   # 店铺标题
hero: { ... }
# ... 按 product_type 对应模板的字段继续
```

具体字段参考同类 SKU 样本:
- `config/amc10_textbook.yaml` — textbook
- `config/amc10_mock_sprint_50.yaml` — mock_test
- `config/amc10_past_2020_2024_paper_full.yaml` — past_papers
- `config/amc10_reg_online_spring.yaml` — registration
- `config/amc10_trial_live_2h.yaml` — trial_class
- `config/amc10_plan_contest_year.yaml` — planning
- `config/amc10_bundle_full.yaml` — bundle

### 渲染命令

```bash
# 淘宝 / 微信小店(750px 长图 · 2x · 按 section 切片)
python src/render.py <sku_name>

# 小红书九宫格(1242×1660 × 7 张)
python src/render_xhs.py <sku_name>

# 三主题对比(可选 · 看看换色效果)
python src/render_themes.py
```

产物在 `output/<sku_name>/`:
- `_full.png` — 整页长图(可直接整图上传)
- `A-01-hero.png`, `A-02-pains.png`, ... — 按 section 切片(避免过长)
- `xhs/X-01-*.png` 到 `X-07-*.png` — 小红书 7 张卡片

### 用 markdown 链接把产物列给用户

```
- [_full.png](output/<sku_name>/_full.png)
- [A-01-hero.png](output/<sku_name>/A-01-hero.png)
- ...
```

---

## 主题选择建议

| theme | 场景 |
|---|---|
| `azure` | 日常款 / 低客单价 / 清新系 |
| `crimson` | 新赛季启动 / 打包精品 / 年度规划 / 红金高端 |
| `indigo` | 稳重学术 / 专业服务 |

主题通过 `templates/design_system.css` 的 CSS 变量切换 · 所有组件自动适配。

---

## 修改循环

用户说"再改改" / "那里不对"时:
1. 改对应 YAML 字段(不要动模板,除非是结构性问题)
2. 重跑 `python src/render.py <sku_name>`
3. 只把变动的切片 + 新的 `_full.png` 链接给用户

**避免常见误区**:
- 不要直接去改已生成的 PNG · 永远从 YAML 重新渲染
- 不要轻易动 templates/ 下的 HTML(改一个会影响所有同 product_type 的 SKU)
- 模板字段不够用时,优先给 YAML 加新字段 + 模板加 `{% if %}` 条件块

---

## 一个完整示例(参考)

输入:`2026新赛季AMC10&12数学赛事报名正式启动.html` + 子主题"预报名开启" + crimson

输出路径:`output/amc1012_reg_2026_preseason/`

YAML:`config/amc1012_reg_2026_preseason.yaml`

7 屏切片:hero / pains / service / flow / timeline / faq / cta(audience 配置里省略)
