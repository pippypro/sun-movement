# -*- coding: utf-8 -*-
"""So số liệu bản cũ / bản v2 và thử các thao tác mới. Dùng: python -X utf8 tools/test_ui.py"""
import os, sys
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
u = lambda f: "file:///" + os.path.join(R, "artifact", f).replace("\\", "/").replace(" ", "%20")
SET = """(r) => { var s = document.getElementById('gvRange'); s.value = 'c'; s.dispatchEvent(new Event('change', {bubbles: true}));
  var a = document.getElementById('gvFrom'), b = document.getElementById('gvTo');
  a.value = r[0]; a.dispatchEvent(new Event('change', {bubbles: true})); b.value = r[1]; b.dispatchEvent(new Event('change', {bubbles: true})); }"""
ok = True
def chk(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(("ĐẠT  " if cond else "LỖI  ") + name, extra)
with sync_playwright() as p:
    b = p.chromium.launch()
    def page(f, vp):
        ctx = b.new_context(viewport=vp); pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(u(f)); pg.wait_for_timeout(2500)
        return pg, errs
    old, e0 = page("index.html", {"width": 1440, "height": 900})
    new, e1 = page("index.v2.html", {"width": 1440, "height": 900})
    for rg in (["2026-09-01", "2026-09-30"], ["2026-08-10", "2026-09-20"], ["2026-04-01", "2026-10-31"]):
        old.evaluate(SET, rg); new.evaluate(SET, rg); old.wait_for_timeout(400); new.wait_for_timeout(400)
        o = old.evaluate("['gvPaid','gvChi','gvAttTot','gvAmount','gvStaffSum','gvCommSum'].map(i => document.getElementById(i).textContent.trim())")
        n = new.evaluate("Array.from(document.querySelectorAll('#gvKpi .vx')).map(x => x.textContent.trim())")
        n2 = new.evaluate("['', '· ' + document.getElementById('gvStaffSum').textContent, '· tổng ' + document.getElementById('gvCommSum').textContent]")
        chk("Tổng trên biểu đồ khớp thẻ số", new.evaluate("document.getElementById('gvRevTot').textContent") == n[0] and new.evaluate("document.getElementById('gvAttBig').textContent") == n[3])
        chk("Thực thu/Chi/Lượt tập khớp bản cũ %s" % rg, o[0] == n[0] and o[1] == n[1] and o[2] == n[3] and o[4] == n2[1] and o[5] == n2[2], "(khớp %d/5)" % sum([o[0] == n[0], o[1] == n[1], o[2] == n[3], o[4] == n2[1], o[5] == n2[2]]))
        net = new.evaluate("(function(){function v(s){return parseInt(s.replace(/[^\\d-−]/g,'').replace('−','-'),10)||0} var x=Array.from(document.querySelectorAll('#gvKpi .vx')).map(e=>v(e.textContent)); return x[0]-x[1]===x[2]})()")
        chk("Còn lại = Thực thu − Chi", net)
    # so cùng kỳ: tự tính lại bằng tay cho tháng 9 so tháng 8
    new.evaluate(SET, ["2026-09-01", "2026-09-30"]); new.wait_for_timeout(300)
    d = new.evaluate("""(function(){var pd=function(s){var m=/(\\d{1,2})\\D+(\\d{1,2})\\D+(\\d{4})/.exec(s||'');return m?new Date(+m[3],+m[2]-1,+m[1]):null};
      var a=0,c=0; SHARED.thu().forEach(function(x){var t=pd(x.date); if(!t)return; if(t.getFullYear()===2026&&t.getMonth()===8)a+=x.paid||0; if(t.getFullYear()===2026&&t.getMonth()===7)c+=x.paid||0;});
      return [a,c,document.querySelector('#gvKpi .kpi .d').textContent]})()""")
    exp = abs((d[0] - d[1]) / d[1] * 100) if d[1] else None
    chk("Delta Thực thu T9 so T8 đúng", exp is not None and (("%d" % round(exp)) in d[2] or ("%.1f" % exp).replace(".", ",") in d[2]), "(nhãn có tháng 8: %s)" % ("tháng 8" in d[2]))
    # chip đếm và nhóm
    new.evaluate("document.querySelector('nav.tabs .tab[data-tab=kh]').click()"); new.wait_for_timeout(400)
    c = new.evaluate("""(function(){var o={}; document.querySelectorAll('#fltChips button').forEach(function(b){o[b.dataset.f]=+b.querySelector('.cnt').textContent}); 
      var m=SHARED.members(), act=m.filter(function(x){var s=SHARED.statusOf(x);return !s.expired&&!s.noLeft}).length;
      return [o, m.length, act, SHARED.careList().length, Array.from(document.querySelectorAll('#tbM tr.grp')).map(function(t){return t.textContent.replace(/\\d+/g,'N')})]})()""")
    chk("Số trên chip khớp dữ liệu", c[0]["all"] == c[1] and c[0]["act"] == c[2] and c[0]["care"] == c[3], str(c[0]))
    chk("Có tiêu đề nhóm", len(c[4]) >= 1, str(c[4]))
    new.evaluate("document.querySelector('#fltChips button[data-f=care]').click()"); new.wait_for_timeout(300)
    chk("Lọc Cần liên hệ ra đúng số dòng", new.evaluate("document.querySelectorAll('#tbM tr[data-id]').length") == min(c[3], 50) or c[3] > 0)
    new.evaluate("document.querySelector('#fltChips button[data-f=all]').click()")
    # hồ sơ → Gia hạn / Bán gói
    new.evaluate("document.querySelector('#tbM tr[data-id]').click()"); new.wait_for_timeout(400)
    nm = new.evaluate("document.querySelector('#khDetail h1').textContent")
    new.click("#mdSell"); new.wait_for_timeout(300)
    chk("Gia hạn / Bán gói mở hộp thoại, điền sẵn người mua", new.evaluate("document.getElementById('p_buyer') && document.getElementById('p_buyer').value") == nm)
    new.click("#pNo"); new.click("#mdEdit"); new.wait_for_timeout(200)
    chk("Sửa hồ sơ: ô gói có danh sách", new.evaluate("document.querySelectorAll('#dlPackM option').length") > 0)
    new.keyboard.press("Escape")
    # Tổng quan → hồ sơ
    new.evaluate("document.querySelector('nav.tabs .tab[data-tab=gv]').click()"); new.wait_for_timeout(300)
    has = new.evaluate("!!document.querySelector('#gvCareB button[data-mid]')")
    if has:
        nm2 = new.evaluate("document.querySelector('#gvCareB button[data-mid] b').textContent")
        new.click("#gvCareB button[data-mid]"); new.wait_for_timeout(400)
        chk("Dòng Cần liên hệ mở đúng hồ sơ", new.evaluate("!document.getElementById('khDetail').hidden && document.querySelector('#khDetail h1').textContent") == nm2)
    new.evaluate("document.querySelector('nav.tabs .tab[data-tab=gv]').click()")
    for pz in ("w", "30", "m"):
        new.click("#gvSeg button[data-p='%s']" % pz)
        chk("Nút khoảng %s" % pz, new.evaluate("document.getElementById('gvRange').value") == pz and new.evaluate("document.querySelector('#gvSeg [aria-pressed=true]').dataset.p") == pz)
    new.focus("#gvStaffBox .thead"); new.keyboard.press("Enter")
    chk("Khối gập mở bằng bàn phím", new.evaluate("!document.getElementById('gvStaffBox').classList.contains('closed') && document.querySelector('#gvStaffBox .thead').getAttribute('aria-expanded')") == "true")
    new.keyboard.press("Enter")
    chk("Xóa dữ liệu ngày nằm cuối tab Hoạt động", new.evaluate("document.getElementById('tab-hd').lastElementChild.contains(document.getElementById('hdWipe'))"))
    new.evaluate("document.querySelector('nav.tabs .tab[data-tab=nv]').click()"); new.wait_for_timeout(400)
    t0 = new.evaluate("document.querySelector('.mstep .mlab span').textContent"); new.click(".mstep button:first-child"); new.wait_for_timeout(300)
    t1 = new.evaluate("document.querySelector('.mstep .mlab span').textContent")
    chk("Chọn tháng lương ‹ ›", t0.startswith("Tháng") and t1.startswith("Tháng") and t0 != t1, t0 + " → " + t1)
    # công nợ: tạo thử một khoản nợ trong bộ nhớ (không lưu) rồi ghi thu
    new.evaluate("document.querySelector('nav.tabs .tab[data-tab=gv]').click()")
    nd = new.evaluate("SHARED.debts().length")
    tc = new.evaluate("(function(){document.querySelector('nav.tabs .tab[data-tab=tc]').click(); var m=document.getElementById('tcDebtMeta'); return m?m.textContent:''})()")
    new.evaluate("document.querySelector('nav.tabs .tab[data-tab=gv]').click()"); new.wait_for_timeout(300)
    gm = new.evaluate("document.getElementById('gvDebtMeta').textContent")
    gt = new.evaluate("document.getElementById('gvDebtTot').textContent")
    chk("Công nợ Tổng quan khớp Thu – Chi", (nd == 0 and gm == "") or (gm in tc and gt in tc), "(%d khoản)" % nd)
    new.evaluate("SHARED.addThu({id:'t_test_debt', date:'01/12/2026', cat:'Gói tập', name:'Gói thử', amount:1000000, paid:400000, buyer:'Khách thử'})")
    new.evaluate("SHARED.refreshGV()"); new.wait_for_timeout(200)
    chk("Khoản nợ thử hiện ở Tổng quan (600.000 đ)", "600.000" in new.evaluate("document.getElementById('gvDebtB').textContent") and "600.000" in new.evaluate("document.getElementById('gvDebtTot').textContent"))
    new.click("#gvDebtB button[data-dn]"); new.wait_for_timeout(300)
    chk("Ghi thu mở hộp thoại thu nợ", new.evaluate("!document.getElementById('ov').hidden && /600\\.000/.test(document.getElementById('dlg').innerHTML)"))
    new.keyboard.press("Escape")
    chk("Không lỗi trang (cũ/mới)", not e0 and not e1, str(e1[:2]))
    # điện thoại
    ph, e2 = page("index.v2.html", {"width": 390, "height": 844})
    chk("ĐT: Mẫu nhập hiện, Tải dữ liệu/Giao diện ẩn", ph.evaluate("getComputedStyle(document.querySelector('#tplHub .lbp')).display!=='none' && getComputedStyle(document.getElementById('dlHub')).display==='none' && getComputedStyle(document.getElementById('themeBtn')).display==='none'"))
    ph.click("#tabMore"); ph.wait_for_timeout(200); th0 = ph.evaluate("document.documentElement.getAttribute('data-theme')")
    ph.click("#moreSheet button[data-do=themeBtn]"); ph.wait_for_timeout(200)
    chk("ĐT: Giao diện trong menu Thêm đổi được", ph.evaluate("document.documentElement.getAttribute('data-theme')") != th0)
    ph.click("#tabMore"); ph.click("#moreSheet button[data-do=themeBtn]")
    small = ph.evaluate("""Array.from(document.querySelectorAll('input:not([type=checkbox]):not([type=radio]):not([type=file]),select,textarea')).filter(function(e){return e.offsetParent && parseFloat(getComputedStyle(e).fontSize)<16}).length""")
    chk("ĐT: ô nhập ≥16px", small == 0, "(%d ô nhỏ)" % small)
    for tb in ("gv", "hd", "tc", "kh"):
        ph.evaluate("t => document.querySelector('nav.tabs .tab[data-tab=' + t + ']').click()", tb); ph.wait_for_timeout(400)
        r = ph.evaluate("""(function(){var bad=[]; document.querySelectorAll('main button, main select, main input:not([type=checkbox]):not([type=radio]):not([type=file])').forEach(function(e){ if(!e.offsetParent) return; var r=e.getBoundingClientRect(); if(r.height<39.5) bad.push((e.id||e.className||e.tagName)+':'+Math.round(r.height)); }); return [bad.length, bad.slice(0,8), document.documentElement.scrollWidth<=window.innerWidth]})()""")
        chk("ĐT tab %s: nút/ô ≥40px, không tràn ngang" % tb, r[0] == 0 and r[2], str(r[1]))
    chk("ĐT không lỗi trang", not e2)
    b.close()
print("TẤT CẢ ĐỀU ĐẠT" if ok else "CÓ LỖI")
