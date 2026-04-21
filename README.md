# detail-page-generator · 电商商品详情页生成器

> 基于 HTML + Jinja2 + Playwright 的模板化详情页渲染管线。**一份 YAML → 多平台详情页图片**(淘宝长图 / 微信小店 / 小红书九宫格)。

原始用例是 AMC 数学竞赛备考教材/服务的详情页批量生成,但模板系统与数据结构是**通用教育/服务类电商**。想卖什么换成自己的 YAML 即可。

---

## 亮点

- **7 种商品类型模板**覆盖:教材 / 模考 / 真题 / 报名服务 / 体验课 / 规划陪跑 / 打包组合
- **3 套视觉主题**:azure(清新蓝)/ crimson(红金高端)/ indigo(深蓝稳重)· 单字段切换
- **多平台一键产出**:淘宝 750px 长图 + 切片 · 小红书 1242×1660 九宫格
- **批量管线**:一份赛事 catalog → 47 SKU × 2 平台一次渲染
- **内置 Claude Skill**:`.claude/skills/article-to-detail-page/` · 喂一篇文章自动走 4 步流程生成详情页

---

## 快速上手

### 1. 安装

```bash
git clone <repo-url>
cd detail-page-generator
pip install -r requirements.txt
playwright install chromium
```

### 2. 跑一个示例

```bash
# 渲染 AMC10 教材详情页(淘宝)
python src/render.py amc10_textbook

# 三主题对比
python src/render_themes.py
```

产物在 `output/amc10_textbook/` · 含 `_full.png` 整页 + 按 section 切片的 PNG。

### 3. 做自己的 SKU

1. 从 `config/` 复制一份同类 SKU 的 YAML(如 `amc10_textbook.yaml`)
2. 改 `product_type` / `theme` / 各 section 文案
3. `python src/render.py <new_sku_name>`

---

## 目录结构

```
detail-page-generator/
├── .claude/
│   └── skills/
│       └── article-to-detail-page/
│           └── SKILL.md                    # Claude Code Skill 定义
├── config/
│   ├── amc10_textbook.yaml                 # 7 种 product_type 各 1 个样例
│   ├── amc10_mock_sprint_50.yaml
│   ├── amc10_past_2020_2024_paper_full.yaml
│   ├── amc10_reg_online_spring.yaml
│   ├── amc10_trial_live_2h.yaml
│   ├── amc10_plan_contest_year.yaml
│   ├── amc10_bundle_full.yaml
│   ├── amc1012_reg_2026_preseason.yaml     # 从公众号文章转出的实战案例
│   └── competitions/
│       ├── amc10.yaml                      # 赛事级 catalog(47 SKU 清单)
│       └── amc12.yaml
├── templates/
│   ├── design_system.css                   # 主题 CSS 变量 + 共享组件
│   ├── detail_textbook.html                # 7 种淘宝/微信小店模板
│   ├── detail_mock_test.html
│   ├── detail_past_papers.html
│   ├── detail_registration.html
│   ├── detail_trial_class.html
│   ├── detail_planning.html
│   ├── detail_bundle.html
│   └── detail_xhs.html                     # 小红书九宫格(跨品类复用)
├── src/
│   ├── render.py                           # 淘宝/微信小店渲染 (750×auto · 2x)
│   ├── render_xhs.py                       # 小红书渲染 (1242×1660 × 7)
│   ├── render_themes.py                    # 同 SKU 跑 3 主题对比
│   ├── render_all.py                       # 赛事级批量渲染
│   ├── generate_skus.py                    # catalog → 单品 YAML 批量扩写
│   └── scaffold_contest.py                 # 新赛事骨架生成器
└── output/                                 # 渲染产物(已 gitignore)
```

---

## 7 种商品模板

