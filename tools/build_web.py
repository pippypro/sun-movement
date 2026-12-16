# -*- coding: utf-8 -*-
"""Dung ban chay tren GitHub Pages: docs/index.html.

Nguon la artifact/index.html (ban tai tu artifact claude.ai, giu nguyen, KHONG dua len git vi co nhung du lieu that).
Script nay:
  1. bo toan bo du lieu nhung san (hoi vien, kho, thu chi, nhan vien) va doan sua ten mot lan co ten nguoi that;
  2. noi app voi Firestore (web/adapter.js) thay cho kho cua claude.ai, them man hinh dang nhap (web/gate.html, web/prelude.js);
  3. kiem tra lai: khong con ten hoi vien, so dien thoai hay email nao trong file dua len mang.

Chay:  python -I tools\\build_web.py <thu muc sunmovement>
"""
import sys, os, io, json, re

root = sys.argv[1]
# --test: dung ban thu giao dien moi vao docs/test/ (nguon artifact/index.v2.html), LUON dung khu du lieu "test",
# khong dung toi docs/index.html (ban chinh dang dung).
TEST = len(sys.argv) > 2 and sys.argv[2] == "--test"
FBV = "13.4.0"


def read(*p):
    with io.open(os.path.join(root, *p), encoding="utf-8") as f:
        return f.read()


def swap(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:80])
    return s.replace(old, new)


# Tu 2026-12-16 ban chinh cung dung giao dien moi (index.v2.html, do tools/apply_ui.py dung tu artifact/index.html)
src = read("artifact", "index.v2.html").replace("\r\n", "\n")

# ---- 1. bo du lieu that ----
private = set()  # ten, so dien thoai, email lay tu du lieu nhung san: dung de kiem tra lai o cuoi


# truong nao trong tung bang la thong tin ca nhan (ten mat hang, ten goi tap thi khong)
PRIVATE_KEYS = {"SEED": ("name", "phone", "email"), "SEED_ITEMS": (), "SEED_THU": ("buyer", "phone", "sale"), "SEED_CHI": ("by",)}

html = src
for name in ("SEED", "SEED_ITEMS", "SEED_THU", "SEED_CHI"):
    m = re.findall(r"^var %s = (\[.*\]);[ \t]*$" % name, html, flags=re.M)
    assert len(m) == 1, name
    for row in json.loads(m[0]):
        for k in PRIVATE_KEYS[name]:
            x = row.get(k)
            if isinstance(x, str) and len(x.strip()) >= 6:
                private.add(x.strip())
    html = re.sub(r"^var %s = \[.*\];[ \t]*$" % name, lambda _: "var %s = [];" % name, html, flags=re.M)
m = re.findall(r"var SEED_STAFF = \[(.*?)\];", html, flags=re.S)
assert len(m) == 1
staff_names = re.findall(r'name: "([^"]+)"', m[0])
html = re.sub(r"var SEED_STAFF = \[.*?\];", lambda _: "var SEED_STAFF = [];", html, count=1, flags=re.S)
# danh sach HLV mac dinh (chi dung khi chua co nhan vien nao) cung la ten that
assert len(re.findall(r"var COACHES = \[[^\]]*\];", html)) == 1
html = re.sub(r"var COACHES = \[[^\]]*\];", lambda _: "var COACHES = [];", html)
# gia rieng cho hoi vien tap mot minh: quy tac gan voi SDT + ten that cua mot hoi vien.
# TAM TAT o ban web: can chuyen quy tac nay vao du lieu truoc khi dung ban web de tinh tien day.
assert len(re.findall(r"^var SOLO_EXC = \[.*\];$", html, flags=re.M)) == 1
html = re.sub(r"^var SOLO_EXC = \[.*\];$", lambda _: "var SOLO_EXC = [];", html, flags=re.M)
# Thay vao do: o "gia day rieng" (soloPay) trong ho so hoi vien, nen quy tac nam trong du lieu chu khong nam trong ma.
a = html.index('    var ph = String((m && m.phone) || "").replace(/\\D/g, "");')
b = html.index("  if (neo) {\n    if (n <= 2)")
assert 0 < b - a < 600, b - a
html = html[:a] + (
    '    var nm = fold((m && m.name) || st.n || "");\n'
    '    if (!m && nm && SHARED.members) {\n'
    '      /* học viên nhập tay, chưa gắn hồ sơ: tìm theo tên, chỉ nhận khi đúng một hồ sơ có giá riêng trùng tên */\n'
    '      var hit = SHARED.members().filter(function (x) { return x && +x.soloPay > 0 && fold(x.name) === nm; });\n'
    '      if (hit.length === 1) m = hit[0];\n'
    '    }\n'
    '    var sp = m ? +m.soloPay || 0 : 0;\n'
    '    if (sp > 0) return { pay: sp, key: "1 học viên (giá riêng)", price: sp };\n'
    '  }\n') + html[b:]
