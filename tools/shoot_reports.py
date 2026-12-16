# -*- coding: utf-8 -*-
"""Xuat cac loai bao cao (tong quan, ngay, phieu luong, bang luong tong hop) tu mot file app va chup anh.
Chay: python -X utf8 tools/shoot_reports.py <file app .html> <thu muc ra> <tien to>
Anh co du lieu that: thu muc shots/ khong len git."""
import sys, os, pathlib, re
from playwright.sync_api import sync_playwright
src, outdir, pre = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(), sys.argv[3]
outdir.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True)
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    got = {}
    def on_dl(d):
        fn = d.suggested_filename
        if fn.endswith(".html"):
            path = outdir / (pre + "-" + re.sub(r"[^a-z0-9.-]+", "_", fn.lower()))
            d.save_as(str(path)); got[fn] = path
    pg.on("download", on_dl)
    pg.goto(src.as_uri()); pg.wait_for_timeout(800)
    # tong quan: thang 10/2026
    pg.evaluate("showTab('gv')")
    pg.evaluate("""() => { var r = document.getElementById('gvRange'); r.value = 'c'; r.dispatchEvent(new Event('change'));
      var f = document.getElementById('gvFrom'), t = document.getElementById('gvTo'); f.value = '2026-10-01'; f.dispatchEvent(new Event('change')); t.value = '2026-10-31'; t.dispatchEvent(new Event('change')); }"""); pg.wait_for_timeout(300)
    pg.evaluate("document.getElementById('gvHtml').click()"); pg.wait_for_timeout(800)
    # ngay 09/10/2026
    pg.evaluate("showTab('hd')"); pg.fill("#hdDate", "2026-10-09"); pg.dispatch_event("#hdDate", "change"); pg.wait_for_timeout(300)
    pg.evaluate("document.getElementById('bcPrint').click()"); pg.wait_for_timeout(1200)
    # luong thang 10/2026
    pg.evaluate("showTab('nv')"); pg.fill("#payM", "2026-10"); pg.dispatch_event("#payM", "change"); pg.wait_for_timeout(400)
    pg.evaluate("document.getElementById('paySum').click()"); pg.wait_for_timeout(1000)
    pg.evaluate("document.getElementById('payAll').click()"); pg.wait_for_timeout(500)
    if pg.locator("#slipGo").count(): pg.click("#slipGo"); pg.wait_for_timeout(1000)
    print("errors", errs); print("files", sorted(got))
    for fn, path in sorted(got.items()):
        for name, w in (("pc", 1000), ("dt", 390)):
            v = ctx.new_page(); v.set_viewport_size({"width": w, "height": 900}); v.goto(path.as_uri()); v.wait_for_timeout(300)
            v.screenshot(path=str(path.with_suffix("")) + "-" + name + ".png", full_page=True)
            print(path.name, name, "tran ngang" if v.evaluate("document.documentElement.scrollWidth>innerWidth") else "ok", v.evaluate("document.body.innerText.length"))
            v.close()
    b.close()
