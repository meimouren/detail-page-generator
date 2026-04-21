"""
XHS (小红书) carousel renderer.
从 config/{sku}.yaml 生成 7 张 1242×1660 九宫格卡片。
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
TPL_DIR = ROOT / "templates"
CFG_DIR = ROOT / "config"
OUT_DIR = ROOT / "output"

VIEWPORT_WIDTH = 1242
CARD_HEIGHT = 1660
SCALE = 1  # 1242px 已足够高清,不加倍以控制文件大小


def load_sku(sku_name: str) -> dict:
    for candidate in (CFG_DIR / f"{sku_name}.yaml", CFG_DIR / "generated" / f"{sku_name}.yaml"):
        if candidate.exists():
            with candidate.open(encoding="utf-8") as f:
                return yaml.safe_load(f)
    raise FileNotFoundError(f"SKU yaml not found: {sku_name}")


def render_html(sku: dict) -> str:
    env = Environment(
        loader=FileSystemLoader(TPL_DIR),
        autoescape=select_autoescape(["html"]),
    )
    tpl = env.get_template("detail_xhs.html")
    css = (TPL_DIR / "design_system.css").read_text(encoding="utf-8")
    return tpl.render(sku=sku, design_system_css=css)


def render_xhs(sku_name: str) -> None:
    sku = load_sku(sku_name)
    html = render_html(sku)

    out_dir = OUT_DIR / sku_name / "xhs"
    out_dir.mkdir(parents=True, exist_ok=True)

    (out_dir / "preview.html").write_text(html, encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(
            viewport={"width": VIEWPORT_WIDTH + 80, "height": CARD_HEIGHT},
            device_scale_factor=SCALE,
        )
        page = context.new_page()
        page.set_content(html, wait_until="networkidle")

        cards = page.locator(".xhs-card")
        count = cards.count()
        for i in range(count):
            card = cards.nth(i)
            data_id = card.get_attribute("data-id") or f"c{i+1:02d}"
            fname = f"X-{i+1:02d}-{data_id}.png"
            card.screenshot(path=str(out_dir / fname))
            print(f"  [xhs]   {fname}")

        browser.close()

    print(f"\n[OK] {count} xhs cards -> {out_dir}")


if __name__ == "__main__":
    sku = sys.argv[1] if len(sys.argv) > 1 else "amc10_textbook"
    render_xhs(sku)
