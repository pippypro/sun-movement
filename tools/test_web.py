# -*- coding: utf-8 -*-
"""Chay thu ban web (docs/index.html) voi Firebase gia lap.
Ba module Firebase tren gstatic duoc thay bang ban gia; "kho" la mot dict trong Python, dung chung cho moi thiet bi gia lap,
co kiem tra giong Firestore that: tu choi tai khoan la, khong nhan undefined, moi document toi da 1 MiB.
Khong cham vao du an Firebase that, khong dung du lieu that.

Chay:  python -X utf8 tools\\test_web.py <thu muc sunmovement> <thu muc anh chup>
"""
import sys, os, io, json
from playwright.sync_api import sync_playwright

root, shots = sys.argv[1], sys.argv[2]
os.makedirs(shots, exist_ok=True)
TEST = len(sys.argv) > 3 and sys.argv[3] == "--test"   # thu ban docs/test/ (giao dien moi, khu du lieu "test")
with io.open(os.path.join(root, "docs", "test", "index.html") if TEST else os.path.join(root, "docs", "index.html"), encoding="utf-8") as f:
    page_html = f.read()

URL = "https://pippypro.github.io/sun-movement/"
if TEST:
    URL += "test/"
OK_MAIL, BAD_MAIL = "duoc-phep@example.com", "nguoi-la@example.com"

# ---------------- kho gia lap (phia Python) ----------------
cloud, oplog, clock = {}, [], [1_800_000_000_000]


def stamp(v, ts):
    if isinstance(v, dict):
        if v == {"__st": 1}:
            return ts
        return {k: stamp(x, ts) for k, x in v.items()}
    if isinstance(v, list):
        return [stamp(x, ts) for x in v]
    return v


def cloud_call(op, email, a=None, b=None):
    if email != OK_MAIL:
        return {"err": "permission-denied"}
    if op == "get":
        d = cloud.get(a)
        oplog.append(("get", a))
        return {"exists": d is not None, "data": d}
    if op == "set":
        clock[0] += 60_000  # moi lan ghi cach nhau 1 phut de thay ro viec chi doc phan moi
        new = {}
        for path, data in a:
            if len(path.split("/")) != 4:
                return {"err": "invalid-argument"}
            d = stamp(data, clock[0])
            if len(json.dumps(d, ensure_ascii=False).encode("utf-8")) > 1048576:
                return {"err": "invalid-argument"}
            new[path] = d
        cloud.update(new)
        oplog.append(("set", [p for p, _ in a]))
        return {"ok": 1}
    if op == "query":
        rows = []
        for path, d in cloud.items():
            if path.rsplit("/", 1)[0] != a:
                continue
            if b is not None and not (isinstance(d.get("_t"), int) and d["_t"] > b):
                continue
            rows.append([path.rsplit("/", 1)[1], d])
        oplog.append(("query", a, b is not None, len(rows)))
        return {"rows": rows}
    return {"err": "unimplemented"}


