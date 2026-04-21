"""
E-commerce detail page renderer.
HTML (Jinja2) -> Chromium headless (Playwright) -> PNG slices.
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

VIEWPORT_WIDTH = 750
SCALE = 2  # 2x DPI for sharper text (output PNG width = 1500)


def load_sku(sku_name: str) -> dict:
    for candidate in (CFG_DIR / f"{sku_name}.yaml", CFG_DIR / "generated" / f"{sku_name}.yaml"):
        if candidate.exists():
            with candidate.open(encoding="utf-8") as f:
                return yaml.safe_load(f)
    raise FileNotFoundError(f"SKU yaml not found: {sku_name}")


def _file_url(rel_path: str) -> str:
    return (ROOT / rel_path).resolve().as_uri()


def render_html(sku: dict) -> str:
    env = Environment(
        loader=FileSystemLoader(TPL_DIR),
        autoescape=select_autoescape(["html"]),
    )
    env.filters["file_url"] = _file_url
    tpl = env.get_template(f"detail_{sku['product_type']}.html")
    css = (TPL_DIR / "design_system.css").read_text(encoding="utf-8")
    return tpl.render(sku=sku, design_system_css=css)


def render_png(sku_name: str) -> None:
    sku = load_sku(sku_name)
    html = render_html(sku)

    out_dir = OUT_DIR / sku_name
    out_dir.mkdir(parents=True, exist_ok=True)

    preview_html = out_dir / "preview.html"
    preview_html.write_text(html, encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(
            viewport={"width": VIEWPORT_WIDTH, "height": 1000},
            device_scale_factor=SCALE,
        )
        page = context.new_page()
        page.goto(preview_html.resolve().as_uri(), wait_until="networkidle")

        full_path = out_dir / "_full.png"
        page.screenshot(path=str(full_path), full_page=True)
        print(f"  [full]  {full_path.name}")

        sections = page.locator("section")
        count = sections.count()
        for i in range(count):
            sec = sections.nth(i)
            data_id = sec.get_attribute("data-id") or f"s{i+1:02d}"
            fname = f"A-{i+1:02d}-{data_id}.png"
            sec.screenshot(path=str(out_dir / fname))
            print(f"  [slice] {fname}")

        browser.close()

    print(f"\n[OK] {count} sections + full page -> {out_dir}")


if __name__ == "__main__":
    sku = sys.argv[1] if len(sys.argv) > 1 else "amc10_textbook"
    render_png(sku)
