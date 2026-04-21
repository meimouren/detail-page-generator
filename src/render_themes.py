"""一次性 · 用 amc10_textbook 数据跑 azure / crimson / indigo 三主题对比图"""
from __future__ import annotations

from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
TPL_DIR = ROOT / "templates"
OUT_DIR = ROOT / "output" / "theme_demo"

THEMES = ["azure", "crimson", "indigo"]


def main() -> None:
    sku = yaml.safe_load((ROOT / "config" / "amc10_textbook.yaml").read_text(encoding="utf-8"))
    env = Environment(loader=FileSystemLoader(TPL_DIR), autoescape=select_autoescape(["html"]))
    css = (TPL_DIR / "design_system.css").read_text(encoding="utf-8")
    tpl = env.get_template(f"detail_{sku['product_type']}.html")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 750, "height": 1000}, device_scale_factor=2)
        page = ctx.new_page()
        for theme in THEMES:
            sku["theme"] = theme
            html = tpl.render(sku=sku, design_system_css=css)
            (OUT_DIR / f"{theme}.html").write_text(html, encoding="utf-8")
            page.set_content(html, wait_until="networkidle")
            page.screenshot(path=str(OUT_DIR / f"{theme}.png"), full_page=True)
            print(f"[OK] {theme} -> output/theme_demo/{theme}.png")
        browser.close()


if __name__ == "__main__":
    main()