INIT = """
window.__fs = { user: null, next: null, authCbs: [] };
try { var u = sessionStorage.getItem('fakeUser'); if (u) window.__fs.user = { email: u }; } catch (e) {}
"""
APP_JS = "export function initializeApp(c){ return { options: c }; }"
AUTH_JS = """
const F = window.__fs; const auth = { get currentUser(){ return F.user; } };
function fire(){ F.authCbs.forEach(cb => cb(F.user)); }
export function getAuth(){ return auth; }
export class GoogleAuthProvider { setCustomParameters(){} }
export function onAuthStateChanged(a, cb){ F.authCbs.push(cb); setTimeout(() => cb(F.user), 5); return () => {}; }
export function signInWithPopup(){ if (!F.next) return Promise.reject({ code: 'auth/popup-blocked' }); F.user = { email: F.next }; try { sessionStorage.setItem('fakeUser', F.next); } catch (e) {} setTimeout(fire, 5); return Promise.resolve({ user: F.user }); }
export function signOut(){ F.user = null; try { sessionStorage.removeItem('fakeUser'); } catch (e) {} setTimeout(fire, 5); return Promise.resolve(); }
"""
FS_JS = """
const F = window.__fs;
const call = (op, a, b) => window.__cloud(op, F.user ? F.user.email : '', a === undefined ? null : a, b === undefined ? null : b).then(r => { if (r && r.err) throw { code: r.err, message: r.err }; return r; });
export class Timestamp { constructor(ms){ this.ms = ms; } toMillis(){ return this.ms; } static fromMillis(ms){ return new Timestamp(ms); } }
const ST = { __st: 1 };
export function serverTimestamp(){ return ST; }
function chk(v, p){ if (v === undefined) throw new Error('undefined at ' + p); if (v && typeof v === 'object' && v !== ST) for (const k in v) chk(v[k], p + '.' + k); return v; }
function dec(d){ d = JSON.parse(JSON.stringify(d)); if (typeof d._t === 'number') d._t = new Timestamp(d._t); return d; }
export function getFirestore(){ return {}; }
export function doc(fs, path){ if (path.split('/').length % 2) throw new Error('bad doc path ' + path); return { path }; }
export function collection(fs, path){ if (path.split('/').length % 2 === 0) throw new Error('bad collection path ' + path); return { col: path }; }
export function where(f, op, v){ if (f !== '_t' || op !== '>' || !(v instanceof Timestamp)) throw new Error('unsupported where'); return { tmin: v.toMillis() }; }
export function query(c, w){ return { col: c.col, tmin: w.tmin }; }
export function getDocFromServer(r){ return call('get', r.path).then(x => ({ id: r.path.split('/').pop(), exists: () => x.exists, data: () => x.exists ? dec(x.data) : undefined })); }
export function getDocsFromServer(q){ return call('query', q.col, q.tmin).then(x => { const docs = x.rows.map(([id, d]) => ({ id, data: () => dec(d) })); return { size: docs.length, docs, forEach: f => docs.forEach(f) }; }); }
export function setDoc(r, data){ return call('set', [[r.path, chk(data, r.path)]]).then(() => {}); }
export function writeBatch(){ const ops = []; return { set(r, d){ ops.push([r.path, chk(d, r.path)]); }, commit(){ return call('set', ops).then(() => {}); } }; }
"""
STUBS = {"firebase-app.js": APP_JS, "firebase-auth.js": AUTH_JS, "firebase-firestore.js": FS_JS}
out = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
errors, fails, missing = [], [], []


def check(label, cond, detail=""):
    if not cond:
        fails.append(label)
    out.write(("OK   " if cond else "FAIL ") + label + (" :: " + str(detail) if detail != "" and not cond else "") + "\n")
    out.flush()


def new_device(b, vp, scheme, ua=None):
    ctx = b.new_context(viewport=vp, color_scheme=scheme, device_scale_factor=2, user_agent=ua)
    ctx.add_init_script(INIT)
    ctx.expose_function("__cloud", cloud_call)

    def handle(route):
        u = route.request.url
        if u.split("?")[0] == URL:
            route.fulfill(status=200, content_type="text/html; charset=utf-8", body=page_html)
        elif u.startswith(URL):
            # icon, manifest: lay tu thu muc docs
            p = os.path.join(root, "docs", os.path.basename(u.split("?")[0]))
            if os.path.isfile(p):
                route.fulfill(status=200, path=p)
            else:
                missing.append(u)
                route.fulfill(status=404, body="")
        elif "gstatic.com/firebasejs/" in u:
            route.fulfill(status=200, content_type="application/javascript", headers={"Access-Control-Allow-Origin": "*"}, body=STUBS[u.rsplit("/", 1)[1]])
        else:
            route.continue_()
    ctx.route("**/*", handle)
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    pg.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
    pg.on("dialog", lambda d: d.accept())
    return pg


def sign_in(pg, mail=OK_MAIL):
    pg.wait_for_selector("#gateIn:visible")
    pg.evaluate("window.__fs.next = '%s'" % mail)
    pg.click("#gateIn")


def wait_open(pg):
    pg.wait_for_function("document.getElementById('gate').hidden")


def stat_done(pg):
    pg.wait_for_function("/^(Đã|Có thay đổi)/.test(document.getElementById('svStat').textContent)", timeout=20000)


def ls(pg, key, prefix=""):
    return pg.evaluate("localStorage.getItem(%s)" % json.dumps(prefix + key))