html = swap(html, 'dinp("Liên lạc cuối", "contact") +',
            'dinp("Liên lạc cuối", "contact") + inp("Giá dạy riêng khi tập 1 mình (đ)", "soloPay", "để trống = theo thang chung") +')
html = swap(html, 'o.notes = t(val("notes"));',
            'o.notes = t(val("notes"));\n      var _sp = toNum(val("soloPay")); if (_sp > 0) o.soloPay = _sp; else delete o.soloPay;')
html = swap(html, 'kv("Liên lạc cuối", m.contact) +',
            'kv("Liên lạc cuối", m.contact) + (+m.soloPay > 0 ? kv("Giá dạy riêng (tập 1 mình)", money(+m.soloPay)) : "") +')
# file sao luu Excel: them cot GIA RIENG o cuoi sheet HoiVien (file cu khong co cot nay van doc duoc)
html = swap(html, '"NOTES", "ĐÃ TẬP", "ID"]];', '"NOTES", "ĐÃ TẬP", "ID", "GIÁ RIÊNG"]];')
html = swap(html, "m.notes, m.used, m.id]);", 'm.notes, m.used, m.id, m.soloPay || ""]);')
html = swap(html, 'id: S(r[13]) || "m" + (i + 1) };', 'id: S(r[13]) || "m" + (i + 1), soloPay: N(r[14]) || undefined };')
# bao cao ngay: ma goc tai bao cao roi tai luon file sao luu trong cung mot lan cham.
# iOS chi nhan mot luot tai cho moi lan cham nen mat file bao cao -> tren dien thoai hien nut de cham lan hai.
html = swap(html, 'if (SHARED.doBackup) SHARED.doBackup(); })',
            'if (SHARED.doBackup) {\n'
            '            var _ua = navigator.userAgent || "";\n'
            '            if (/iPhone|iPad|iPod|Android/i.test(_ua) || (/Mac/.test(navigator.platform || "") && navigator.maxTouchPoints > 1)) {\n'
            '              var _o = $("okB"); _o.textContent = "Đã lưu báo cáo. Chạm để tải thêm file sao lưu: ";\n'
            '              var _b = document.createElement("button"); _b.className = "sm primary"; _b.id = "bcBak"; _b.textContent = "⬇ Tải file sao lưu";\n'
            '              _b.onclick = function () { _o.textContent = "Đã lưu báo cáo + đang tải file sao lưu"; SHARED.doBackup(); };\n'
            '              _o.appendChild(_b);\n'
            '            } else SHARED.doBackup();\n'
            '          } })')
# doan sua ten mot lan (chi can cho du lieu cu tren may da dung ban artifact) co ten that cua nhan vien
a = html.index("/* Đổi tên 1 lần:")
b = html.index("/* Chuyển sang dữ liệu thật (1 lần)")
html = html[:a] + html[b:]

# ---- 2. noi voi Firestore ----
# app goi claude.use("db"): tra ve kho Firestore sau khi dang nhap xong
html = swap(html, 'if (w !== "downloads") return Promise.resolve(null);',
            'if (w === "db") return window.__sm.dbReady;\n      if (w !== "downloads") return Promise.resolve(null);')
