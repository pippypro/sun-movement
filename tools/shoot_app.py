# -*- coding: utf-8 -*-
"""Chup moi tab cua mot file HTML app (ban artifact goc hoac ban mau) o may tinh va dien thoai.
Dung: python -X utf8 tools/shoot_app.py <file.html> <thu muc anh> [tien to]
Anh chi de xem tren may nay (co du lieu that) - thu muc shots/ khong len git."""
import os, sys, json
from playwright.sync_api import sync_playwright

src, outdir = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
pre = sys.argv[3] if len(sys.argv) > 3 else "cur"
os.makedirs(outdir, exist_ok=True)
url = "file:///" + src.replace("\\", "/").replace(" ", "%20")
info = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp in (("pc", {"width": 1440, "height": 900}), ("dt", {"width": 390, "height": 844})):
        for scheme in ("light", "dark"):
            ctx = b.new_context(viewport=vp, color_scheme=scheme, device_scale_factor=1 if dev == "pc" else 2)
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(url); pg.wait_for_timeout(2500)
            tabs = pg.evaluate("Array.from(document.querySelectorAll('nav.tabs .tab')).map(t => [t.dataset.tab, t.textContent.trim(), getComputedStyle(t).display])")
            info["tabs"] = tabs
            for tid, label, disp in tabs:
                if scheme == "dark" and tid not in (tabs[0][0], "tq", "bc"):
                    continue
                pg.evaluate("t => document.querySelector('nav.tabs .tab[data-tab=\"' + t + '\"]').click()", tid)
                pg.wait_for_timeout(700)
                h = pg.evaluate("document.documentElement.scrollHeight")
                sw = pg.evaluate("document.documentElement.scrollWidth")
                info["%s-%s-%s" % (dev, scheme, tid)] = {"h": h, "scrollW": sw, "label": label, "display": disp}
                pg.screenshot(path=os.path.join(outdir, "%s-%s-%s-%s.png" % (pre, dev, scheme, tid)))
                if scheme == "light":
                    pg.screenshot(path=os.path.join(outdir, "%s-%s-%s-%s-full.png" % (pre, dev, scheme, tid)), full_page=True)
            info["errors-%s-%s" % (dev, scheme)] = errs
            ctx.close()
    b.close()
print(json.dumps(info, ensure_ascii=False, indent=1))