def members(n, tag="thử"):
    return [{"id": "tm%d" % i, "stt": i, "name": "Hội viên %s %d" % (tag, i), "gender": "Nữ", "phone": "", "email": "", "joined": "01/11/2026",
             "pack": "15", "expiry": "01/02/2027", "total": 15, "contact": "", "left": 15 - i, "notes": "", "used": i} for i in range(1, n + 1)]


LOG = [{"id": "tl1", "date": "02/12/2026", "time": "18:00", "name": "Hội viên thử 1", "left": 14, "src": "", "mid": "tm1"}]
THU = [{"id": "tt1", "date": "02/12/2026", "cat": "Gói tập", "name": "Gói thử", "ses": "15 buổi", "unit": "Gói", "price": 1000000, "qty": 1, "ck": 0,
        "amount": 1000000, "paid": 1000000, "buyer": "Hội viên thử 1", "phone": "", "method": "Tiền mặt", "sale": "", "src": "", "note": ""}]


def seed_local(pg, mem):
    pg.evaluate("""([m, l, t]) => { localStorage.setItem('pt_members_v1', JSON.stringify(m)); localStorage.setItem('pt_log_v1', JSON.stringify(l));
      localStorage.setItem('pt_thu_v1', JSON.stringify(t)); localStorage.setItem('pt_seeded_v1', '1'); localStorage.setItem('pt_seeded_tc_v1', '1');
      localStorage.setItem('pt_dirty_tags', JSON.stringify({ ALL: 1 })); }""", [mem, LOG, THU])


def recs(col):
    o = {}
    for p, d in cloud.items():
        if p.startswith("spaces/main/%s/" % col) and d.get("json"):
            o[p.rsplit("/", 1)[1]] = json.loads(d["json"])
    return o


