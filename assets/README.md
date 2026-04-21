# assets/ · 素材目录

放图进来,渲染时通过 YAML 字段引用,模板会把相对路径转成绝对 `file://` URL 供 Playwright 加载。

---

## 目录用途

| 子目录 | 用途 | 用在哪些 SKU | 图片格式建议 |
|---|---|---|---|
| `achievements/` | 学生战绩海报 | 所有 SKU 通用(通过 `achievements` section 启用) | JPG · 宽 ≥ 686px |
| `testimonials/` | 学生/家长好评截图 | 所有 SKU 通用(通过 `testimonials` section) | JPG · 宽 ≥ 600px |
| `teachers/` | 真人讲师头像 | `trial_class` / `planning` 模板 | PNG 方图 · 400×400+ |
| `books/<sku_name>/` | 教材实拍 · 按 SKU 分子目录 | `textbook` 模板 | JPG · 清晰大图 |
| `samples/past_papers/` | 真题样题截图 | `past_papers` 模板 | PNG |
| `samples/mock_report/` | 诊断报告样例截图 | `mock_test` 模板 | PNG |
| `samples/textbook_interior/` | 教材内页截图 | `textbook` 模板 | PNG |

---

## 命名规则

- 用小写英文 + 下划线:`2024_amc10_distinction.jpg` / `parent_amy_5star.jpg`
- 不要用中文文件名(Playwright 在某些情况加载会失败)
- 按场景 + 编号排序:`interior_01.jpg` / `interior_02.jpg`

---

## 在 YAML 里引用

路径相对 repo 根。示例:

```yaml
# 战绩海报 section
achievements:
  caption: STUDENT RESULTS
  title: 学生拿奖记录
  items:
    - { image: "assets/achievements/2024_amc10_distinction.jpg", caption: "2024 AMC10 全球卓越奖 · 张同学" }
    - { image: "assets/achievements/2024_aime_qualifier.jpg", caption: "AIME 晋级 · 李同学" }

# 好评 section
testimonials:
  caption: WHAT PARENTS SAY
  title: 真实好评
  items:
    - { image: "assets/testimonials/parent_amy_5star.jpg", quote: "孩子从 60 分进步到 105 分" }
    - { image: "assets/testimonials/parent_bob_5star.jpg" }

# textbook 里加实拍 + 内页
book_photos:
  - "assets/books/amc10_textbook/cover.jpg"
  - "assets/books/amc10_textbook/interior_01.jpg"
  - "assets/books/amc10_textbook/interior_02.jpg"

# trial_class teacher 升级
teacher:
  photo: "assets/teachers/zhang_doctor.jpg"
  name: 张博士
  title: AMC12/AIME 主讲
```

---

## 大小与优化

- 上限建议单图 < 500KB(过大会拖慢 Playwright 渲染 + 上传)
- 可先用 [tinypng.com](https://tinypng.com) 压缩一次再上传
- 裁成接近最终显示比例(避免模板里做 `object-fit: cover` 时丢掉重要信息)