# khu thu dung bo khoa localStorage rieng (xem prelude.js)
n_ls = len(re.findall(r"\blocalStorage\b", html))
assert n_ls > 50, n_ls
html = re.sub(r"\blocalStorage\b", "__ls", html)
# cac cau chu chi dung tren claude.ai
html = swap(html, "/* Chạy ngoài claude.ai (bản offline): tải file bằng trình duyệt, kho đồng bộ tắt */",
            "/* Bản web: tải file bằng trình duyệt, kho đồng bộ là Firestore (web/adapter.js) */")

prelude = read("web", "prelude.js")
if TEST:
    # ban thu khong bao gio doc/ghi khu "main": ep khu du lieu la "test" bat ke dia chi
    a_ = "space: q === 'test' ? 'test' : 'main'"
    assert prelude.count(a_) == 1
    prelude = prelude.replace(a_, "space: 'test'")
adapter = read("web", "adapter.js").replace("__FBV__", FBV).replace("__FBCONFIG__", json.dumps(json.loads(read("web", "firebase-config.json"))))
assert "</script" not in prelude + adapter
logo = re.search(r'<svg class="logo".*?</svg>', html, flags=re.S).group(0).replace('class="logo"', 'class="gate-logo"')
gate = read("web", "gate.html").replace("__LOGO__", logo)

html = swap(html, '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer">\n'
            # icon tren tab trinh duyet va tren man hinh chinh dien thoai (cac file do tools/make_icons.py ve ra)
            '<link rel="icon" type="image/svg+xml" href="icon.svg"><link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">\n'
            '<link rel="apple-touch-icon" href="apple-touch-icon.png"><link rel="manifest" href="manifest.webmanifest">\n'
            '<meta name="apple-mobile-web-app-title" content="Sun Movement">')
if TEST:
    # icon nam o thu muc cha; khong khai manifest de ban thu khong bi cai thanh app tren man hinh chinh
    for f_ in ("icon.svg", "icon-192.png", "apple-touch-icon.png"):
        html = swap(html, 'href="%s"' % f_, 'href="../%s"' % f_)
    html = swap(html, '<link rel="manifest" href="manifest.webmanifest">', "")
    assert html.index("<title>") < html.index("</head>")
    html = html.replace("<title>", "<title>[BẢN THỬ] ", 1)
html = swap(html, "<body>\n", "<body>\n<script>\n" + prelude + "</script>\n" + gate)
# nut dang xuat nam cuoi cum nut o chan thanh ben
signout = ('<button id="acctBtn" type="button" title="Đăng xuất"><svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
           'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 4.5h4.5v15H14M10 8l-4 4 4 4M6 12h9"/></svg>'
           '<span class="lb">Đăng xuất</span></button>')
html = swap(html, "</div></aside>", signout + "</div></aside>")
# the </body> cuoi cung la cua trang (cac cho khac nam trong chuoi JS sinh trang bao cao de in)
i = html.rindex("</body>")
assert html[i:].strip() == "</body>\n</html>".strip() or html[i:].replace("\n", "") == "</body></html>", html[i:][:60]
html = html[:i] + '<script type="module">\n' + adapter + "</script>\n" + html[i:]

# ---- 3. kiem tra lai truoc khi ghi ----
leaks = sorted(p for p in private | set(n for n in staff_names if len(n) >= 6) if p in html)
assert not leaks, leaks[:10]
phones = re.findall(r"(?<!\d)0\d{9}(?!\d)", html)
assert not phones, phones[:10]
mails = [x for x in re.findall(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", html) if not x.endswith(("@2x.png",))]
assert not mails, mails[:10]
assert "localStorage" in prelude and html.count("localStorage") == prelude.count("localStorage")

if TEST:
    assert "'main'" not in prelude and "spaces/main" not in html
outdir = os.path.join(root, "docs", "test") if TEST else os.path.join(root, "docs")
os.makedirs(outdir, exist_ok=True)
out = os.path.join(outdir, "index.html")
with io.open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(html)
print(out, os.path.getsize(out), "bytes;", len(private), "muc du lieu rieng da kiem tra, localStorage ->", n_ls, "cho")