with sync_playwright() as pw:
    b = pw.chromium.launch()

    # ---- thiet bi A (dien thoai): man hinh dang nhap, bi chan, bi tu choi, vao app ----
    A = new_device(b, {"width": 390, "height": 844}, "light")
    A.goto(URL); A.wait_for_selector("#gateIn:visible")
    check("chưa đăng nhập: chỉ thấy màn hình đăng nhập", A.locator("#gate").is_visible() and A.inner_text("#gateText") == "Quản lý phòng tập.", A.inner_text("#gateText"))
    check("chưa đăng nhập: chưa đọc gì từ kho", not oplog, oplog)
    A.screenshot(path=os.path.join(shots, "web-dang-nhap.png"))
    A.click("#gateIn"); A.wait_for_selector("#gateMsg:visible")
    check("cửa sổ đăng nhập bị chặn: có báo lỗi", "chặn" in A.inner_text("#gateMsg"), A.inner_text("#gateMsg"))
    sign_in(A, BAD_MAIL); A.wait_for_selector("#gateOut:visible")
    check("tài khoản lạ: bị từ chối", BAD_MAIL in A.inner_text("#gateText") and A.locator("#gate").is_visible(), A.inner_text("#gateText"))
    A.screenshot(path=os.path.join(shots, "web-tu-choi.png"))
    A.click("#gateOut")
    sign_in(A); wait_open(A)
    check("tài khoản được phép: vào app", not A.locator("#gate").is_visible())
    A.wait_for_timeout(500)
    A.screenshot(path=os.path.join(shots, "web-app-dien-thoai.png"))
    w = A.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("điện thoại: không cuộn ngang", w <= 0, w)

    # ---- A day du lieu len kho trong ----
    seed_local(A, members(3)); A.reload(); wait_open(A)
    check("tải lại trang vẫn giữ đăng nhập", not A.locator("#gate").is_visible())
    A.wait_for_function("document.getElementById('svStat').textContent.indexOf('Đã') === 0 || !!document.getElementById('svStat').textContent", timeout=20000)
    A.evaluate("document.getElementById('btnSave').click()")
    A.wait_for_function("document.getElementById('svStat').textContent.indexOf('Đã lưu') === 0", timeout=30000)
    hv = recs("hv")
    check("lưu lên kho: đủ 3 hội viên, từng bản ghi một", sorted(hv) == ["tm1", "tm2", "tm3"] and hv["tm1"]["name"] == "Hội viên thử 1", sorted(hv))
    check("lưu lên kho: có lịch sử buổi tập và khoản thu", "tl1" in recs("lg") and "tt1" in recs("thu"), [list(recs("lg")), list(recs("thu"))])
    check("mọi document nằm trong khu main", all(p.startswith("spaces/main/") for p in cloud) and "spaces/main/app/meta" in cloud, [p for p in cloud if not p.startswith("spaces/main/")][:5])
    check("mọi bản ghi đều có dấu thời gian máy chủ", all(isinstance(d.get("_t"), int) for d in cloud.values()))

    # ---- thiet bi B (may tinh, may moi): tu tai du lieu ve ----
    B = new_device(b, {"width": 1280, "height": 900}, "dark")
    B.goto(URL); sign_in(B); wait_open(B)
    B.wait_for_function("(localStorage.getItem('pt_synced_at') || '') !== ''", timeout=30000)
    got = json.loads(ls(B, "pt_members_v1") or "[]")
    check("máy mới: tự tải đủ hội viên từ kho", [m["id"] for m in got] == ["tm1", "tm2", "tm3"], got)
    B.click("button.tab[data-tab='kh']"); B.wait_for_timeout(400)
    check("máy mới: hội viên hiện trên màn hình", "Hội viên thử 2" in B.inner_text("#tab-kh"))
    B.screenshot(path=os.path.join(shots, "web-app-may-tinh.png"))
    check("máy tính: có nút Đăng xuất ở thanh bên", B.locator("#acctBtn").is_visible() and OK_MAIL in (B.get_attribute("#acctBtn", "title") or ""), B.get_attribute("#acctBtn", "title"))

    # ---- gia day rieng: dat trong ho so hoi vien, ap dung khi tap mot minh, dong bo len kho ----
    pay = "SHARED.classPay([{ mid: '%s', n: 'x' }], '02/12/2026').pay"
    check("giá riêng: chưa đặt thì theo thang chung", B.evaluate(pay % "tm2") == 70000, B.evaluate(pay % "tm2"))
    B.evaluate("SHARED.closeMemberDetail()"); B.click("tr[data-id='tm2'] td.who"); B.click("#mdEdit"); B.wait_for_selector("#f_soloPay")
    B.screenshot(path=os.path.join(shots, "web-gia-rieng.png"))
    B.fill("#f_soloPay", "50000"); B.click("#fYes"); B.wait_for_timeout(300)
    check("giá riêng: đặt 50.000 thì lớp một mình tính 50.000", B.evaluate(pay % "tm2") == 50000, B.evaluate(pay % "tm2"))
    check("giá riêng: hội viên khác không đổi", B.evaluate(pay % "tm3") == 70000)
    check("giá riêng: lớp từ 2 người trở lên theo thang chung", B.evaluate("SHARED.classPay([{ mid: 'tm2' }, { mid: 'tm3' }, { mid: 'tm1' }], '02/12/2026').pay") == 100000)
    check("giá riêng: học viên nhập tay trùng tên cũng được nhận", B.evaluate("SHARED.classPay([{ n: 'hội viên thử 2' }], '02/12/2026').pay") == 50000)
    B.evaluate("document.getElementById('btnSave').click()")
    B.wait_for_function("document.getElementById('svStat').textContent.indexOf('Đã lưu') === 0", timeout=30000)
    check("giá riêng: lưu lên kho cùng hồ sơ", recs("hv")["tm2"].get("soloPay") == 50000, recs("hv")["tm2"])
    B.evaluate("SHARED.closeMemberDetail()"); B.click("tr[data-id='tm2'] td.who"); B.click("#mdEdit"); B.wait_for_selector("#f_soloPay")
    B.fill("#f_soloPay", ""); B.click("#fYes"); B.wait_for_timeout(300)
    check("giá riêng: xoá ô thì về thang chung", B.evaluate(pay % "tm2") == 70000)
    B.evaluate("SHARED.closeMemberDetail()"); B.click("tr[data-id='tm2'] td.who"); B.click("#mdEdit"); B.wait_for_selector("#f_soloPay")
    B.fill("#f_soloPay", "50000"); B.click("#fYes"); B.wait_for_timeout(300)

    # ---- B sua mot hoi vien: chi ghi phan thay doi, chi doc phan moi ----
    B.evaluate("""() => { const m = JSON.parse(localStorage.getItem('pt_members_v1')); m[0].name = 'Hội viên đã sửa'; localStorage.setItem('pt_members_v1', JSON.stringify(m));
      localStorage.setItem('pt_dirty_tags', JSON.stringify({ kh: 1 })); }""")
    B.reload(); wait_open(B); B.wait_for_timeout(600)
    mark = len(oplog)
    B.evaluate("document.getElementById('btnSave').click()")
    B.wait_for_function("document.getElementById('svStat').textContent.indexOf('Đã lưu') === 0", timeout=30000)
    after = oplog[mark:]
    check("sửa trên máy B: kho nhận tên mới", recs("hv")["tm1"]["name"] == "Hội viên đã sửa", recs("hv")["tm1"]["name"])
    sets = [p for o in after if o[0] == "set" for p in o[1]]
    check("sửa một hội viên: không ghi lại các hội viên khác", "spaces/main/hv/tm1" in sets and not any(p.endswith(("hv/tm2", "hv/tm3")) for p in sets), sets)
    qs = [o for o in after if o[0] == "query"]
    # nhom con trong thi chua co moc thoi gian nen hoi ca nhom (0 ban ghi); nhom da co du lieu thi phai loc theo thoi gian
    check("sau khi tải lại trang: chỉ hỏi kho phần mới (có lọc theo thời gian)", qs and all(o[2] or o[3] == 0 for o in qs), qs)
    check("sau khi tải lại trang: số bản ghi phải đọc lại ít hơn tổng số", sum(o[3] for o in qs if o[1].endswith("/hv")) < 3 * max(1, len([o for o in qs if o[1].endswith("/hv")])), qs)

    # ---- A mo lai: thay thay doi cua B ----
    A.reload(); wait_open(A)
    A.wait_for_function("(JSON.parse(localStorage.getItem('pt_members_v1') || '[]')[0] || {}).name === 'Hội viên đã sửa'", timeout=30000)
    check("máy A mở lại: thấy thay đổi của máy B", True)
    check("máy A: các hội viên khác còn nguyên", [m["id"] for m in json.loads(ls(A, "pt_members_v1"))] == ["tm1", "tm2", "tm3"])

    # ---- document lon hon 1 MiB: cat thanh nhieu phan, doc lai dung ----
    big = B.evaluate("""async () => { const s = 'ă€'.repeat(350000) + '😀'.repeat(1000); await window.__sm.db.doc('app/lon-thu').set({ k: 'x', json: s });
      const g = await window.__sm.db.doc('app/lon-thu').get(); const d = g.data(); return [g.exists, d.json === s, d.k, Object.keys(d).sort().join(',')]; }""")
    parts = sorted(p for p in cloud if p.startswith("spaces/main/app/lon-thu"))
    check("document lớn: cắt thành nhiều phần, mỗi phần dưới 1 MiB", len(parts) >= 3, parts)
    check("document lớn: đọc lại đúng từng ký tự, không lộ trường nội bộ", big == [True, True, "x", "json,k"], big)
    big2 = B.evaluate("""async () => { const s = 'abcdefghij'.repeat(230000); await window.__sm.db.doc('app/lon-thu-2').set({ json: s });
      const g = await window.__sm.db.doc('app/lon-thu-2').get(); return g.data().json === s; }""")
    check("document rất lớn (2,3 triệu ký tự): ghi tuần tự, đọc lại đúng", big2 is True, big2)
    miss = B.evaluate("window.__sm.db.doc('app/khong-co').get().then(g => [g.exists, g.data()])")
    check("document không tồn tại: exists = false", miss == [False, None], miss)

    # ---- khu thu: du lieu va bo nho tren may tach rieng ----
    before_main = {p: json.dumps(d, sort_keys=True) for p, d in cloud.items()}
    main_local = ls(B, "pt_members_v1")
    B.goto(URL + "?space=test"); wait_open(B)
    check("khu thử: có nhãn Khu thử", B.locator("#spaceBadge").is_visible())
    B.evaluate("""() => { localStorage.setItem('test:pt_members_v1', JSON.stringify([{ id: 'kt1', stt: 1, name: 'Khu thử 1', gender: '', phone: '', email: '', joined: '', pack: '', expiry: '', total: 1, contact: '', left: 1, notes: '', used: 0 }]));
      localStorage.setItem('test:pt_seeded_v1', '1'); localStorage.setItem('test:pt_dirty_tags', JSON.stringify({ ALL: 1 })); }""")
    B.reload(); wait_open(B); B.wait_for_timeout(600)
    B.evaluate("document.getElementById('btnSave').click()")
    B.wait_for_function("document.getElementById('svStat').textContent.indexOf('Đã lưu') === 0", timeout=30000)
    check("khu thử: ghi vào spaces/test", "spaces/test/hv/kt1" in cloud and "spaces/test/app/meta" in cloud, [p for p in cloud if p.startswith("spaces/test/")][:5])
    check("khu thử: không đổi gì ở khu main", all(json.dumps(cloud[p], sort_keys=True) == v for p, v in before_main.items()) and not any(p.startswith("spaces/main/hv/kt") for p in cloud))
    check("khu thử: dữ liệu thật trên máy còn nguyên", ls(B, "pt_members_v1") == main_local)

    # ---- bao cao ngay: PC tai ca hai file, dien thoai tai bao cao roi hien nut tai sao luu ----
    B.goto(URL); wait_open(B); B.wait_for_timeout(600)
    dlB = []
    B.on("download", lambda d: dlB.append(d.suggested_filename))
    B.evaluate("document.getElementById('bcPrint').click()")
    B.wait_for_timeout(2500)
    check("báo cáo ngày (PC): tải cả báo cáo và file sao lưu", len(dlB) == 2 and dlB[0].startswith("bao-cao-hoat-dong-") and dlB[1].endswith(".xlsx"), dlB)
    P = new_device(b, {"width": 390, "height": 844}, "light",
                   ua="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1")
    P.goto(URL); sign_in(P); wait_open(P); P.wait_for_timeout(1500)
    dlP = []
    P.on("download", lambda d: dlP.append(d.suggested_filename))
    P.evaluate("document.getElementById('bcPrint').click()")
    P.wait_for_timeout(2500)
    check("báo cáo ngày (điện thoại): lần chạm đầu chỉ tải báo cáo", len(dlP) == 1 and dlP[0].startswith("bao-cao-hoat-dong-"), dlP)
    check("báo cáo ngày (điện thoại): hiện nút tải file sao lưu", P.locator("#bcBak").count() == 1)
    if P.locator("#bcBak").count():
        P.evaluate("document.getElementById('bcBak').click()")
        P.wait_for_timeout(2500)
    check("báo cáo ngày (điện thoại): chạm nút thì tải file sao lưu", len(dlP) == 2 and dlP[1].endswith(".xlsx"), dlP)
    P.context.close()

    # ---- dang xuat ----
    B.goto(URL); wait_open(B)
    B.evaluate("document.getElementById('acctBtn').click()")
    B.wait_for_selector("#gateIn:visible")
    check("đăng xuất: quay về màn hình đăng nhập", B.locator("#gate").is_visible())
    B.screenshot(path=os.path.join(shots, "web-dang-nhap-pc.png"))
    links = B.evaluate("Array.from(document.querySelectorAll('link[rel~=icon], link[rel=apple-touch-icon], link[rel=manifest]')).map(l => l.getAttribute('href'))")
    check("icon: trang khai báo đủ icon và manifest, file đều có trong docs", len(links) == 4 and all(os.path.isfile(os.path.join(root, "docs", h)) for h in links) and not missing, [links, missing])
    b.close()

out.write("\n%d lỗi trong trang:\n" % len(errors))
for e in errors[:20]:
    out.write("  " + e[:300] + "\n")
out.write("\n%s\n" % ("TẤT CẢ ĐỀU ĐẠT" if not fails and not errors else "CÓ %d MỤC KHÔNG ĐẠT" % len(fails)))
out.flush()
sys.exit(1 if fails or errors else 0)