| product_type | 样例 SKU | 核心结构 |
|---|---|---|
| `textbook` | 赛事教材 | 13 屏 · 含题型策略 / 对比选购 |
| `mock_test` | 水平测试 | 8 屏 · 诊断报告为核心 |
| `past_papers` | 真题合集 | 9 屏 · 含纸质 vs PDF 对比 |
| `registration` | 报名服务 | 8 屏 · 服务流程 + 关键时间点 |
| `trial_class` | 体验/试听课 | 9 屏 · 老师风格 + 体验 vs 正式对比 |
| `planning` | 赛事规划 | 9 屏 · 交付物清单 · 推荐 crimson |
| `bundle` | 打包组合 | 9 屏 · 含单买 vs 打包价差对比 |

详细字段规格看 `templates/detail_<product_type>.html`,或参考同品类样例 YAML。

---

## 3 套视觉主题

在 SKU YAML 顶层设 `theme: <name>`:

- `azure`(默认)清新蓝 · 日常款 / 低客单价
- `crimson` 红金高端 · 年度规划 / 全家桶 / 精品款 / 新赛季启动
- `indigo` 深蓝稳重 · 可按需启用

主题通过 `design_system.css` 的 CSS 变量切换,所有组件自动适配。跑 `python src/render_themes.py` 可以同 SKU 对比三主题。

---

## 平台适配

| 平台 | 尺寸 | 产物 | 备注 |
|---|---|---|---|
| **淘宝** | 750px 宽 · 长图 | `output/<sku>/_full.png` + `A-NN-*.png` 切片 | `_full.png` 可整图上传;切片用于分屏避免过长 |
| **微信小店** | 750px 宽 · 长图 | **直接复用淘宝产物** | 详情图规格与淘宝一致,无需二次渲染 |
| **小红书** | 1242×1660 × 7 张 | `output/<sku>/xhs/X-NN-*.png` | 九宫格格式 · 按卡片顺序上传 |

字号按**手机端阅读**调过,淘宝上传后在手机查看不会偏小。

---

## 命令参考

```bash
# 单 SKU 渲染
python src/render.py <sku_name>                  # 淘宝/微信小店
python src/render_xhs.py <sku_name>              # 小红书九宫格
python src/render_themes.py                      # 同 SKU 3 主题对比

# 从赛事 catalog 批量扩写 SKU YAML
python src/generate_skus.py <contest>            # 输出到 config/generated/

# 赛事级批量渲染(47 SKU × 2 平台 · 约 4 分钟)
python src/render_all.py <contest>               # 全平台
python src/render_all.py <contest> taobao        # 仅淘宝
python src/render_all.py <contest> xhs           # 仅小红书

# 新赛事骨架生成器
python src/scaffold_contest.py <code> "<name>" --grade 11,12 --theme crimson
```

---

## Claude Skill 集成

仓库内置 `.claude/skills/article-to-detail-page/SKILL.md`,搭配 [Claude Code](https://docs.claude.com/claude-code) 使用:

```
> 把 article.html 里的【xxx 主题】做成一个 crimson 主题的详情页
```

Claude 会按 4 步走:
1. **核心内容提炼** — BeautifulSoup 抽正文,丢掉导流/无关块
2. **大纲生成** — 映射到 product_type · 给 section × 要点表
3. **文案填充** — 按模板字段生成每屏 copy
4. **YAML + 渲染** — 写 config + 调 `render.py` 出 PNG

每步都会把产物给你确认再进入下一步。不会一把梭到成品。

---

## 扩展

- **新增商品类型**:在 `templates/` 加 `detail_<type>.html` · 样式复用 `design_system.css`
- **新增主题**:在 `design_system.css` 加 `.theme-<name> { --primary: ... }` 块
- **新增平台**:参考 `src/render_xhs.py` · 每平台一个渲染器 + 一个模板

---

## 技术栈

- Python 3.10+
- [Jinja2](https://jinja.palletsprojects.com/) 模板引擎
- [Playwright](https://playwright.dev/) 无头 Chromium 截图
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) 文章文本抽取(Skill 用)
- PyYAML

---

## License

MIT · see [LICENSE](LICENSE).
