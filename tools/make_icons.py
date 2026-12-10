# -*- coding: utf-8 -*-
"""Ve icon cho ban web tu bieu tuong trong logo SUN MOVEMENT (lay tu docs/index.html):
bieu tuong trang tren nen do cam cua thuong hieu.

Tao trong docs/: icon.svg (tab trinh duyet), icon-192.png, icon-512.png (Android), apple-touch-icon.png (iPhone),
manifest.webmanifest (ten va icon khi "Them vao man hinh chinh").

Chay:  python -X utf8 tools\\make_icons.py <thu muc sunmovement>
"""
import sys, os, io, re, json
from playwright.sync_api import sync_playwright

root = sys.argv[1]
docs = os.path.join(root, "docs")
with io.open(os.path.join(docs, "index.html"), encoding="utf-8") as f:
    html = f.read()
logo = re.search(r'<svg class="logo".*?</svg>', html, flags=re.S).group(0)
mark = re.search(r'<path d="([^"]+)"', logo).group(1)  # path dau tien la bieu tuong, path thu hai la chu

BRAND = "#EA4F39"
# khung bao cua bieu tuong trong he toa do cua logo: x 500..4415, y 500..5000
CX, CY, H = (500 + 4415) / 2, (500 + 5000) / 2, 4500


def svg(size_ratio, radius_ratio):
    """size_ratio: chieu cao bieu tuong so voi canh icon; radius_ratio: bo goc so voi canh icon (0 = vuong, de he dieu hanh tu bo)."""
    s = H / size_ratio
    x0, y0 = CX - s / 2, CY - s / 2
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%.1f %.1f %.1f %.1f">'
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>'
            '<path d="%s" fill="#fff"/></svg>') % (x0, y0, s, s, x0, y0, s, s, s * radius_ratio, BRAND, mark)


def write(name, text):
    with io.open(os.path.join(docs, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


write("icon.svg", svg(0.62, 0.22))
write("manifest.webmanifest", json.dumps({
    "name": "SUN MOVEMENT", "short_name": "Sun Movement", "start_url": "./", "scope": "./", "display": "standalone",
    "background_color": BRAND, "theme_color": BRAND,
    "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
              {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}],
}, ensure_ascii=False, indent=2) + "\n")

# PNG: nen kin ca o vuong (he dieu hanh tu bo goc); bieu tuong nho hon mot chut de khong bi cat khi Android cat hinh tron
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for name, px, ratio in (("icon-192.png", 192, 0.54), ("icon-512.png", 512, 0.54), ("apple-touch-icon.png", 180, 0.58)):
        pg = b.new_page(viewport={"width": px, "height": px})
        pg.set_content('<body style="margin:0">' + svg(ratio, 0).replace("<svg ", '<svg width="%d" height="%d" style="display:block" ' % (px, px)) + "</body>")
        pg.screenshot(path=os.path.join(docs, name))
        pg.close()
        print(name, os.path.getsize(os.path.join(docs, name)), "bytes")
    b.close()
