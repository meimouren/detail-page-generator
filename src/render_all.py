"""
F2 · 批量渲染器
读 config/competitions/<contest>.yaml → 对所有 SKU 渲染 淘宝 + 小红书 两平台产物
浏览器实例全过程复用,避免每个 SKU 都冷启动 Chromium。
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
TPL_DIR = ROOT / "templates"
CFG_DIR = ROOT / "config"
OUT_DIR = ROOT / "output"

TAOBAO_WIDTH = 750
TAOBAO_SCALE = 2
XHS_WIDTH = 1242
XHS_HEIGHT = 1660


def load_catalog(contest: str) -> dict:
    with (CFG_DIR / "competitions" / f"{contest.lower()}.yaml").open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_sku(sku_name: str) -> dict | None:
    for c in (CFG_DIR / f"{sku_name}.yaml", CFG_DIR / "generated" / f"{sku_name}.yaml"):
        if c.exists():
            with c.open(encoding="utf-8") as f:
                return yaml.safe_load(f)
    return None


def render_html(sku: dict, template_name: str, css: str, env: Environment) -> str:
    tpl = env.get_template(template_name)
    return tpl.render(sku=sku, design_system_css=css)


def collect_sku_ids(catalog: dict) -> list[str]:
    ids = []
    for cat in ("mock_tests", "past_papers", "registrations", "trial_classes",
                "textbooks", "plannings", "bundles"):
        for item in catalog.get(cat, []):
            ids.append(item["id"].lower().replace("-", "_"))
    return ids


def render_taobao(page, sku: dict, sku_name: str, env: Environment, css: str) -> int:
    tpl_name = f"detail_{sku['product_type']}.html"
    html = render_html(sku, tpl_name, css, env)
    out_dir = OUT_DIR / sku_name
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "preview.html").write_text(html, encoding="utf-8")
    page.set_content(html, wait_until="networkidle")
    page.screenshot(path=str(out_dir / "_full.png"), full_page=True)
    sections = page.locator("section")
    count = sections.count()
    for i in range(count):
        sec = sections.nth(i)
        did = sec.get_attribute("data-id") or f"s{i+1:02d}"
        sec.screenshot(path=str(out_dir / f"A-{i+1:02d}-{did}.png"))
    return count


def render_xhs(page, sku: dict, sku_name: str, env: Environment, css: str) -> int:
    html = render_html(sku, "detail_xhs.html", css, env)
    out_dir = OUT_DIR / sku_name / "xhs"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "preview.html").write_text(html, encoding="utf-8")
    page.set_content(html, wait_until="networkidle")
    cards = page.locator(".xhs-card")
    count = cards.count()
    for i in range(count):
        card = cards.nth(i)
        did = card.get_attribute("data-id") or f"c{i+1:02d}"
        card.screenshot(path=str(out_dir / f"X-{i+1:02d}-{did}.png"))
    return count


def main(contest: str, platforms: tuple[str, ...] = ("taobao", "xhs")) -> None:
    catalog = load_catalog(contest)
    sku_ids = collect_sku_ids(catalog)
    total = len(sku_ids)
    print(f"[batch] contest={contest} · {total} SKUs · platforms={platforms}\n")

    env = Environment(loader=FileSystemLoader(TPL_DIR), autoescape=select_autoescape(["html"]))
    css = (TPL_DIR / "design_system.css").read_text(encoding="utf-8")

    t0 = time.time()
    ok, skipped, failed = 0, 0, 0

    with sync_playwright() as p:
        browser = p.chromium.launch()

        if "taobao" in platforms:
            tb_ctx = browser.new_context(
                viewport={"width": TAOBAO_WIDTH, "height": 1000},
                device_scale_factor=TAOBAO_SCALE,
            )
            tb_page = tb_ctx.new_page()

        if "xhs" in platforms:
            xhs_ctx = browser.new_context(
                viewport={"width": XHS_WIDTH + 80, "height": XHS_HEIGHT},
                device_scale_factor=1,
            )
            xhs_page = xhs_ctx.new_page()

        for idx, sku_name in enumerate(sku_ids, 1):
            sku = load_sku(sku_name)
            if sku is None:
                print(f"[{idx:02d}/{total}] SKIP {sku_name} (yaml missing)")
                skipped += 1
                continue
            try:
                parts = []
                if "taobao" in platforms:
                    n = render_taobao(tb_page, sku, sku_name, env, css)
                    parts.append(f"tb={n}")
                if "xhs" in platforms:
                    n = render_xhs(xhs_page, sku, sku_name, env, css)
                    parts.append(f"xhs={n}")
                print(f"[{idx:02d}/{total}] OK   {sku_name} · " + " · ".join(parts))
                ok += 1
            except Exception as e:
                print(f"[{idx:02d}/{total}] FAIL {sku_name} · {type(e).__name__}: {e}")
                failed += 1

        browser.close()

    dt = time.time() - t0
    print(f"\n[DONE] {ok} ok · {skipped} skipped · {failed} failed · {dt:.1f}s")
    print(f"       output -> {OUT_DIR}")


if __name__ == "__main__":
    contest = sys.argv[1] if len(sys.argv) > 1 else "amc10"
    platforms = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("taobao", "xhs")
    main(contest, platforms)
