# -*- coding: utf-8 -*-
"""Chup them: Tong quan co du lieu (thang 9/2026), ho so hoi vien, tab Thu-Chi thang 9. Chi de xem tren may."""
import os, sys
from playwright.sync_api import sync_playwright

src, outdir = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
pre = sys.argv[3] if len(sys.argv) > 3 else "cur"
url = "file:///" + src.replace("\\", "/").replace(" ", "%20")
SET = """() => { var r = document.getElementById('gvRange'); r.value = 'c'; r.dispatchEvent(new Event('change', {bubbles: true}));
  var a = document.getElementById('gvFrom'), b = document.getElementById('gvTo');
  a.value = '2026-09-01'; a.dispatchEvent(new Event('change', {bubbles: true})); a.dispatchEvent(new Event('input', {bubbles: true}));
  b.value = '2026-09-30'; b.dispatchEvent(new Event('change', {bubbles: true})); b.dispatchEvent(new Event('input', {bubbles: true})); }"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for dev, vp, dsf in (("pc", {"width": 1440, "height": 900}, 1), ("dt", {"width": 390, "height": 844}, 2)):
        for scheme in ("light", "dark"):
            ctx = b.new_context(viewport=vp, color_scheme=scheme, device_scale_factor=dsf)
            pg = ctx.new_page()
            pg.goto(url); pg.wait_for_timeout(2500)
            pg.evaluate(SET); pg.wait_for_timeout(800)
            pg.screenshot(path=os.path.join(outdir, "%s-%s-%s-gv-data-full.png" % (pre, dev, scheme)), full_page=True)
            if scheme == "light":
                pg.evaluate("document.querySelector('nav.tabs .tab[data-tab=kh]').click()"); pg.wait_for_timeout(600)
                pg.evaluate("document.querySelector('#tab-kh tbody tr[data-id]').click()"); pg.wait_for_timeout(700)
                pg.screenshot(path=os.path.join(outdir, "%s-%s-%s-kh-hoso.png" % (pre, dev, scheme)))
            ctx.close()
    b.close()
print("xong")
