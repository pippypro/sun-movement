# -*- coding: utf-8 -*-
"""Chay bo test cua ban web tren BAN THU (docs/test/index.html: giao dien moi, luon dung khu du lieu "test").
Dung lai nguyen tools/test_web.py, chi doi: khoa localStorage co tien to "test:", duong dan kho la spaces/test/,
va thay doan thu "?space=test" bang kiem tra ban thu khong ghi gi vao spaces/main.

Chay:  python -X utf8 tools\\test_web_thu.py <thu muc sunmovement> <thu muc anh chup>
"""
import sys, os, io, re

here = os.path.dirname(os.path.abspath(__file__))
src = io.open(os.path.join(here, "test_web.py"), encoding="utf-8-sig").read()
n0 = src.count('"spaces/main/')
assert n0 >= 4, n0
src = src.replace('"spaces/main/', '"spaces/test/')
src, n1 = re.subn(r"localStorage\.(getItem|setItem)\('pt_", r"localStorage.\1('test:pt_", src)
assert n1 >= 8, n1
a = 'def ls(pg, key, prefix=""):'
assert src.count(a) == 1
src = src.replace(a, 'def ls(pg, key, prefix="test:"):')
i = src.index("    # ---- khu thu: du lieu va bo nho tren may tach rieng ----")
j = src.index("    # ---- bao cao ngay:")
src = src[:i] + ('    check("bản thử: có nhãn Khu thử", B.locator("#spaceBadge").is_visible())\n'
                 '    check("bản thử: không document nào nằm ngoài spaces/test", bool(cloud) and all(p.startswith("spaces/test/") for p in cloud), [p for p in cloud if not p.startswith("spaces/test/")][:5])\n'
                 '    check("bản thử: không đụng khoá localStorage của bản chính", B.evaluate("Object.keys(localStorage).filter(k => k.indexOf(\'pt_\') === 0).length") == 0)\n'
                 '    B.goto(URL + "?space=main"); wait_open(B)\n'
                 '    check("bản thử: thêm ?space=main vẫn là khu thử", B.evaluate("window.__sm.space") == "test")\n\n') + src[j:]
# giao dien moi: khong con nut but chi tren dong hoi vien, sua ho so qua man ho so
old_ = """B.click("tr[data-id='tm2'] button[data-act]")"""
assert src.count(old_) == 3, src.count(old_)
src = src.replace(old_, """B.evaluate("SHARED.closeMemberDetail()"); B.click("tr[data-id='tm2'] td.who"); B.click("#mdEdit")""")
# ban thu: 3 icon lay tu thu muc cha, co y khong khai manifest
old_ = 'len(links) == 4 and all(os.path.isfile(os.path.join(root, "docs", h)) for h in links)'
assert src.count(old_) == 1
src = src.replace(old_, 'len(links) == 3 and all(os.path.isfile(os.path.normpath(os.path.join(root, "docs", "test", h))) for h in links)')
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], "--test"]
assert src.count('"bao-cao-ngay-"') == 2
src = src.replace('"bao-cao-ngay-"', '"bao-cao-hoat-dong-"')  # bản thử: báo cáo ngày đổi tên thành báo cáo hoạt động
exec(compile(src, "test_web.py(ban thu)", "exec"))
