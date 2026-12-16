# -*- coding: utf-8 -*-
"""Áp bản giao diện mới (Đợt 1–3 của de-xuat/KE_HOACH.md) lên mã nguồn artifact.

    python -X utf8 tools/apply_ui.py [nguồn] [đích]

Mặc định: artifact/index.html -> artifact/index.v2.html. File nguồn không bị sửa.
Mỗi chỗ thay đều kiểm tra chuỗi cũ xuất hiện đúng số lần mong đợi.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "artifact" / "index.html"
DST = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "artifact" / "index.v2.html"

s = SRC.read_text(encoding="utf-8")
if "UI v2 (Đợt 1–3)" in s:
    sys.exit("File nguồn đã là bản v2, dừng.")


def swap(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, "Mong %d lần, thấy %d: %r" % (count, n, old[:90])
    s = s.replace(old, new)


def between(start, end, new, include_end=False):
    """Thay đoạn từ `start` tới ngay trước `end` (hoặc gồm cả `end`)."""
    global s
    assert s.count(start) == 1, "start: %r x%d" % (start[:70], s.count(start))
    i = s.index(start)
    j = s.index(end, i)
    if include_end:
        j += len(end)
    s = s[:i] + new + s[j:]


# ---------------------------------------------------------------- CSS
CSS = r"""
/* ===== UI v2 (Đợt 1–3) ===== */
:root{--bg:#f4f3f1;--text:#1c1a19;--muted:#66625e;--accent:#d33f2a;--accent-strong:#bf3724;--accent-ink:#b8321f;
  --ghost:#dcd8d3;--a1:#1c1a19;--a2:#8a8581;--a3:#cfcac5;--warn:#9a5200;--mute-soft:#ebe9e6;--radius:16px}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#0f0e0e;--surface:#1d1b1a;--text:#f3f1ee;--muted:#a8a39d;
  --accent:#d33f2a;--accent-strong:#e0513c;--accent-ink:#ff8a75;--ghost:#3b3836;--a1:#f3f1ee;--a2:#8f8a85;--a3:#4c4845;--warn:#f0a23b;--mute-soft:#2b2927}}
:root[data-theme="dark"]{--bg:#0f0e0e;--surface:#1d1b1a;--text:#f3f1ee;--muted:#a8a39d;
  --accent:#d33f2a;--accent-strong:#e0513c;--accent-ink:#ff8a75;--ghost:#3b3836;--a1:#f3f1ee;--a2:#8f8a85;--a3:#4c4845;--warn:#f0a23b;--mute-soft:#2b2927}

/* một màu nhấn; chữ màu nhấn dùng tông đậm hơn cho đủ tương phản */
button.primary,main button.primary,.dlg button.primary{background:var(--accent);color:#fff;border-color:transparent}
button.primary:hover,main button.primary:hover,.dlg button.primary:hover{background:var(--accent-strong)}
.plink,.pill,.mdav,select.clsadd{color:var(--accent-ink)}
main .backlink{color:var(--accent-ink)!important}
.moresheet button .ic{color:var(--muted)}

/* chữ phụ không nhỏ hơn 13px */
.ok,.sm-t,.meta,.tag,.thead small,.statc .l,.statc .s,.foldnote,.chmax,.note,#svStat{font-size:13px}
::placeholder{color:var(--muted)!important;opacity:1!important}
.statc .v,td.num,th.num{white-space:nowrap}
.tag.mute{background:var(--mute-soft);color:var(--muted)}
.side .brand .bsub{color:var(--muted);opacity:1;font-size:13px}

/* nút: bước nhấn, vòng focus, giảm chuyển động */
button{transition:transform .12s cubic-bezier(.2,.8,.2,1),background-color .15s cubic-bezier(.2,.8,.2,1),color .15s}
button:active{transform:translateY(1px) scale(.985)}
@media (hover:hover){button.primary:hover{transform:translateY(-1px)}button.primary:active{transform:translateY(1px) scale(.985)}}
button:focus-visible,a:focus-visible,[tabindex]:focus-visible,[role=button]:focus-visible{outline:2px solid var(--accent)!important;outline-offset:2px;box-shadow:none}
button,a,select,input,label,.tab{touch-action:manipulation}
.dlg,.moresheet,.scroll{overscroll-behavior:contain}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important;scroll-behavior:auto!important}}

.lbp,.phonly{display:none}
#bakNote{margin:0 0 14px;padding:8px 12px}
.dangerzone{margin-top:28px;padding-top:16px;border-top:1px solid var(--hair);display:flex;justify-content:flex-end}

/* chọn tháng kiểu ‹ Tháng 12/2026 › */
.mstep{display:inline-flex;align-items:center;gap:4px}
.mstep .mlab{position:relative;display:inline-flex;align-items:center;min-height:34px;padding:0 12px;border-radius:8px;background:var(--fill);font-weight:600;font-variant-numeric:tabular-nums;cursor:pointer}
.mstep .mlab input{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;min-height:0;padding:0;border:0}
main .mstep button{min-width:34px;padding:0;font-size:17px;line-height:1}

/* ---- Tổng quan ---- */
.gvtop{display:flex;align-items:center;gap:12px;margin:14px 0 10px}
.gvtop h1{margin:0}
.gvtb{margin:0 0 14px}
#gvSeg{display:inline-flex;background:var(--fill);border-radius:10px;padding:3px;gap:2px;max-width:100%}
main #gvSeg button{background:none;box-shadow:none;min-height:34px;padding:0 13px;border-radius:8px;font-size:13.5px;font-weight:500;color:var(--muted);white-space:nowrap;min-width:0}
main #gvSeg button:hover{color:var(--text)}
main #gvSeg button[aria-pressed="true"]{background:var(--text);color:var(--bg);font-weight:600}
.gvdates{display:inline-flex;align-items:center;gap:8px;flex-wrap:wrap}
.gvdates[hidden]{display:none}
.kpis{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin:0 0 14px}
.kpi{min-width:0;min-height:0;padding:15px 16px 14px;gap:0}
.kpi .l{margin:0 0 6px}
.kpi .v{font-size:22px;font-weight:650;letter-spacing:-.02em;line-height:1.2}
.kpi .vc{display:none}
.kpi .s{margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kpi .s2{order:4;font-size:13px;color:var(--muted);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.dl{font-weight:600;font-variant-numeric:tabular-nums}
.dl.good{color:var(--good)}.dl.bad{color:var(--err)}.dl.mute{color:var(--muted)}
.gvmtd{margin:-4px 2px 14px}
.lrows{display:flex;flex-direction:column}
.lrow,main button.lrow{display:flex;align-items:center;gap:12px;width:100%;min-height:54px;padding:9px 18px;border:0;border-top:1px solid var(--hair);border-radius:0;background:none;box-shadow:none;text-align:left;color:inherit;font:inherit;font-weight:400}
.lrows>.lrow:first-child{border-top:0}
main button.lrow{cursor:pointer}
main button.lrow:hover{background:var(--fill)}
main button.lrow:active{transform:none}
.lmain{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px}
.lmain b{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lmain small{color:var(--muted);font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lrow .tag{margin:0;flex:none;white-space:nowrap}
.lrow .amt{font-weight:650;font-variant-numeric:tabular-nums;white-space:nowrap}
.lrow .chev{color:var(--muted);flex:none}
.lempty{padding:20px 18px 24px;color:var(--muted)}
main button.lmore{margin:4px 12px 12px;align-self:flex-start;background:none;color:var(--accent-ink);font-weight:600;padding:0 6px}
.row2>.box>.lrows{flex:1}
.gvstrip{display:flex;flex-wrap:wrap;gap:6px 22px;margin:14px 0 2px;color:var(--muted);font-size:13px}
.gvstrip:empty{display:none}
.gvstrip span{display:inline-flex;align-items:center;gap:7px}
.gvstrip span::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--line)}
.gvstrip span.warn{color:var(--warn)}.gvstrip span.warn::before{background:var(--warn)}
main .gvstrip button{background:none;min-height:0;padding:0;color:var(--accent-ink);font-weight:600;font-size:13px}
.chmax{display:flex;flex-wrap:wrap;gap:4px 14px;align-items:center;margin-bottom:6px;color:var(--muted)}
.lg{display:inline-flex;align-items:center;gap:6px}
.lg i{width:10px;height:10px;border-radius:3px;display:inline-block}

/* ---- Hội viên ---- */
tr.grp td{background:var(--bg);font-size:13px;font-weight:650;color:var(--muted);padding:8px 16px!important;border-top:1px solid var(--hair)}
tr.grp:hover td{background:var(--bg)}
.chips .cnt{margin-left:6px;opacity:.65;font-variant-numeric:tabular-nums}
.mdhead #mdEdit{margin-right:0}

@media (min-width:900px){
  nav.tabs .tab .ic{color:var(--muted)}
  nav.tabs .tab.on{background:var(--fill2);color:var(--text);font-weight:650}
  nav.tabs .tab.on .ic{color:var(--accent)}
}
@media (max-width:1180px) and (min-width:900px){.kpis{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:899px){
  input:not([type=checkbox]):not([type=radio]),select,textarea{font-size:16px!important;min-height:44px}
  main button,.dlg button{min-height:44px!important}
  main button.sm,.dlg button.sm,main .chips button,main .seg button{min-height:44px!important;min-width:44px}
  main button.lrow{min-height:54px!important}
  main button.icon{min-width:44px}
  main button.lmore,main .gvstrip button{min-height:44px}
  nav.tabs .tab .ic,nav.tabs .tabmore .ic{color:currentColor}
  nav.tabs .tab,nav.tabs .tabmore{color:var(--muted)}
  nav.tabs .tab.on,nav.tabs .tabmore.on{color:var(--accent-ink)}
  nav.tabs .tab .lb,nav.tabs .tabmore .lb{font-size:12px;white-space:nowrap}
  .sidefoot #dlHub,.sidefoot #themeBtn{display:none}
  .sidefoot #tplHub{gap:6px;padding:0 12px;min-height:44px;border-radius:999px;background:var(--fill);align-items:center}
  .sidefoot #tplHub .lbp{display:inline;font-size:13px;font-weight:600;white-space:nowrap}
  .sidefoot #btnSave{min-width:44px;min-height:44px;align-items:center;justify-content:center}
  .sidefoot #svStat{font-size:0!important;gap:6px!important;white-space:nowrap}
  .sidefoot #svStat::after{content:attr(data-s);font-size:13px;color:var(--muted)}
  .sidefoot #svStat.statbad::after{color:var(--err);font-weight:650}
  .phonly{display:inline-flex}
  .gvtop{margin:8px 0 10px}
  #gvSeg{display:flex;width:100%}
  main #gvSeg button{flex:1 1 auto;padding:0 5px;font-size:13px;min-height:44px!important;min-width:0}
  .gvdates{width:100%}.gvdates input{flex:1;min-width:0}
  .kpis{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
  .kpi{padding:13px 14px 12px}
  .kpi:first-child{grid-column:1/-1}
  .kpi .vx{display:none}.kpi .vc{display:inline}
  .kpi.exact .vx{display:inline;font-size:18px}.kpi.exact .vc{display:none}
  .lrow,main button.lrow{padding:9px 14px;gap:10px}
  .mdhead{flex-wrap:wrap}
  .mdhead #mdEdit,.mdhead #mdSell{flex:1}
  .dangerzone{justify-content:stretch}.dangerzone button{width:100%}
}
"""
CSS += (ROOT / "tools" / "ui_gv.css").read_text(encoding="utf-8")
CSS += (ROOT / "tools" / "ui_all.css").read_text(encoding="utf-8")
head_end = s.index("</style>")
assert head_end < s.index("<body"), "</style> đầu tiên không nằm trong <head>"
s = s[:head_end] + CSS + s[head_end:]

# ---------------------------------------------------------------- HTML chung
if "claude:search" not in s:
    i = s.index("</title>") + len("</title>")
    s = s[:i] + '\n<meta name="claude:search" content="Ứng dụng quản lý phòng tập: tổng quan doanh thu và lượt tập, điểm danh theo ngày, thu chi và công nợ, hội viên và gói tập, nhân viên và lương, kho hàng. Giao diện bảng điều khiển sáng hoặc tối, dùng được trên máy tính và điện thoại. Gym management dashboard, CRM phòng gym.">' + s[i:]
swap('<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
     '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
     '<meta name="theme-color" content="#f4f3f1" media="(prefers-color-scheme: light)">\n'
     '<meta name="theme-color" content="#0f0e0e" media="(prefers-color-scheme: dark)">')

swap('<span class="lb">Tải mẫu nhập</span>', '<span class="lb">Tải mẫu nhập</span><span class="lbp">Mẫu nhập</span>')
swap('<button id="btnSave" type="button" title="Đẩy ngay lên kho">', '<button id="btnSave" type="button" title="Đẩy ngay lên kho" aria-label="Lưu ngay">')

IC = '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
swap('<span>Kho hàng</span></button></div>',
     '<span>Kho hàng</span></button>'
     '<button type="button" data-do="dlHub">' + IC + '<path d="M12 3.5v12M7 10.5l5 5 5-5M4 19.5h16"/></svg><span>Sao lưu / Tải dữ liệu</span></button>'
     '<button type="button" data-do="themeBtn">' + IC + '<path d="M20.5 14.5A8.5 8.5 0 0 1 9.5 3.5a8.5 8.5 0 1 0 11 11z"/></svg><span>Giao diện sáng / tối</span></button></div>')

swap('document.querySelectorAll(".tab").forEach(function (b) { b.classList.toggle("on", b.dataset.tab === name); });',
     'document.querySelectorAll(".tab").forEach(function (b) { var on = b.dataset.tab === name; b.classList.toggle("on", on); if (on) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current"); });')

# trạng thái lưu: chữ ngắn cho điện thoại
swap('function stat(msg, bad) { var el = $("svStat"); el.textContent = msg;',
     'function stat(msg, bad) { var el = $("svStat"); el.textContent = msg; el.title = msg; '
     'el.setAttribute("data-s", !msg ? "" : bad ? "Chưa đồng bộ" : /kết nối/.test(msg) ? "Chưa kết nối" : /thất bại/.test(msg) ? "Chưa đồng bộ" : /Có thay đổi|lưu\\.\\.\\.|lưu…/.test(msg) ? "Đang lưu…" : /đang tải|Đang tải|gộp/.test(msg) ? "Đang tải…" : "Đã lưu");')

# gợi ý sai tên nút
swap('Chưa có phiên nhập nào. Tải file mẫu ở nút ⬇ Tải dữ liệu, nhân viên điền xong thì bấm "Nhập từ file" ở tab Hoạt động.',
     'Chưa có phiên nhập nào. Tải file mẫu ở nút "Tải mẫu nhập", nhân viên điền xong thì bấm "Nhập file ngày" ở tab Hoạt động.')

swap('Chấm công nhập qua "Nhập từ file" ở tab Hoạt động (sheet ChamCong)', 'Chấm công nhập qua "Nhập file ngày" (sheet ChamCong)')

swap('Hãy dùng nút "⬇ Tải dữ liệu" để giữ lại thay đổi.', 'Hãy dùng nút "Sao lưu" để giữ lại thay đổi.', 2)

# placeholder ngắn lại
swap('placeholder="+ Thêm buổi PT — gõ tên hội viên gói PT"', 'placeholder="+ Thêm buổi PT"')
swap('placeholder="+ Thêm hội viên tập tự do — chọn trong danh sách rồi Enter"', 'placeholder="+ Thêm hội viên tập tự do"')
swap('placeholder="Hội viên (chọn trong danh sách)"', 'placeholder="Chọn hội viên"')

# đ thống nhất, dấu ba chấm
swap('Number(n).toLocaleString("vi-VN") + " ₫"; }', 'Number(n).toLocaleString("vi-VN") + " đ"; }')
n_dots = len(re.findall(r'\.\.\.(?=["\'])', s))
s = re.sub(r'\.\.\.(?=["\'])', "…", s)
swap('>... còn ', '>… còn ')

# ---------------------------------------------------------------- Tổng quan: markup
between('<div id="bakNote" class="note" hidden', '\n', '')
BAK = ('<div id="bakNote" class="note" hidden style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">'
       '<span id="bakNoteT" style="flex:1 1 240px"></span><button class="sm" id="bakLater">Để mai</button>'
       '<button class="sm" id="bakNow">Tải sao lưu</button></div>')
GV = r'''  <section id="tab-gv" hidden>
    <div class="gvtop"><h1>Tổng quan</h1><span class="spacer"></span><button id="gvHtml" class="primary" type="button">Tạo báo cáo</button></div>
    <div class="tb gvtb">
      <div id="gvSeg" role="group" aria-label="Khoảng thời gian">
        <button type="button" data-p="w" aria-pressed="false">Tuần này</button>
        <button type="button" data-p="m" aria-pressed="true">Tháng này</button>
        <button type="button" data-p="pm" aria-pressed="false">Tháng trước</button>
        <button type="button" data-p="30" aria-pressed="false">30 ngày</button>
        <button type="button" data-p="c" aria-pressed="false">Tùy chọn</button>
      </div>
      <select id="gvRange" hidden aria-hidden="true" tabindex="-1">
        <option value="w">Tuần này</option>
        <option value="pw">Tuần trước</option>
        <option value="m" selected>Tháng này</option>
        <option value="pm">Tháng trước</option>
        <option value="30">30 ngày qua</option>
        <option value="c">Tùy chọn</option>
      </select>
      <span class="gvdates" id="gvDates" hidden><input type="date" id="gvFrom" aria-label="Từ ngày"><span class="ok">đến</span><input type="date" id="gvTo" aria-label="Đến ngày"></span>
      <span class="ok" id="gvLabel"></span>
    </div>
    <div class="ok" id="okG" role="status"></div>
    ''' + BAK + r'''
    <div class="kpis" id="gvKpi"></div>
    <div class="ok gvmtd" id="gvMTDWrap" hidden><span id="gvMTDL"></span>: <b id="gvMTD"></b></div>
    <div class="row2">
    <div class="box" id="gvCare">
      <div class="thead">Cần liên hệ <small class="ok" id="gvCareMeta"></small></div>
      <div class="lrows" id="gvCareB"></div>
    </div>
    <div class="box" id="gvDebt">
      <div class="thead">Công nợ chưa thu <small class="ok" id="gvDebtMeta"></small></div>
      <div class="lrows" id="gvDebtB"></div>
    </div>
    </div>
    <div class="gvstrip" id="gvStrip"></div>
    <div class="row2">
    <div class="box">
      <div class="thead">Doanh thu</div>
      <div class="pad scroll" id="gvChart"></div>
    </div>
    <div class="box">
      <div class="thead">Lượt tập <small class="ok" id="gvAttMeta"></small></div>
      <div class="pad scroll" id="gvAtt"></div>
    </div>
    </div>
    <div class="box fold closed" id="gvStaffBox">
      <div class="thead">Giờ công nhân viên <small class="ok" id="gvStaffSum"></small></div>
      <div class="scroll"><table><thead><tr>
        <th>Nhân viên</th><th class="num">Ngày công</th><th class="num">Tổng giờ</th>
      </tr></thead><tbody id="gvStaff"></tbody></table></div>
    </div>
    <div class="box fold closed" id="gvCommBox">
      <div class="thead">Hoa hồng sale <small class="ok" id="gvCommSum"></small></div>
      <div class="foldnote">Tính trọn theo tháng lịch chạm khoảng đang xem. Từ 11/2026: hoa hồng = 10% số tiền đã thu của gói tập và hàng (supplements, quần áo), không phân nguồn, không áp bậc; đồ uống không tính. Các tháng trước 11/2026 giữ cách tính cũ.</div>
      <div class="scroll"><table><thead><tr>
        <th>Người sale</th><th class="num">Gói tập (thành tiền)</th><th class="num">HH gói</th><th class="num">Hàng (thành tiền)</th><th class="num">HH hàng</th><th class="num">Tổng hoa hồng</th>
      </tr></thead><tbody id="gvComm"></tbody></table></div>
    </div>
  </section>'''
GV = (ROOT / "tools" / "ui_gv.html").read_text(encoding="utf-8").replace("{BAK}", BAK)
between('  <section id="tab-gv" hidden>', '</section>', GV, include_end=True)

# ---------------------------------------------------------------- Tổng quan: JS
GVJS = r'''  var A1 = "var(--a1,#1c1a19)", A2 = "var(--a2,#8a8581)", A3 = "var(--a3,#cfcac5)";
  function fmtTickM(v) {
    if (v >= 1e6) { var t9 = v / 1e6; return (t9 % 1 ? String(Math.round(t9 * 10) / 10).replace(".", ",") : t9) + "tr"; }
    if (v >= 1e3) return Math.round(v / 1e3) + "k";
    return v;
  }
  /* Số gọn cho thẻ trên điện thoại: cắt bớt, không làm tròn lên */
  function moneyC(n) {
    var sg = n < 0 ? "−" : "", v = Math.abs(n || 0);
    function cut(x, d) { var k = Math.pow(10, d); return String(Math.floor(x * k + 1e-9) / k).replace(".", ","); }
    if (v >= 1e9) return sg + cut(v / 1e9, 2) + " tỷ";
    if (v >= 1e6) return sg + cut(v / 1e6, 1) + " tr";
    return money(n);
  }
  function axisSvg(days, maxV, drawBars, opt) {
    opt = opt || {};
    var n = days.length, bw = Math.max(5, Math.min(22, Math.floor(700 / n) - 3)), gap = 3;
    var CH = 236, TOPP = 6, H = TOPP + CH + 26;
    var padL = opt.axis ? 52 : 6;
    var W = padL + n * (bw + gap) + 8;
    var top = maxV || 1, nt = null;
    var todayS = fmtDate(startOfToday());
    var sv = '<svg viewBox="0 0 ' + W + " " + H + '" xmlns="http://www.w3.org/2000/svg" style="display:block;width:100%;height:auto">';
    if (opt.axis) {
      nt = niceTop(maxV || 1); top = nt.top;
      for (var v9 = 0; v9 <= top + 0.001; v9 += nt.step) {
        var gy = TOPP + CH - v9 / top * CH;
        sv += '<line x1="' + padL + '" y1="' + gy + '" x2="' + (W - 4) + '" y2="' + gy + '" stroke="var(--hair)" stroke-width="1"></line>';
        sv += '<text x="' + (padL - 7) + '" y="' + (gy + 5) + '" font-size="15" text-anchor="end" fill="var(--muted)">' + (opt.fmtTick ? opt.fmtTick(v9) : v9) + "</text>";
      }
    }
    var stepX = Math.max(1, Math.ceil(n / 8));
    var inset = opt.prev ? (bw >= 10 ? 3 : 1) : 0;
    days.forEach(function (d, i) {
      var x = padL + i * (bw + gap);
      var pv = opt.prev ? opt.prev[i] : null;
      if (pv > 0) {
        var ph = Math.max(2, Math.min(1, pv / top) * CH);
        sv += '<rect' + (drawBars.tip ? ' data-tip="' + drawBars.tip(d) + '"' : "") + ' x="' + x + '" y="' + (TOPP + CH - ph) + '" width="' + bw + '" height="' + ph + '" rx="1.5" fill="var(--ghost,#dcd8d3)"></rect>';
      }
      sv += drawBars.bar(d, x + inset, bw - inset * 2, TOPP, CH, top, d.date === todayS);
      if (i % stepX === 0) sv += '<text x="' + (x + bw / 2) + '" y="' + (H - 4) + '" font-size="16" text-anchor="middle" fill="var(--muted)">' + parseInt(d.date.slice(0, 2), 10) + "</text>";
    });
    sv += "</svg>";
    return sv;
  }
  function lgd(color, text) { return '<span class="lg"><i style="background:' + color + '"></i>' + esc(text) + "</span>"; }
  function chartAtt(days, opt) {
    opt = opt || {};
    var pv = opt.prev || null;
    var has = days.some(function (d) { return d.v > 0; }) || (pv && pv.some(function (x) { return x > 0; }));
    if (!has) return '<div class="ok">Chưa có lượt tập nào trong khoảng này.</div>';
    var SEG = [["c", A1], ["p", A2], ["f", A3]];
    var max = 0, maxP = 0;
    days.forEach(function (d) { if (d.v > max) max = d.v; });
    if (pv) pv.forEach(function (x) { if (x > maxP) maxP = x; });
    function tipOf(d) { return esc(d.date) + "|" + esc(d.v + " lượt · Lớp " + d.c + " · PT " + d.p + " · Tự do " + d.f + (pv && d.pv != null ? " · " + (opt.prevLabel || "Kỳ trước") + ": " + d.pv + " lượt" : "")); }
    return '<div class="chmax">' + (pv ? lgd("var(--ghost,#dcd8d3)", opt.prevLabel || "Kỳ trước") : "") + "<span>Cao nhất " + max + " lượt</span></div>" + axisSvg(days, Math.max(max, maxP), {
      tip: tipOf,
      bar: function (d, x, bw, TOPP, CH, top) {
        var tipv = tipOf(d);
        if (!d.v) return "";
        var out = "", yCur = TOPP + CH;
        SEG.forEach(function (sg) {
          var val = d[sg[0]] || 0; if (!val) return;
          var bh = Math.max(2, val / top * CH);
          yCur -= bh;
          out += '<rect data-tip="' + tipv + '" x="' + x + '" y="' + yCur + '" width="' + bw + '" height="' + bh + '" rx="1.5" fill="' + sg[1] + '"></rect>';
        });
        return out;
      }
    }, opt);
  }
  function chartHTML(days, fmt, emptyMsg, opt) {
    fmt = fmt || money;
    opt = opt || {};
    var pv = opt.prev || null;
    var has = days.some(function (d) { return d.v > 0; }) || (pv && pv.some(function (x) { return x > 0; }));
    if (!has) return '<div class="ok">' + (emptyMsg || "Chưa có doanh thu trong khoảng này.") + "</div>";
    var max = 0, maxP = 0;
    days.forEach(function (d) { if (d.v > max) max = d.v; });
    if (pv) pv.forEach(function (x) { if (x > maxP) maxP = x; });
    function tipOf(d) { return esc(d.date) + "|" + esc(fmt(d.v, d) + (pv && d.pv != null ? " · " + (opt.prevLabel || "Kỳ trước") + ": " + fmt(d.pv) : "")); }
    return '<div class="chmax">' + (pv ? lgd("var(--accent)", "Kỳ này") + lgd("var(--ghost,#dcd8d3)", opt.prevLabel || "Kỳ trước") : "") + "<span>Cao nhất " + esc(fmt(max)) + "</span></div>" + axisSvg(days, Math.max(max, maxP), {
      tip: tipOf,
      bar: function (d, x, bw, TOPP, CH, top, isToday) {
        var tipv = tipOf(d);
        if (!d.v) return "";
        var bh = Math.max(2, d.v / top * CH);
        return '<rect data-tip="' + tipv + '" x="' + x + '" y="' + (TOPP + CH - bh) + '" width="' + bw + '" height="' + bh + '" rx="1.5" fill="var(--accent)"' +
          (isToday && opt.markToday ? ' fill-opacity=".3" stroke="var(--accent)" stroke-width="1.2" stroke-dasharray="3 2"' : "") + "></rect>";
      }
    }, opt);
  }

  /* Kỳ so sánh: chọn trọn 1 tháng → tháng trước (khớp theo ngày); khoảng khác → khoảng liền trước cùng số ngày */
  function prevSeries(days) {
    var r = range(), a = r[0], b = r[1], n = days.length;
    var lastD = new Date(a.getFullYear(), a.getMonth() + 1, 0).getDate();
    var isMonth = a.getDate() === 1 && b.getFullYear() === a.getFullYear() && b.getMonth() === a.getMonth() && b.getDate() === lastD;
    var pm = new Date(a.getFullYear(), a.getMonth() - 1, 1);
    var label = isMonth ? "Tháng " + (pm.getMonth() + 1) : "Kỳ trước";
    var keys = days.map(function (d, i) {
      var di = new Date(a.getFullYear(), a.getMonth(), a.getDate() + i), p;
      if (isMonth) { p = new Date(pm.getFullYear(), pm.getMonth(), di.getDate()); if (p.getMonth() !== pm.getMonth()) return null; }
      else p = new Date(di.getFullYear(), di.getMonth(), di.getDate() - n);
      return fmtDate(p);
    });
    var idx = {}; keys.forEach(function (k, i) { if (k) idx[k] = i; });
    var rev = keys.map(function (k) { return k ? 0 : null; }), att = rev.slice();
    (SHARED.thu ? SHARED.thu() : []).forEach(function (x) { var k = normDate(x.date); if (idx[k] != null) rev[idx[k]] += x.paid || 0; });
    (SHARED.log ? SHARED.log() : []).forEach(function (e) { var k = normDate(e.date); if (idx[k] != null) att[idx[k]] += 1; });
    return { rev: rev, att: att, label: label };
  }
  /* So sánh cùng số ngày đã trôi qua: tháng → cùng kỳ tháng trước; khoảng khác → khoảng liền trước */
  function cmpRange(a, b) {
    var today = startOfToday(), end = b < today ? b : today;
    if (end < a) return null;
    var lastD = new Date(a.getFullYear(), a.getMonth() + 1, 0).getDate();
    var isMonth = a.getDate() === 1 && b.getFullYear() === a.getFullYear() && b.getMonth() === a.getMonth() && b.getDate() === lastD;
    var pa, pb, label;
    if (isMonth) {
      pa = new Date(a.getFullYear(), a.getMonth() - 1, 1);
      var pl = new Date(a.getFullYear(), a.getMonth(), 0).getDate();
      pb = new Date(pa.getFullYear(), pa.getMonth(), end.getDate() === lastD ? pl : Math.min(end.getDate(), pl));
      label = (end < b ? "cùng kỳ T" : "T") + (pa.getMonth() + 1);
    } else {
      var N = Math.round((b - a) / 86400000) + 1, n = Math.round((end - a) / 86400000) + 1;
      pa = new Date(a.getFullYear(), a.getMonth(), a.getDate() - N);
      pb = new Date(pa.getFullYear(), pa.getMonth(), pa.getDate() + n - 1);
      label = "kỳ trước";
    }
    return { a: a, end: end, pa: pa, pb: pb, label: label };
  }
  function sumR(a, b) {
    var o = { paid: 0, chi: 0, att: 0 };
    function inR(ds) { var d = parseDate(normDate(ds)); return d && d >= a && d <= b; }
    (SHARED.thu ? SHARED.thu() : []).forEach(function (x) { if (inR(x.date)) o.paid += x.paid || 0; });
    (SHARED.chi ? SHARED.chi() : []).forEach(function (x) { if (inR(x.date)) o.chi += x.amount || 0; });
    (SHARED.log ? SHARED.log() : []).forEach(function (e) { if (inR(e.date)) o.att += 1; });
    return o;
  }
  /* kind: "up" = tăng là tốt; "flat" = trung tính (chi) */
  function deltaHTML(cur, prev, kind, C, isMoney) {
    var show = isMoney ? money(prev) : String(prev);
    var tipv = esc(fmtDate(C.pa).slice(0, 5) + "–" + fmtDate(C.pb).slice(0, 5) + ": " + show);
    if (prev <= 0 || (!isMoney && prev < 5)) return '<span class="dl mute" title="' + tipv + '">' + esc(C.label) + ": " + esc(isMoney ? moneyC(prev) : show) + "</span>";
    var p = (cur - prev) / prev * 100, ap = Math.abs(p);
    var txt = ap >= 1000 ? ">999" : (ap < 10 ? String(Math.round(ap * 10) / 10).replace(".", ",") : String(Math.round(ap)));
    var cls = kind === "flat" || !p ? "mute" : (p > 0 ? "good" : "bad");
    return '<span class="dl ' + cls + '" title="' + tipv + '">' + (p > 0 ? "▲" : p < 0 ? "▼" : "–") + " " + txt + "%</span> " + esc(C.label);
  }
  function tile(label, exact, compact, sub, sub2) {
    return '<div class="statc kpi" title="' + esc(exact) + '"><div class="l">' + esc(label) + '</div><div class="v"><span class="vx">' + esc(exact) + '</span><span class="vc">' + esc(compact) + "</span></div>" +
      '<div class="s">' + (sub || "&nbsp;") + "</div>" + (sub2 ? '<div class="s2">' + sub2 + "</div>" : "") + "</div>";
  }
  function syncSeg() {
    var v = $("gvRange").value;
    $("gvSeg").querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.p === v ? "true" : "false"); });
    $("gvDates").hidden = v !== "c";
  }
  function renderGV() {
    var g = gvData();
    syncSeg();
    $("gvLabel").textContent = $("gvRange").value === "c" ? "" : g.label;
    var C = cmpRange(g.a, g.b), cur = null, prv = null;
    if (C) { cur = sumR(C.a, C.end); prv = sumR(C.pa, C.pb); }
    var mem = SHARED.members ? SHARED.members() : [];
    var act = mem.filter(function (m) { var st = SHARED.statusOf(m); return !st.expired && !st.noLeft; }).length;
    var net = g.paid - g.chi;
    $("gvKpi").innerHTML =
      tile("Thực thu", money(g.paid), moneyC(g.paid), C ? deltaHTML(cur.paid, prv.paid, "up", C, true) : "", "Bán ra " + esc(moneyC(g.amount))) +
      tile("Chi", money(g.chi), moneyC(g.chi), C ? deltaHTML(cur.chi, prv.chi, "flat", C, true) : "") +
      tile("Còn lại", money(net), moneyC(net), C ? deltaHTML(cur.paid - cur.chi, prv.paid - prv.chi, "up", C, true) : "") +
      tile("Lượt tập", g.attTot + " lượt", g.attTot + " lượt", C ? deltaHTML(cur.att, prv.att, "up", C, false) : "") +
      tile("Đang tập", act + " hội viên", act + " hội viên", "hiện tại · tổng " + mem.length);
    $("gvStaffSum").textContent = "· " + g.staff.length + " người · " + hrs(g.totH) + " giờ";
    $("gvCommSum").textContent = "· tổng " + money(g.commTot || 0);
    $("gvMTDWrap").hidden = !g.showMtd;
    if (g.showMtd) {
      $("gvMTD").textContent = money(g.mtd);
      $("gvMTDL").textContent = "Doanh thu tháng " + g.mtdM + "/" + g.mtdY + " tính đến " + fmtDate(g.mtdEnd);
    }
    var PV = prevSeries(g.days);
    g.days.forEach(function (d, i) { d.pv = PV.rev[i]; });
    g.att.forEach(function (d, i) { d.pv = PV.att[i]; });
    $("gvChart").innerHTML = chartHTML(g.days, null, null, { prev: PV.rev, prevLabel: PV.label, axis: true, fmtTick: fmtTickM, markToday: true });
    $("gvAttMeta").innerHTML = lgd(A1, "Lớp") + " " + lgd(A2, "PT") + " " + lgd(A3, "Tự do") + (g.attTot ? " · " + g.attTot + " lượt · TB " + Math.round(g.attTot / Math.max(1, g.attDays)) + "/ngày" : "");
    $("gvAtt").innerHTML = chartAtt(g.att, { prev: PV.att, prevLabel: PV.label, axis: true });
    var html = "";
    var maxH = g.staff.length ? g.staff[0].hrs : 0;
    g.staff.forEach(function (s) {
      var w = maxH > 0 ? Math.max(4, Math.round(s.hrs / maxH * 120)) : 0;
      html += "<tr><td>" + esc(s.name) + '</td><td class="num">' + s.days + '</td>' +
        '<td class="num"><span class="hbar" style="width:' + w + 'px"></span>' + hrs(s.hrs) + "</td></tr>";
    });
    if (g.staff.length) html += '<tr><td><b>Tổng</b></td><td></td><td class="num"><b>' + hrs(g.totH) + " giờ</b></td></tr>";
    else html = '<tr><td colspan="3" style="color:var(--muted);text-align:center;padding:24px">Chưa có dữ liệu chấm công trong khoảng này. Bấm "Nhập file ngày" ở tab Hoạt động.</td></tr>';
    $("gvStaff").innerHTML = html;
    var ch = "";
    gvCommD = g.comm; gvCommL = g.label;
    g.comm.forEach(function (s, si) {
      ch += '<tr><td><a href="#" class="plink" data-comm="' + si + '">' + esc(s.name) + '</a></td><td class="num">' + money(s.goi) + '</td><td class="num">' + money(s.goiHH) + (s.goi && s.mult != null ? ' <small style="color:var(--muted)">(bậc ' + Math.round(s.mult * 100) + "%)</small>" : "") +
        '</td><td class="num">' + money(s.hang) + '</td><td class="num">' + money(s.hangHH) +
        '</td><td class="num"><b>' + money(s.tot) + "</b></td></tr>";
    });
    if (g.comm.length) ch += '<tr><td><b>Tổng</b></td><td></td><td></td><td></td><td></td><td class="num"><b>' + money(g.commTot) + "</b></td></tr>";
    else ch = '<tr><td colspan="6" style="color:var(--muted);text-align:center;padding:24px">Chưa có khoản thu nào tính hoa hồng trong khoảng này.</td></tr>';
    $("gvComm").innerHTML = ch;

    /* Cần liên hệ (cùng quy tắc với tab Hội viên) */
    var care = SHARED.careList ? SHARED.careList() : [];
    $("gvCareMeta").textContent = care.length ? "· " + care.length + " hội viên" : "";
    $("gvCareB").innerHTML = care.length ? care.slice(0, 6).map(function (r) {
      return '<button type="button" class="lrow" data-mid="' + esc(r.id) + '"><span class="lmain"><b>' + esc(r.name) + "</b><small>" + esc([r.phone, r.pack ? "Gói " + r.pack : ""].filter(Boolean).join(" · ") || "–") + "</small></span>" +
        '<span class="tag ' + (/^Đã hết hạn/.test(r.reason) ? "bad" : "warn") + '">' + esc(r.reason) + '</span><span class="chev" aria-hidden="true">›</span></button>';
    }).join("") + (care.length > 6 ? '<button type="button" class="lmore" id="gvCareAll">Xem tất cả ' + care.length + " hội viên</button>" : "")
      : '<div class="lempty">Không có hội viên nào cần liên hệ.</div>';

    /* Công nợ chưa thu (cùng số với tab Thu – Chi) */
    var debts = SHARED.debts ? SHARED.debts() : [];
    $("gvDebtMeta").textContent = debts.length ? "· " + debts.length + " khoản · tổng " + money(debts.reduce(function (a9, r) { return a9 + r.owed; }, 0)) : "";
    $("gvDebtB").innerHTML = debts.length ? debts.slice(0, 6).map(function (r) {
      return '<div class="lrow"><span class="lmain"><b>' + esc(r.who || "–") + "</b><small>" + esc([r.item, r.date, r.days + " ngày"].filter(Boolean).join(" · ")) + "</small></span>" +
        '<span class="amt">' + money(r.owed) + '</span><button type="button" class="sm" data-dn="' + esc(r.id) + '">Ghi thu</button></div>';
    }).join("") + (debts.length > 6 ? '<button type="button" class="lmore" id="gvDebtAll">Xem tất cả ' + debts.length + " khoản</button>" : "")
      : '<div class="lempty">Không còn khoản nợ nào.</div>';

    /* Kho và sao lưu */
    var strip = "", out9 = 0, neg9 = 0;
    (SHARED.items ? SHARED.items() : []).forEach(function (i) { if (i.stock == null) return; if (i.stock === 0) out9++; else if (i.stock < 0) neg9++; });
    if (out9 || neg9) strip += '<span class="warn">Kho: ' + [out9 ? out9 + " mặt hàng hết" : "", neg9 ? neg9 + " âm kho" : ""].filter(Boolean).join(" · ") + ' <button type="button" id="gvGoWh">Xem kho</button></span>';
    var last9 = 0; try { last9 = +localStorage.getItem("pt_lastbak_v1") || 0; } catch (e9) {}
    var bd = last9 ? Math.floor((Date.now() - last9) / 86400000) : null;
    if (bd != null && bd < 7) strip += "<span>Sao lưu: " + (bd === 0 ? "hôm nay" : bd + " ngày trước") + "</span>";
    $("gvStrip").innerHTML = strip;
  }
  function goTab(name) { var tb = document.querySelector('nav.tabs .tab[data-tab="' + name + '"]'); if (tb) tb.click(); }
  $("tab-gv").addEventListener("click", function (e) {
    var b;
    if ((b = e.target.closest("button[data-p]"))) { $("gvRange").value = b.dataset.p; applyPreset(b.dataset.p); renderGV(); return; }
    if ((b = e.target.closest("button[data-mid]"))) { goTab("kh"); if (SHARED.memberDetail) SHARED.memberDetail(b.dataset.mid); return; }
    if ((b = e.target.closest("button[data-dn]"))) { if (SHARED.debtDlg) SHARED.debtDlg(b.dataset.dn); return; }
    if (e.target.closest("#gvCareAll")) { goTab("kh"); var c9 = document.querySelector('#fltChips button[data-f="care"]'); if (c9) c9.click(); return; }
    if (e.target.closest("#gvDebtAll")) { goTab("tc"); return; }
    if (e.target.closest("#gvGoWh")) { goTab("wh"); return; }
    if ((b = e.target.closest(".kpi"))) b.classList.toggle("exact");
  });
  /* đóng hộp thoại (vd. vừa ghi thu nợ) thì tính lại Tổng quan */
  if (window.MutationObserver) new MutationObserver(function () { if ($("ov").hidden && !$("tab-gv").hidden) renderGV(); }).observe($("ov"), { attributes: true, attributeFilter: ["hidden"] });
'''
GVJS = (ROOT / "tools" / "ui_gv.js").read_text(encoding="utf-8")
between('  function axisSvg(days, maxV, drawBars, opt) {', '  var gvCommD = [], gvCommL = "";', GVJS)

# báo cáo in: chú giải lượt tập theo màu mới
swap("""<span style="color:#0071e3">●</span> Lớp · <span style="color:#af52de">●</span> PT · <span style="color:#34c759">●</span> Tự do' +
        (g.attTot ? " · " + g.attTot""",
     """<span style="color:#1c1a19">●</span> Lớp · <span style="color:#8a8581">●</span> PT · <span style="color:#cfcac5">●</span> Tự do' +
        (g.attTot ? " · " + g.attTot""")
assert "#0071e3" not in s[s.index("/* ===== TAB TỔNG QUAN ===== */"):s.index("SHARED.refreshGV = renderGV;") + 6000], "còn màu cũ trong Tổng quan"

# Thu – Chi: mở cho Tổng quan / hồ sơ gọi
swap('SHARED.thuDlg = function (id) { thuDlg(id); };',
     'SHARED.thuDlg = function (id) { thuDlg(id); };\n'
     '  SHARED.debts = function () {\n'
     '    var now = startOfToday();\n'
     '    return thu.filter(function (x) { return debt(x) > 0; }).map(function (x) {\n'
     '      var d0 = parseDate(x.date);\n'
     '      return { id: x.id, who: x.buyer || x.name, item: x.name, date: x.date, owed: debt(x), days: d0 ? Math.max(0, Math.round((now - d0) / 86400000)) : 0 };\n'
     '    }).sort(function (a, b) { return b.days - a.days; });\n'
     '  };\n'
     '  SHARED.debtDlg = function (id) { var x = null; thu.forEach(function (y) { if (y.id === id) x = y; }); if (x) debtDlg(x); };')
swap('$("addPk").addEventListener("click", pkDlg);',
     '$("addPk").addEventListener("click", function () { pkDlg(); });\n'
     '  SHARED.pkDlg = function (pre) {\n'
     '    pkDlg();\n'
     '    if (!pre) return;\n'
     '    $("p_buyer").value = pre.buyer || ""; $("p_phone").value = pre.phone || "";\n'
     '    $("p_buyer").dispatchEvent(new Event("change"));\n'
     '    if (!$("p_phone").value) $("p_phone").value = pre.phone || "";\n'
     '  };')

# ---------------------------------------------------------------- Mỗi màn một nút chính
swap('<button id="addNV" class="primary">+ Thêm nhân viên</button>', '<button id="addNV">+ Thêm nhân viên</button>')
swap('<button id="slAdd" class="sm primary">+ Bán hàng</button>', '<button id="slAdd" class="sm">+ Bán hàng</button>')
swap("""'<td class="act"><button class="sm primary" data-open="'""", """'<td class="act"><button class="sm" data-open="'""")
swap("""' <span style="color:#e2b007;font-weight:400">· chưa khai lương</span>'""", """' <span class="tag warn">Chưa khai lương</span>'""")
swap("""'<span style="background:var(--accent);color:var(--accent-text);border-radius:999px;padding:6px 12px;font-weight:700;white-space:nowrap">' + moneyV(r.total) + '</span> ' +""",
     """'<span class="paytot">' + moneyV(r.total) + '</span> ' +""")

IC_DOWN = '<svg class="pi" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 11l5 5 5-5M5 20h14"/></svg>'
IC_PLUS = '<svg class="pi" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>'
# Kho hàng: đánh dấu ô tồn của mặt hàng không theo dõi tồn (để ẩn trên điện thoại)
swap("""'<td class="num"><b class="' + (tracked(i) && i.stock <= 0 ? "bad" : "") + '">' + n(i.stock) + "</b>" + tag + "</td>" +""",
     """'<td class="num' + (tracked(i) ? "" : " na") + '"><b class="' + (tracked(i) && i.stock <= 0 ? "bad" : "") + '">' + n(i.stock) + "</b>" + tag + "</td>" +""")
# Nhân viên: biểu tượng tải thay ký tự mũi tên
swap('<button id="paySum">⬇ Bảng lương tổng hợp</button>', '<button id="paySum">' + IC_DOWN + 'Bảng lương tổng hợp</button>')
swap('<button id="payAll" class="primary">⬇ Xuất tất cả phiếu lương</button>', '<button id="payAll" class="primary">' + IC_DOWN + 'Xuất tất cả phiếu lương</button>')
swap("""<button class="sm" data-slip="' + r.s.id + '">⬇ Phiếu</button>""", """<button class="sm" data-slip="' + r.s.id + '">Phiếu lương</button>""")

# ---------------------------------------------------------------- Hoạt động (Đợt 4)
swap('    <h1>Hoạt động</h1>\n    <p class="sub">Điểm danh, chấm công và thu – chi của từng ngày. Dữ liệu tự lưu.</p>\n    <div class="tb daybar">\n',
     '    <div class="hdhead">\n      <h1>Hoạt động</h1>\n      <span class="spacer"></span>\n'
     '      <button id="hdMore" type="button" class="phonly" aria-expanded="false" aria-label="Thao tác khác: tạo báo cáo hoạt động" title="Tạo báo cáo hoạt động">⋯</button>\n'
     '      <button id="bcPrint" type="button">Tạo báo cáo hoạt động</button>\n'
     '      <button id="impBtn" class="primary" type="button">Nhập file<span class="lbd"> ngày</span></button>\n'
     '      <input type="file" id="impFile" accept=".xlsx,.xls" hidden>\n'
     '    </div>\n    <div class="tb daybar">\n')
swap('      <button id="bcPrint" type="button">Tạo báo cáo ngày</button>\n      <button id="impBtn" class="primary" type="button">Nhập file ngày</button>\n      <input type="file" id="impFile" accept=".xlsx,.xls" hidden>\n    </div>\n',
     '      <nav class="hdjump" aria-label="Nhảy tới mục">\n'
     '        <button type="button" data-go="hdSecCls">Lớp</button><button type="button" data-go="hdSecPT">PT</button><button type="button" data-go="hdSecFree">Tự do</button>'
     '<button type="button" data-go="hdSecCC">Chấm công</button><button type="button" data-go="hdSecTC">Thu – Chi</button>\n'
     '      </nav>\n    </div>\n'
     '    <button type="button" class="hdcare" id="hdCare" hidden><span class="tag warn" id="hdCareN"></span><span class="t">hội viên cần liên hệ</span><span class="spacer"></span><span class="go">Xem danh sách</span></button>\n')
swap('    <div class="box clsbox">\n', '    <div class="box clsbox" id="hdSecCls">\n')
swap('    <div class="box">\n      <div class="thead">Private Training 1 – 1</div>', '    <div class="box" id="hdSecPT">\n      <div class="thead">Private Training 1 – 1</div>')
swap('    <div class="box">\n      <div class="thead">Hội viên tập tự do</div>', '    <div class="box" id="hdSecFree">\n      <div class="thead">Hội viên tập tự do</div>')
swap('    <div class="box">\n      <div class="thead">Chấm công nhân viên ', '    <div class="box" id="hdSecCC">\n      <div class="thead">Chấm công nhân viên ')
swap('    <div class="box">\n      <div class="thead"><span id="slHead">', '    <div class="box" id="hdSecTC">\n      <div class="thead"><span id="slHead">')
swap('      <div class="trow ok">Bấm vào một dòng để sửa. Thêm khoản tại đây hoặc ở tab Thu – Chi.</div>\n', '')
between('    <div class="box">\n      <div class="thead">Doanh thu</div>', '    <div class="box" id="hdCare" hidden>', '')
between('    <div class="box" id="hdCare" hidden>', '    <div class="box">\n      <div class="thead">Tổng kết tiền dạy</div>', '')
between('      var box = $("hdCare"); if (!box) return;\n', '    })();\n',
        '      var box = $("hdCare"); if (!box) return;\n      var rows = SHARED.careList ? SHARED.careList() : [];\n      box.hidden = !rows.length;\n      $("hdCareN").textContent = rows.length;\n')
between('    $("bcRev").innerHTML = "Doanh thu ngày "', '\n  }\n', '    /* khối Doanh thu đã bỏ */')

# Nhân viên: phiếu lương gập một dòng mỗi người; tên là nút (không dùng href="#")
swap("      html += '<div class=\"box slipc\">' +\n        '<div class=\"thead\"><a href=\"#\" data-prof=\"' + r.s.id + '\" style=\"color:inherit\"><b>' + esc(r.s.name) + \"</b></a>\" +",
     "      html += '<div class=\"box slipc fold closed\" data-sid=\"' + r.s.id + '\">' +\n        '<div class=\"thead\"><button type=\"button\" class=\"plink2\" data-prof=\"' + r.s.id + '\" title=\"Sửa hồ sơ nhân viên\"><b>' + esc(r.s.name) + \"</b></button>\" +")
swap('<div class="meta">Bấm tên để sửa hồ sơ (lương cơ bản, chức danh, SĐT...). "Khoản ±" nhập Media / BHXH / khoản trừ của tháng.</div>',
     '<div class="meta">Bấm vào dòng để xem chi tiết lương. Bấm tên để sửa hồ sơ. "Khoản ±" nhập Media / BHXH / khoản trừ của tháng.</div>')

# ô tìm kiếm: nhãn cho trình đọc màn hình, placeholder kết thúc bằng dấu ba chấm
swap('<input type="search" id="wq" class="qbig" placeholder="Tìm sản phẩm">', '<input type="search" id="wq" class="qbig" placeholder="Tìm sản phẩm…" aria-label="Tìm sản phẩm" autocomplete="off">')
swap('<input type="search" id="tq" placeholder="Tìm theo người mua, SĐT, tên hàng">', '<input type="search" id="tq" placeholder="Tìm người mua, SĐT, tên hàng…" aria-label="Tìm khoản thu" autocomplete="off">')
swap('<input type="search" id="cq" placeholder="Tìm khoản chi, người chi">', '<input type="search" id="cq" placeholder="Tìm khoản chi, người chi…" aria-label="Tìm khoản chi" autocomplete="off">')

swap('.clscard.has{box-shadow:var(--shadow),inset 3px 0 0 var(--accent)}', '.clscard.has{box-shadow:var(--shadow),inset 0 0 0 1px var(--accent)}')

# Khôi phục từ file sao lưu: ngày chỉ có đúng các lớp ghi trong file, không dựng sẵn toàn bộ lịch lớp (lớp trống)
swap('if (!reports[d]) reports[d] = { classes: SHARED.classNames.map(function (n) { return { name: n, coach: "", students: [] }; }), pts: [], free: [] };',
     'if (!reports[d]) reports[d] = { classes: [], pts: [], free: [] };')

# ---------------------------------------------------------------- Hội viên
swap('    <h1>Hội viên</h1>\n    <p class="sub">Bấm vào một hội viên để xem hồ sơ, lịch sử tập và các lần mua gói.</p>\n',
     '    <div class="khhead">\n      <h1>Hội viên</h1>\n      <span class="spacer"></span>\n'
     '      <button id="khMore" type="button" class="phonly" aria-expanded="false" aria-label="Thao tác khác: xuất Excel, nhập file" title="Xuất Excel, nhập file">⋯</button>\n'
     '      <button id="mXls" title="Xuất Excel danh sách đang lọc">' + IC_DOWN + 'Excel</button>\n'
     '      <button id="impM">Nhập file</button>\n'
     '      <button id="addM" class="primary" type="button">' + IC_PLUS + 'Thêm<span class="lbd"> hội viên</span></button>\n'
     '    </div>\n')
swap('      <span class="spacer"></span>\n      <button id="mXls" title="Xuất Excel danh sách đang lọc">⬇ Excel</button>\n      <button id="impM">Nhập file</button>\n      <button id="addM" class="primary" type="button">+ Thêm hội viên</button>\n', '')
swap('<input type="search" id="q" class="qbig" placeholder="Tìm theo tên hoặc SĐT">', '<input type="search" id="q" class="qbig" placeholder="Tìm theo tên hoặc SĐT…" aria-label="Tìm hội viên">')
swap('      <select id="fpk"></select>', '      <select id="fpk" aria-label="Lọc theo gói"></select>')
swap('        <option value="act">Đang tập (còn buổi, còn hạn)</option>',
     '        <option value="care">Cần liên hệ</option>\n        <option value="act">Đang tập (còn buổi, còn hạn)</option>')
between('    <div class="chips" id="fltChips">\n', '    </div>',
        '    <div class="chips" id="fltChips">\n'
        '      <button type="button" data-f="all" class="on">Tất cả<span class="cnt"></span></button>\n'
        '      <button type="button" data-f="care">Cần liên hệ<span class="cnt"></span></button>\n'
        '      <button type="button" data-f="act">Đang tập<span class="cnt"></span></button>\n'
        '      <button type="button" data-f="noLeft">Hết buổi<span class="cnt"></span></button>\n'
        '      <button type="button" data-f="expired">Hết hạn<span class="cnt"></span></button>\n'
        '      <button type="button" data-f="dupName">Trùng tên<span class="cnt"></span></button>\n')

swap('''    return { expired: expired, soon: soon, noLeft: !isFreeM(m) && m.left <= 0 };
  }
''', '''    return { expired: expired, soon: soon, noLeft: !isFreeM(m) && m.left <= 0 };
  }
  /* Lý do cần liên hệ: sắp hết hạn (7 ngày), mới quá hạn (≤ 3 ngày) hoặc còn 1–3 buổi */
  function careOf(m) {
    var now = startOfToday();
    var in7 = new Date(now.getTime() + 7 * 86400000), ago3 = new Date(now.getTime() - 3 * 86400000);
    var e = parseDate(m.expiry), rs = [];
    var left = (m.total || 0) - (m.used || 0), fr = isFreeM(m);
    if (!fr && (m.total || 0) > 0 && left <= 0) return rs;
    if (e && e < ago3) return rs;
    if (e && e < now) rs.push("Đã hết hạn " + m.expiry);
    else if (e && e <= in7) rs.push("Hết hạn " + m.expiry);
    if (!fr && (m.total || 0) > 0 && left >= 1 && left <= 3) rs.push("Còn " + left + " buổi");
    return rs;
  }
  function grpOf(m) { if (careOf(m).length) return 0; var s9 = statusOf(m); return !s9.expired && !s9.noLeft ? 1 : 2; }
  var GRP = ["Cần liên hệ", "Đang tập", "Đã ngừng"];
''')

between('  SHARED.careList = function () {', '  SHARED.attendCount', '''  SHARED.careList = function () {
    var rows = [];
    members.forEach(function (m) {
      var rs = careOf(m), e = parseDate(m.expiry);
      if (!rs.length) return;
      var now9 = startOfToday(), sh = [], bad9 = false, left9 = (m.total || 0) - (m.used || 0);
      if (e) {
        var dd9 = Math.round((e - now9) / 86400000);
        if (dd9 < 0) { sh.push("Quá hạn " + (-dd9) + " ngày"); bad9 = true; }
        else if (dd9 <= 7) sh.push(dd9 === 0 ? "Hết hạn hôm nay" : "Hết hạn sau " + dd9 + " ngày");
      }
      if (!isFreeM(m) && (m.total || 0) > 0 && left9 >= 1 && left9 <= 3) sh.push("Còn " + left9 + " buổi");
      rows.push({ id: m.id, name: m.name, phone: m.phone || "", pack: m.pack || "", reason: rs.join(" · "), short: sh.join(" · "), bad: bad9, e: e ? +e : 9e15 });
    });
    rows.sort(function (a, b) { return a.e - b.e; });
    return rows;
  };
''')

swap('''    var nameCnt = {};
    if (f === "dupName") {
      members.forEach(function (m) { var k = fold(m.name); nameCnt[k] = (nameCnt[k] || 0) + 1; });
    }
''', '''    var nameCnt = {}, cnt = { all: 0, care: 0, act: 0, soon: 0, noLeft: 0, expired: 0, dupName: 0 }, gOf = {};
    members.forEach(function (m) { var k = fold(m.name); nameCnt[k] = (nameCnt[k] || 0) + 1; });
''')
swap('''      var s = statusOf(m);
      if (f === "act") return !s.expired && !s.noLeft;''', '''      var s = statusOf(m), g9 = grpOf(m);
      gOf[m.id] = g9;
      cnt.all++; if (g9 === 0) cnt.care++; if (!s.expired && !s.noLeft) cnt.act++; if (s.soon) cnt.soon++;
      if (s.noLeft) cnt.noLeft++; if (s.expired) cnt.expired++; if (nameCnt[fold(m.name)] > 1) cnt.dupName++;
      if (f === "care") return g9 === 0;
      if (f === "act") return !s.expired && !s.noLeft;''')
swap('''      return (lastBuy(b) - lastBuy(a)) || (b.stt - a.stt);
    });
    lastList = list;
''', '''      if (f === "all" && gOf[a.id] !== gOf[b.id]) return gOf[a.id] - gOf[b.id];
      return (lastBuy(b) - lastBuy(a)) || (b.stt - a.stt);
    });
    lastList = list;
    var gCnt = [0, 0, 0];
    list.forEach(function (m) { gCnt[gOf[m.id]]++; });
    $("fltChips").querySelectorAll("button[data-f]").forEach(function (b9) { var c9 = b9.querySelector(".cnt"); if (c9) c9.textContent = cnt[b9.dataset.f]; });
''')
swap('''    var html = "";
    slice.forEach(function (m) {
      var s = statusOf(m);
      var tagE = s.expired ? '<span class="tag bad">Hết hạn</span>' : (s.soon ? '<span class="tag warn">Sắp hết hạn</span>' : "");
      var tagL = s.noLeft ? '<span class="tag bad">Hết buổi</span>' : "";''', '''    var html = "", lastG = -1;
    slice.forEach(function (m) {
      var s = statusOf(m);
      if (f === "all" && gOf[m.id] !== lastG) { lastG = gOf[m.id]; html += '<tr class="grp"><td colspan="5">' + GRP[lastG] + " · " + gCnt[lastG] + "</td></tr>"; }
      var dOver = s.expired ? Math.round((startOfToday() - parseDate(m.expiry)) / 86400000) : 0;
      var tagE = s.expired ? (dOver <= 3 ? '<span class="tag bad">Quá hạn ' + dOver + " ngày</span>" : '<span class="tag mute">Hết hạn</span>') : (s.soon ? '<span class="tag warn">Sắp hết hạn</span>' : "");
      var tagL = s.noLeft ? (m.left < 0 ? '<span class="tag bad">Nợ ' + (-m.left) + " buổi</span>" : '<span class="tag mute">Hết buổi</span>') : "";''')
between('''      var line = [m.phone, m.pack ? "Gói " + m.pack : ""]''', '''    if (!slice.length) html = ''', '''      var line = [m.phone, m.pack].filter(Boolean).join(" · ");
      var pct = m.total > 0 ? Math.max(0, Math.min(100, Math.round(m.left / m.total * 100))) : 0;
      var few = !isFreeM(m) && m.left >= 1 && m.left <= 3;
      var eD = parseDate(m.expiry), dd9 = eD ? Math.round((eD - startOfToday()) / 86400000) : null;
      var exShort = eD ? (m.expiry || "").slice(0, eD.getFullYear() === new Date().getFullYear() ? 5 : 10) : "";
      var chip = "";
      if (s.expired) chip = dOver <= 3 ? '<span class="tag bad">Quá hạn ' + dOver + " ngày</span>" : '<span class="tag mute">Hết hạn ' + esc(exShort) + "</span>";
      else if (!isFreeM(m) && m.left < 0) chip = '<span class="tag bad">Nợ ' + (-m.left) + " buổi</span>";
      else if (s.noLeft) chip = '<span class="tag mute">Hết buổi</span>';
      else if (dd9 !== null && dd9 <= 7) chip = '<span class="tag warn">' + (dd9 === 0 ? "Hết hạn hôm nay" : "Hết hạn sau " + dd9 + " ngày") + "</span>";
      else if (few) chip = '<span class="tag warn">Còn ' + m.left + " buổi</span>";
      html += '<tr class="mrow" data-id="' + esc(m.id) + '"><td class="who"><div class="nm">' + esc(m.name) + (isPT(m) ? ' <span class="tag good">PT</span>' : "") + "</div>" +
        (line ? '<div class="sm-t">' + esc(line) + "</div>" : "") + "</td>" +
        '<td class="exp"' + (m.expiry ? ' title="Hết hạn ' + esc(m.expiry) + '"' : "") + ">" + (chip || esc(m.expiry || "–")) + "</td>" +
        (isFreeM(m) ? '<td class="ses"><span class="tag mute">Gói tự do</span></td>'
          : '<td class="ses"><span class="t"><b>' + esc(m.left < 0 ? 0 : m.left) + "</b><span>/" + esc(m.total) + '</span></span><span class="bar' + (few ? " w" : "") + '"><i style="width:' + pct + '%"></i></span></td>') +
        '<td class="num used">' + esc(m.used) + "</td>" +
        '<td class="act"><button type="button" class="go" aria-label="Xem hồ sơ"><svg aria-hidden="true" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"/></svg></button></td></tr>';
    });
''')

# hồ sơ: nút chính Gia hạn / Bán gói
swap('''<span class="spacer"></span><button type="button" id="mdEdit" class="primary">Sửa hồ sơ</button></div>' +''',
     '''<span class="spacer"></span><button type="button" id="mdEdit">Sửa hồ sơ</button><button type="button" id="mdSell" class="primary">Gia hạn / Bán gói</button></div>' +''')
swap('''    $("mdEdit").onclick = function () { editDlg(id); };''',
     '''    $("mdEdit").onclick = function () { editDlg(id); };
    $("mdSell").onclick = function () { if (SHARED.pkDlg) SHARED.pkDlg({ buyer: m.name, phone: m.phone }); };''')
swap('''(fr ? "Không giới hạn" : esc(m.left)) + '</div><div class="l">Buổi còn</div>''',
     '''(fr ? "Không giới hạn" : (m.left < 0 ? "Nợ " + (-m.left) : esc(m.left))) + '</div><div class="l">Buổi còn</div>''')

# tên gói chọn từ danh sách
swap('''inp("Loại gói tập", "pack", "VD: Basic, PT, 15") +''',
     '''(function () {
        var pc = {}, names = [];
        members.forEach(function (x) { var p = t(x.pack); if (p) pc[p] = (pc[p] || 0) + 1; });
        (SHARED.items ? SHARED.items() : []).forEach(function (i) { if (i.stock == null && t(i.name) && !pc[t(i.name)]) pc[t(i.name)] = 0; });
        names = Object.keys(pc).sort(function (a, b) { return pc[b] - pc[a]; });
        return '<label>Loại gói tập<input id="f_pack" value="' + esc(v.pack) + '" list="dlPackM" placeholder="Chọn trong danh sách"><datalist id="dlPackM">' +
          names.map(function (p) { return '<option value="' + esc(p) + '">'; }).join("") + "</datalist></label>";
      })() +''')

# ---------------------------------------------------------------- JS chung (cuối)
TAIL = r'''/* ===== UI v2: trợ năng và thao tác chung ===== */
(function () {
  try {
    $("toast").setAttribute("role", "status"); $("toast").setAttribute("aria-live", "polite");
    $("dlg").setAttribute("role", "dialog"); $("dlg").setAttribute("aria-modal", "true");
  } catch (e) {}
  /* tiêu đề khối gập: bấm được bằng bàn phím */
  function syncFold() {
    document.querySelectorAll(".box.fold > .thead").forEach(function (h) {
      h.setAttribute("role", "button"); h.setAttribute("tabindex", "0");
      h.setAttribute("aria-expanded", h.parentNode.classList.contains("closed") ? "false" : "true");
    });
  }
  syncFold();
  document.addEventListener("click", function (e) { if (e.target.closest && e.target.closest(".box.fold > .thead")) syncFold(); });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Enter" && e.key !== " ") return;
    var h = e.target.closest ? e.target.closest(".box.fold > .thead") : null;
    if (!h || e.target !== h) return;
    e.preventDefault(); h.click();
  });
  /* menu Thêm trên điện thoại: Tải dữ liệu, Giao diện */
  var sheet = $("moreSheet");
  if (sheet) sheet.addEventListener("click", function (e) {
    var b = e.target.closest("button[data-do]"); if (!b) return;
    sheet.hidden = true;
    var t9 = $(b.dataset.do); if (t9) t9.click();
  });
  /* Thanh bên: nút Tải dữ liệu hiện tuổi bản sao lưu */
  var dh = $("dlHub"), dhl = dh ? dh.querySelector(".lb") : null;
  function bakLabel() {
    if (!dhl) return;
    var last = 0; try { last = +localStorage.getItem("pt_lastbak_v1") || 0; } catch (e) {}
    var d = last ? Math.floor((Date.now() - last) / 86400000) : null;
    var tx = "Sao lưu · " + (d == null ? "chưa có" : d === 0 ? "hôm nay" : d + " ngày trước");
    if (dhl.textContent !== tx) dhl.textContent = tx;
    dh.classList.toggle("bkwarn", d == null || d >= 7);
  }
  bakLabel(); setInterval(bakLabel, 5000);
  /* Xóa dữ liệu ngày: xuống cuối tab Hoạt động */
  var wipe = $("hdWipe"), hd = $("tab-hd");
  if (wipe && hd) { var dz = document.createElement("div"); dz.className = "dangerzone"; dz.appendChild(wipe); hd.appendChild(dz); }
  /* Hội viên: nút Thêm (Excel, Nhập file) trên điện thoại */
  var km = $("khMore");
  if (km) km.addEventListener("click", function () { var tb = km.parentNode; tb.classList.toggle("open"); km.setAttribute("aria-expanded", tb.classList.contains("open") ? "true" : "false"); });
  /* Hoạt động: nút ⋯, chip nhảy mục, dòng Cần liên hệ */
  var hm = $("hdMore");
  if (hm) hm.addEventListener("click", function () { var hh = hm.parentNode; hh.classList.toggle("open"); hm.setAttribute("aria-expanded", hh.classList.contains("open") ? "true" : "false"); });
  var thd = $("tab-hd");
  if (thd) thd.addEventListener("click", function (e) {
    var j = e.target.closest(".hdjump button[data-go]");
    if (j) { var el9 = $(j.dataset.go); if (el9) el9.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" }); return; }
    if (e.target.closest("#hdCare")) { showTab("kh"); var c8 = document.querySelector('#fltChips button[data-f="care"]'); if (c8) c8.click(); window.scrollTo(0, 0); }
  });
  function hdrH() { var sd = document.querySelector(".side"); document.documentElement.style.setProperty("--hdrH", (innerWidth < 900 && sd ? sd.offsetHeight : 0) + "px"); }
  hdrH(); addEventListener("resize", hdrH);
  /* Phiếu lương gập: nhớ người đang mở khi danh sách vẽ lại */
  var pl = $("payList"), openSlip = {};
  if (pl) {
    pl.addEventListener("click", function (e) {
      var h9 = e.target.closest(".slipc > .thead"); if (!h9 || e.target.closest("button,select,input,a")) return;
      var b9 = h9.parentNode; setTimeout(function () { openSlip[b9.dataset.sid] = !b9.classList.contains("closed"); }, 0);
    });
    new MutationObserver(function () {
      pl.querySelectorAll(".slipc[data-sid]").forEach(function (b9) { if (openSlip[b9.dataset.sid]) b9.classList.remove("closed"); });
      syncFold();
    }).observe(pl, { childList: true });
  }
  /* Chuyển tab: mờ dần nhẹ */
  var _st = showTab;
  showTab = function (name) {
    _st(name);
    var sec = $("tab-" + name); if (!sec) return;
    sec.classList.remove("tabin"); void sec.offsetWidth; sec.classList.add("tabin");
  };
  /* tên cho ô chọn chưa có nhãn (trình đọc màn hình) */
  [["hdDate", "Ngày xem"], ["tflt", "Lọc khoản thu"], ["nvRange", "Khoảng thời gian"], ["nvFrom", "Từ ngày"], ["nvTo", "Đến ngày"], ["nvWho", "Lọc theo nhân viên"], ["wcat", "Lọc theo danh mục"], ["pgSize", "Số dòng mỗi trang"]].forEach(function (a9) {
    var e9 = $(a9[0]); if (e9 && !e9.getAttribute("aria-label")) e9.setAttribute("aria-label", a9[1]);
  });
  /* Chọn tháng lương: ‹ Tháng 12/2026 › */
  var pm = $("payM");
  if (pm) {
    var wrap = document.createElement("span"); wrap.className = "mstep";
    wrap.innerHTML = '<button type="button" aria-label="Tháng trước">‹</button><label class="mlab"><span></span></label><button type="button" aria-label="Tháng sau">›</button>';
    pm.parentNode.insertBefore(wrap, pm);
    var lab = wrap.querySelector(".mlab"), txt = lab.querySelector("span");
    pm.setAttribute("aria-label", "Tháng tính lương");
    lab.appendChild(pm);
    var upd = function () { var m = /^(\d{4})-(\d{2})$/.exec(pm.value || ""); txt.textContent = m ? "Tháng " + (+m[2]) + "/" + m[1] : "Chọn tháng"; };
    var step = function (d) {
      var m = /^(\d{4})-(\d{2})$/.exec(pm.value || ""), dt = m ? new Date(+m[1], +m[2] - 1 + d, 1) : new Date();
      pm.value = dt.getFullYear() + "-" + pad(dt.getMonth() + 1);
      pm.dispatchEvent(new Event("input", { bubbles: true })); pm.dispatchEvent(new Event("change", { bubbles: true }));
      upd();
    };
    var bs = wrap.querySelectorAll("button");
    bs[0].addEventListener("click", function () { step(-1); });
    bs[1].addEventListener("click", function () { step(1); });
    pm.addEventListener("change", upd); pm.addEventListener("input", upd);
    lab.addEventListener("click", function () { try { if (pm.showPicker) pm.showPicker(); } catch (e) {} });
    var oNV = SHARED.refreshNV; SHARED.refreshNV = function () { if (oNV) oNV.apply(this, arguments); upd(); };
    upd(); setTimeout(upd, 400); setTimeout(upd, 1500);
  }
})();

'''
swap("/* Mở tab dùng gần nhất */", TAIL + "/* Mở tab dùng gần nhất */")

# ---- "Báo cáo ngày" đổi tên thành "Báo cáo hoạt động" cho trùng tên tab
swap("<span>Báo cáo ngày · ' + esc(dow", "<span>Báo cáo hoạt động · ' + esc(dow")
swap("<title>B\\u00e1o c\\u00e1o ng\\u00e0y ' + esc(d)", "<title>Báo cáo hoạt động ' + esc(d)")
swap('filename: "bao-cao-ngay-" + d', 'filename: "bao-cao-hoat-dong-" + d')

# ---- Nhân viên: chọn khoảng ngày bằng nút gạt như tab Tổng quan
between('    <h1>Nhân viên</h1>\n', '      <select id="nvRange">',
        '    <div class="nvtop" id="nvTop"><h1>Nhân viên</h1><span class="spacer"></span>\n'
        '      <div id="nvSeg" role="group" aria-label="Khoảng thời gian">\n'
        '        <button type="button" data-p="w" aria-pressed="false">Tuần này</button>\n'
        '        <button type="button" data-p="m" aria-pressed="true">Tháng này</button>\n'
        '        <button type="button" data-p="30" aria-pressed="false">30 ngày</button>\n'
        '        <button type="button" data-p="c" aria-pressed="false">Tùy chọn</button>\n'
        '      </div>\n'
        '    </div>\n'
        '    <div class="tb nvdates" id="nvDates" hidden>\n')
swap('      <select id="nvRange">', '      <select id="nvRange" hidden aria-hidden="true" tabindex="-1">')
swap("/* Mở tab dùng gần nhất */", """/* Nhân viên: nút gạt khoảng ngày (cùng kiểu với Tổng quan) điều khiển ô chọn cũ đang ẩn */
(function () {
  var seg = document.getElementById("nvSeg"), sel = document.getElementById("nvRange"), dts = document.getElementById("nvDates"), top = document.getElementById("nvTop"), add = document.getElementById("addNV");
  if (!seg || !sel || !dts) return;
  if (top && add) top.appendChild(add);
  function sync() {
    var v = sel.value;
    [].forEach.call(seg.querySelectorAll("button"), function (b) { b.setAttribute("aria-pressed", b.dataset.p === v || (b.dataset.p === "c" && (v === "pw" || v === "pm")) ? "true" : "false"); });
    dts.hidden = !(v === "c" || v === "pw" || v === "pm");
  }
  seg.addEventListener("click", function (e) {
    var b = e.target.closest("button[data-p]"); if (!b) return;
    sel.value = b.dataset.p; sel.dispatchEvent(new Event("change", { bubbles: true })); sync();
  });
  ["nvFrom", "nvTo"].forEach(function (id) { var el = document.getElementById(id); if (el) el.addEventListener("change", function () { setTimeout(sync, 0); }); });
  sel.addEventListener("change", function () { setTimeout(sync, 0); });
  var o9 = SHARED.refreshNV; SHARED.refreshNV = function () { if (o9) o9.apply(this, arguments); sync(); };
  sync(); setTimeout(sync, 400);
})();

/* Mở tab dùng gần nhất */""")

# ---- Đồng bộ giữa các tab: hàng tiêu đề (tên tab bên trái, nút chính bên phải), ô tìm có kính lúp
between('    <h1>Lịch sử</h1>\n', '    <div class="tb">\n      <div class="daynav">\n        <button id="lsPrev"',
        '    <div class="pghead"><h1>Lịch sử</h1></div>\n')
between('    <h1>Thu – Chi</h1>\n', '    <div class="tb">\n      <div class="daynav">\n        <button id="tcPrev"',
        '    <div class="pghead"><h1>Thu – Chi</h1><span class="spacer"></span><span class="pgacts" id="tcActs"></span></div>\n')
between('    <h1>Kho hàng</h1>\n', '    <div class="note" id="storeWarn2"',
        '    <div class="pghead"><h1>Kho hàng</h1><span class="spacer"></span><button id="addW" class="primary">+ Thêm sản phẩm</button></div>\n')
swap('      <span class="spacer"></span>\n      <button id="addW" class="primary">+ Thêm sản phẩm</button>\n    </div>\n    <div class="chips" id="wstChips">',
     '    </div>\n    <div class="chips" id="wstChips">')
swap('<input type="search" id="tq" placeholder', '<input type="search" id="tq" class="qbig" placeholder')
swap('<input type="search" id="cq" placeholder', '<input type="search" id="cq" class="qbig" placeholder')
swap("/* Mở tab dùng gần nhất */", """/* Thu – Chi: nút thêm nằm trên hàng tiêu đề như các tab khác, đổi theo đang xem Thu hay Chi */
(function () {
  var acts = document.getElementById("tcActs"), thu = document.getElementById("tcThu"), chi = document.getElementById("tcChi");
  if (!acts || !thu || !chi) return;
  var bt = ["addGd", "addPk"].map(function (id) { return document.getElementById(id); }).filter(Boolean);
  var bc = [document.getElementById("addC")].filter(Boolean);
  bt.concat(bc).forEach(function (b) { acts.appendChild(b); });
  function sync() { bt.forEach(function (b) { b.hidden = thu.hidden; }); bc.forEach(function (b) { b.hidden = chi.hidden; }); }
  if (window.MutationObserver) { var mo = new MutationObserver(sync); mo.observe(thu, { attributes: true, attributeFilter: ["hidden"] }); mo.observe(chi, { attributes: true, attributeFilter: ["hidden"] }); }
  sync();
})();

/* Mở tab dùng gần nhất */""")

# ---- Thu – Chi: lọc khoản thu bằng chip như Hội viên, Kho hàng (ô chọn cũ giữ lại, ẩn đi)
swap('        <select id="tflt">\n', '        <select id="tflt" hidden>\n')
swap("/* Mở tab dùng gần nhất */", """/* Thu – Chi: chip lọc khoản thu */
(function () {
  var sel = document.getElementById("tflt"); if (!sel) return;
  var tb = sel.closest(".tb"); if (!tb) return;
  var c = document.createElement("div"); c.className = "chips"; c.id = "tfltChips";
  c.innerHTML = '<button type="button" data-f="all" class="on">Tất cả</button><button type="button" data-f="debt">Còn nợ</button>';
  tb.parentNode.insertBefore(c, tb.nextSibling);
  c.addEventListener("click", function (e) {
    var b = e.target.closest("button[data-f]"); if (!b) return;
    sel.value = b.dataset.f;
    c.querySelectorAll("button").forEach(function (x) { x.classList.toggle("on", x === b); });
    sel.dispatchEvent(new Event("change"));
  });
})();

/* Mở tab dùng gần nhất */""")

# ---- Kho hàng: phân trang như Hội viên
swap('    <div class="meta" id="wMeta"></div>\n',
     '    <div class="pager">\n      <button id="wPrev" class="sm">‹ Trước</button>\n      <span id="wInfo"></span>\n      <button id="wNext" class="sm">Sau ›</button>\n'
     '      <span class="spacer"></span>\n      <label class="ok" for="wSize">Số dòng / trang</label>\n'
     '      <select id="wSize" aria-label="Số dòng mỗi trang"><option>20</option><option>50</option><option>100</option><option value="0">Tất cả</option></select>\n    </div>\n'
     '    <div class="meta" id="wMeta"></div>\n')
swap('    var html = "";\n    list.forEach(function (i) {\n      var tag = !tracked(i)',
     '    var html = "";\n    var wSz = renderK.size || 20, wPages = Math.max(1, Math.ceil(list.length / wSz));\n'
     '    renderK.page = Math.min(Math.max(1, renderK.page || 1), wPages);\n'
     '    $("wInfo").textContent = "Trang " + renderK.page + " / " + wPages;\n'
     '    $("wPrev").disabled = renderK.page <= 1; $("wNext").disabled = renderK.page >= wPages;\n'
     '    list.slice((renderK.page - 1) * wSz, renderK.page * wSz).forEach(function (i) {\n      var tag = !tracked(i)')
swap('  $("wq").addEventListener("input", renderK);\n  $("wcat").addEventListener("change", renderK);\n  $("wst").addEventListener("change", renderK);\n',
     '  $("wq").addEventListener("input", function () { renderK.page = 1; renderK(); });\n'
     '  $("wcat").addEventListener("change", function () { renderK.page = 1; renderK(); });\n'
     '  $("wst").addEventListener("change", function () { renderK.page = 1; renderK(); });\n'
     '  $("wPrev").addEventListener("click", function () { renderK.page = (renderK.page || 1) - 1; renderK(); });\n'
     '  $("wNext").addEventListener("click", function () { renderK.page = (renderK.page || 1) + 1; renderK(); });\n'
     '  $("wSize").addEventListener("change", function () { renderK.size = +this.value || Infinity; renderK.page = 1; renderK(); });\n')

# ---- Sửa lỗi mức cao sau critique (impeccable + web-design-guidelines)
import re as _re2
# Kho hàng: chân trang đúng với phân trang
swap('"Hiển thị " + list.length + " / " + items.length + " sản phẩm · Hết hàng "',
     '(list.length ? "Hiển thị " + ((renderK.page - 1) * wSz + 1) + "–" + Math.min(list.length, renderK.page * wSz) + " trong " + list.length : "Hiển thị 0") + '
     '(list.length < items.length ? " (lọc từ " + items.length + ")" : "") + " sản phẩm · Hết hàng "')
# Thông báo chỉ đúng tên nút tải mẫu
swap('tải file mẫu ở nút ⬇ Tải dữ liệu', 'tải file mẫu ở nút \\"Mẫu nhập\\"')
swap('Tải file mẫu ở nút "Tải mẫu nhập"', 'Tải file mẫu ở nút "Mẫu nhập"')
# Báo lỗi ngay cạnh ô nhập
swap('var toastTimer = null;\n', '''function fieldErr(el, msg) {
  if (!el) { toast(msg); return; }
  var old = el.parentNode.querySelector(".ferr"); if (old) old.remove();
  var s = document.createElement("small"); s.className = "ferr"; s.setAttribute("role", "alert"); s.textContent = msg;
  el.classList.add("inv"); el.setAttribute("aria-invalid", "true");
  el.parentNode.insertBefore(s, el.nextSibling);
  el.addEventListener("input", function h() { el.classList.remove("inv"); el.removeAttribute("aria-invalid"); s.remove(); el.removeEventListener("input", h); });
  el.focus();
}
var toastTimer = null;
''')
s, _n = _re2.subn(r'if \(!name\) \{ \$\("(\w+)"\)\.focus\(\); return; \}', r'if (!name) { fieldErr($("\1"), "Chưa nhập tên"); return; }', s)
assert _n == 7, _n
swap('if (!amt) { toast("Chưa nhập số tiền"); return; }', 'if (!amt) { fieldErr($("dn_amt"), "Chưa nhập số tiền"); return; }', 2)
swap('{ toast("Chưa điền người mua"); $("g_buyer").focus(); return; }', '{ fieldErr($("g_buyer"), "Chưa điền người mua"); return; }')
# Hộp thoại: đưa focus vào, giữ Tab bên trong, trả focus khi đóng
swap('function openDlg(html, onCancel) { $("dlg").innerHTML = html; $("ov").hidden = false; dlgCancel = onCancel || null; }\n'
     'function closeDlg() { $("ov").hidden = true; $("dlg").innerHTML = ""; dlgCancel = null; }\n',
     '''var dlgPrev = null;
function openDlg(html, onCancel) {
  var d = $("dlg");
  if ($("ov").hidden) dlgPrev = document.activeElement;
  d.innerHTML = html; $("ov").hidden = false; dlgCancel = onCancel || null;
  d.setAttribute("tabindex", "-1");
  var h = d.querySelector("h2"); if (h) { h.id = "dlgTitle"; d.setAttribute("aria-labelledby", "dlgTitle"); }
  setTimeout(function () { if (!$("ov").hidden && !d.contains(document.activeElement)) d.focus(); }, 0);
}
function closeDlg() {
  $("ov").hidden = true; $("dlg").innerHTML = ""; dlgCancel = null;
  var p = dlgPrev; dlgPrev = null;
  if (p && p.focus && document.contains(p)) { try { p.focus({ preventScroll: true }); } catch (e) {} }
}
document.addEventListener("keydown", function (e) {
  if (e.key !== "Tab" || $("ov").hidden) return;
  var d = $("dlg"), f = [].filter.call(d.querySelectorAll("button,input,select,textarea,a[href],[tabindex]:not([tabindex='-1'])"), function (x) { return !x.disabled && x.offsetParent !== null; });
  if (!f.length) { e.preventDefault(); d.focus(); return; }
  var a = document.activeElement, first = f[0], last = f[f.length - 1];
  if (!d.contains(a) || a === d) { e.preventDefault(); (e.shiftKey ? last : first).focus(); }
  else if (e.shiftKey && a === first) { e.preventDefault(); last.focus(); }
  else if (!e.shiftKey && a === last) { e.preventDefault(); first.focus(); }
});
''')
# Hộp gợi ý: chọn bằng phím mũi tên + Enter
swap('sugBox.addEventListener("mousedown", function (e) { e.preventDefault(); });\n',
     '''sugBox.addEventListener("mousedown", function (e) { e.preventDefault(); });
sugBox.setAttribute("role", "listbox");
document.addEventListener("keydown", function (e) {
  if (!sugCtx || sugBox.hidden || e.target !== sugCtx.input) return;
  var bs = [].slice.call(sugBox.querySelectorAll("button")); if (!bs.length) return;
  var cur = sugBox.querySelector("button.kb"), i = bs.indexOf(cur);
  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    e.preventDefault();
    i = e.key === "ArrowDown" ? (i + 1) % bs.length : (i <= 0 ? bs.length - 1 : i - 1);
    if (cur) { cur.classList.remove("kb"); cur.removeAttribute("id"); cur.removeAttribute("aria-selected"); }
    bs[i].classList.add("kb"); bs[i].id = "sugOpt"; bs[i].setAttribute("role", "option"); bs[i].setAttribute("aria-selected", "true");
    sugCtx.input.setAttribute("aria-activedescendant", "sugOpt");
    bs[i].scrollIntoView({ block: "nearest" });
  } else if (e.key === "Enter" && cur) {
    e.preventDefault(); e.stopPropagation(); sugCtx.input.removeAttribute("aria-activedescendant"); cur.click();
  }
}, true);
''')
# Dòng ngày chấm công: mở/đóng bằng bàn phím
swap('\'<tr class="ccday" data-ccday="\' + esc(g.k) + \'"><td class="dt">', '\'<tr class="ccday" tabindex="0" aria-expanded="\' + open + \'" data-ccday="\' + esc(g.k) + \'"><td class="dt">')
swap("/* Mở tab dùng gần nhất */", """/* Chấm công: Enter / Space mở, đóng dòng ngày */
(function () {
  var tb = document.getElementById("tbCC2"); if (!tb) return;
  tb.addEventListener("keydown", function (e) {
    if ((e.key !== "Enter" && e.key !== " ") || !e.target.matches || !e.target.matches("tr[data-ccday]")) return;
    e.preventDefault();
    var k = e.target.dataset.ccday; e.target.click();
    setTimeout(function () { [].some.call(tb.querySelectorAll("tr[data-ccday]"), function (r) { if (r.dataset.ccday === k) { r.focus(); return true; } }); }, 0);
  });
})();

/* Trạng thái lưu: bấm vào để mở phần tải dữ liệu / sao lưu; bảng hẹp tự xuống dòng trên điện thoại */
(function () {
  var st = document.getElementById("svStat"), hub = document.getElementById("dlHub");
  if (st && hub) {
    st.setAttribute("role", "button"); st.setAttribute("tabindex", "0"); st.classList.add("stbtn");
    st.addEventListener("click", function () { hub.click(); });
    st.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); hub.click(); } });
  }
  ["bcPay", "tbIMP", "tbCC2"].forEach(function (id) { var b = document.getElementById(id), t = b && b.closest("table"); if (t) t.classList.add("wrapm"); });
})();

/* Mở tab dùng gần nhất */""")

# ---- Sửa lỗi mức vừa sau critique
# Số hàng hết khớp với Kho hàng; một tên gọi cho tiền đã thu
swap('<span>Hàng đã hết</span><b>\' + (out9 + neg9) + " mặt hàng</b></button>"',
     '<span>Hết hàng</span><b>\' + out9 + " mặt hàng" + (neg9 ? " · âm kho " + neg9 : "") + "</b></button>"')
swap('mTile("Thực thu"', 'mTile("Thu thực"')
swap('card("Còn lại (thu thực − chi)"', 'card("Còn lại"')
# Nút xuất phiếu lương chỉ nổi bật khi đã có người khai lương
swap('    var rows = payData(mk), html = "";\n    rows.forEach(function (r) {\n      var R = rowsOf(r);',
     '    var rows = payData(mk), html = "";\n    (function () { var pa = $("payAll"); if (pa) pa.classList.toggle("primary", rows.some(function (r) { return r.rate || r.msal; })); })();\n'
     '    rows.forEach(function (r) {\n      var R = rowsOf(r);')
# Kho hàng: hàng có tồn kho lên trước, gói tập xuống sau
swap('}).sort(function (a, b) { return a.stt - b.stt; });\n    var html = "";\n    var wSz = renderK.size',
     '}).sort(function (a, b) { return ((tracked(b) ? 1 : 0) - (tracked(a) ? 1 : 0)) || (a.stt - b.stt); });\n    var html = "";\n    var wSz = renderK.size')
# Tab phụ trên điện thoại: ô "Thêm" hiện tên tab đang mở
swap('    more.classList.toggle("on", !!EXTRA[cur]);\n',
     '    more.classList.toggle("on", !!EXTRA[cur]);\n'
     '    (function () { var lb = more.querySelector(".lb"), nm = { ls: "Lịch sử", nv: "Nhân viên", wh: "Kho hàng" }[cur]; if (lb) lb.textContent = nm || "Thêm"; more.setAttribute("aria-label", nm ? nm + " · mở danh sách tab khác" : "Thêm tab khác"); })();\n')
# Hộp thoại: Esc / bấm nền khi đang nhập dở thì hỏi lại; Enter để lưu
swap('$("ov").addEventListener("mousedown", function (e) { if (e.target === $("ov")) cancelDlg(); });\n'
     'document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !$("ov").hidden) cancelDlg(); });\n',
     '''var dlgDirty = false, dlgWarnAt = 0;
function softCancel() {
  if (dlgDirty && Date.now() - dlgWarnAt > 4000) { dlgWarnAt = Date.now(); toast("Đang nhập dở — bấm lần nữa để đóng và bỏ phần đã nhập"); return; }
  cancelDlg();
}
$("dlg").addEventListener("input", function () { dlgDirty = true; });
$("ov").addEventListener("mousedown", function (e) { if (e.target === $("ov")) softCancel(); });
document.addEventListener("keydown", function (e) {
  if ($("ov").hidden) return;
  if (e.key === "Escape") { softCancel(); return; }
  if (e.key === "Enter" && !e.defaultPrevented && !e.isComposing && e.target.tagName === "INPUT" && $("dlg").contains(e.target) &&
      !/^(checkbox|radio|file|button)$/.test(e.target.type) && (typeof sugBox === "undefined" || sugBox.hidden)) {
    var pb = $("dlg").querySelector("button.primary"); if (pb && !pb.disabled) { e.preventDefault(); pb.click(); }
  }
});
''')
swap('  d.innerHTML = html; $("ov").hidden = false; dlgCancel = onCancel || null;\n',
     '  d.innerHTML = html; $("ov").hidden = false; dlgCancel = onCancel || null; dlgDirty = false; dlgWarnAt = 0;\n')
swap("/* Mở tab dùng gần nhất */", """/* Ô nhập sinh động chưa có nhãn: lấy nhãn từ chữ gợi ý; đúng bàn phím cho SĐT, email */
document.addEventListener("focusin", function (e) {
  var el = e.target; if (!el || !/^(INPUT|SELECT|TEXTAREA)$/.test(el.tagName)) return;
  if (/phone/i.test(el.id) && !el.getAttribute("inputmode")) { el.setAttribute("inputmode", "tel"); el.setAttribute("autocomplete", "off"); }
  if (/email/i.test(el.id) && !el.getAttribute("inputmode")) { el.setAttribute("inputmode", "email"); el.setAttribute("spellcheck", "false"); el.setAttribute("autocapitalize", "off"); }
  if (el.getAttribute("aria-label") || el.getAttribute("aria-labelledby") || el.closest("label") || (el.id && document.querySelector('label[for="' + el.id + '"]'))) return;
  var lb = (el.getAttribute("placeholder") || el.title || "").replace(/^\\+\\s*/, "");
  if (!lb && (el.type === "checkbox" || el.type === "radio")) { var row = el.closest("tr,.trow,li,div"); lb = row ? "Chọn " + (row.textContent || "").replace(/\\s+/g, " ").trim().slice(0, 60) : ""; }
  if (!lb && el.tagName === "SELECT" && el.options.length) lb = el.options[0].textContent;
  if (!lb && el.type === "time") lb = "Giờ";
  if (lb) el.setAttribute("aria-label", lb);
});

/* Màu thanh trình duyệt theo giao diện đang chọn; cảnh báo khi đóng tab lúc còn thay đổi chưa lưu */
(function () {
  var root = document.documentElement, metas = document.querySelectorAll('meta[name="theme-color"]');
  var orig = [].map.call(metas, function (m) { return m.getAttribute("content"); });
  function sync() {
    var t = root.getAttribute("data-theme");
    [].forEach.call(metas, function (m, i) { m.setAttribute("content", t === "dark" ? "#0f0e0e" : t === "light" ? "#f4f3f1" : orig[i]); });
  }
  if (window.MutationObserver) new MutationObserver(sync).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  sync();
  window.addEventListener("beforeunload", function (e) {
    if (typeof SHARED !== "undefined" && SHARED.hasPending && SHARED.hasPending()) { e.preventDefault(); e.returnValue = ""; }
  });
})();

/* Mở tab dùng gần nhất */""")

# ---- Hoàn tác khi xóa học viên khỏi lớp, buổi PT, lượt tự do: trả lại đúng lượt điểm danh cũ
swap('    return m ? { left: m.left, name: m.name, free: !!e.nod } : null;\n  };\n',
     '''    return m ? { left: m.left, name: m.name, free: !!e.nod, e: e } : null;
  };
  /* Đặt lại đúng lượt điểm danh vừa gỡ (dùng cho Hoàn tác): trừ lại buổi nếu lượt đó có trừ */
  SHARED.reattend = function (e) {
    if (!e || !e.id) return null;
    for (var i = 0; i < log.length; i++) if (log[i].id === e.id) return null;
    var m = find(e.mid); if (!m) return null;
    if (!e.nod) { m.left -= 1; m.used += 1; }
    log.push(e);
    save(); render();
    return { lid: e.id, left: m.left, name: m.name, free: !!e.nod };
  };
''')
swap('''    if (s && s.lid) {
      var res = SHARED.unattend(s.lid);
      if (res) toast(res.free ? "Đã bỏ điểm danh · " + res.name : "Đã hoàn lại 1 buổi · " + res.name + " còn " + res.left);
    }
    r.classes[ci].students.splice(j, 1);
    saveR(); renderCls(); renderPay();
  }
''', '''    if (!s) return;
    var res = s.lid ? SHARED.unattend(s.lid) : null;
    var d0 = day(), cname = r.classes[ci].name, keep = JSON.parse(JSON.stringify(s));
    r.classes[ci].students.splice(j, 1);
    saveR(); renderCls(); renderPay();
    toast(res ? (res.free ? "Đã bỏ điểm danh · " + res.name : "Đã hoàn lại 1 buổi · " + res.name + " còn " + res.left) : "Đã bỏ " + (s.n || "học viên") + " khỏi lớp", function () {
      if (day() !== d0) { toast("Đã chuyển sang ngày khác nên không hoàn tác được"); return; }
      var c = null; rep().classes.forEach(function (x) { if (!c && x.name === cname) c = x; });
      if (!c) { toast("Lớp " + cname + " không còn nên không hoàn tác được"); return; }
      if (c.students.length >= MAX_STU) { toast("Lớp đã đủ " + MAX_STU + " học viên nên không hoàn tác được"); return; }
      var back = res && res.e ? SHARED.reattend(res.e) : null;
      if (keep.lid && !back) { keep.lid = null; keep.mid = null; }
      c.students.splice(Math.min(j, c.students.length), 0, keep);
      saveR(); renderCls(); renderPay();
      toast("Đã khôi phục · " + (keep.n || "") + (back && !back.free ? " · trừ lại 1 buổi, còn " + back.left : ""));
    });
  }
''')
swap('''      if (p && p.lid) { var res = SHARED.unattend(p.lid); if (res) toast(res.free ? "Đã bỏ điểm danh · " + res.name : "Đã hoàn lại 1 buổi · " + res.name + " còn " + res.left); }
      rep().pts.splice(i, 1); saveR(); renderPT(); renderPay();
    }
''', '''      if (!p) return;
      var res = p.lid ? SHARED.unattend(p.lid) : null;
      var d0 = day(), keep = JSON.parse(JSON.stringify(p));
      rep().pts.splice(i, 1); saveR(); renderPT(); renderPay();
      toast(res ? (res.free ? "Đã bỏ điểm danh · " + res.name : "Đã hoàn lại 1 buổi · " + res.name + " còn " + res.left) : "Đã xóa buổi PT" + (p.client ? " · " + p.client : ""), function () {
        if (day() !== d0) { toast("Đã chuyển sang ngày khác nên không hoàn tác được"); return; }
        var back = res && res.e ? SHARED.reattend(res.e) : null;
        if (keep.lid && !back) { keep.lid = null; keep.mid = null; }
        var a = rep().pts; a.splice(Math.min(i, a.length), 0, keep);
        saveR(); renderPT(); renderPay();
        toast("Đã khôi phục buổi PT" + (keep.client ? " · " + keep.client : "") + (back && !back.free ? " · trừ lại 1 buổi, còn " + back.left : ""));
      });
    }
''')
swap('''    var fr0 = rep().free[+b.dataset.delfr];
    if (fr0 && fr0.lid && SHARED.unattend) SHARED.unattend(fr0.lid);
    rep().free.splice(+b.dataset.delfr, 1); saveR(); renderFree();
    if (fr0 && fr0.lid) toast("Đã xóa và hoàn lại 1 buổi cho " + fr0.name);
''', '''    var fi = +b.dataset.delfr, fr0 = rep().free[fi];
    if (!fr0) return;
    var res = fr0.lid && SHARED.unattend ? SHARED.unattend(fr0.lid) : null;
    var d0 = day(), keep = JSON.parse(JSON.stringify(fr0));
    rep().free.splice(fi, 1); saveR(); renderFree();
    toast(res ? (res.free ? "Đã bỏ điểm danh · " + res.name : "Đã hoàn lại 1 buổi · " + res.name + " còn " + res.left) : "Đã xóa lượt tập tự do" + (fr0.name ? " · " + fr0.name : ""), function () {
      if (day() !== d0) { toast("Đã chuyển sang ngày khác nên không hoàn tác được"); return; }
      var back = res && res.e ? SHARED.reattend(res.e) : null;
      if (keep.lid && !back) { keep.lid = null; keep.mid = null; }
      var a = rep().free; a.splice(Math.min(fi, a.length), 0, keep);
      saveR(); renderFree();
      toast("Đã khôi phục · " + (keep.name || "") + (back && !back.free ? " · trừ lại 1 buổi, còn " + back.left : ""));
    });
''')

# ---- Ba mục còn lại sau critique
# (1) Tên gọi trong phần lương: "Thực lĩnh" chỉ còn là số cuối cùng nhân viên nhận
swap('<div class="ssum"><span>Thực lĩnh (1)</span><span>\' + moneyV(r.p1)', '<div class="ssum"><span>Tổng lương &amp; hoa hồng (1)</span><span>\' + moneyV(r.p1)', 2)
swap('khoản cộng tính vào Thực lĩnh (1), khoản trừ vào Tổng trừ (3)', 'khoản cộng tính vào Tổng lương &amp; hoa hồng (1), khoản trừ vào Tổng trừ (3)')
swap('\'">Khoản ±</button> <button class="sm" data-slip="\'', '\'">Cộng / trừ</button> <button class="sm" data-slip="\'')
swap('"Khoản ±" nhập Media / BHXH / khoản trừ của tháng.', '"Cộng / trừ" nhập Media / BHXH / khoản trừ của tháng.')
swap('(cm.flat ? " × 10%" : " · bậc " + Math.round(cm.mult * 100) + "%") });',
     '(cm.flat ? " × 10%" : " → " + moneyV(cm.A) + " × bậc " + Math.round(cm.mult * 100) + "%") });')
# (2a) Form hội viên: tên bắt buộc, ô ít dùng gom vào "Thêm thông tin", số buổi còn tự tính khi thêm mới
swap('inp("Tên hội viên", "name", "", true) + gsel + inp("SĐT", "phone") + inp("Email", "email", "", true) +\n',
     'inp("Tên hội viên *", "name", "", true) + gsel + inp("SĐT", "phone") +\n')
swap('''      dinp("Liên lạc cuối", "contact") +
      '<label class="full">Ghi chú<textarea id="f_notes" rows="2">' + esc(v.notes) + "</textarea></label></div>" +''',
     '''      dinp("Liên lạc cuối", "contact") +
      '<details class="full fmore"' + (v.email || v.notes ? " open" : "") + '><summary>Thêm thông tin <small>email, ghi chú</small></summary><div class="grid">' +
      inp("Email", "email", "", true) +
      '<label class="full">Ghi chú<textarea id="f_notes" rows="2">' + esc(v.notes) + "</textarea></label></div></details></div>" +''')
swap('    if (!isNew) $("fDel").onclick = async function () {',
     '''    if (isNew) (function () {
      var typed = false;
      $("f_left").addEventListener("input", function () { typed = true; });
      ["f_total", "f_used"].forEach(function (k) {
        $(k).addEventListener("input", function () {
          if (typed) return;
          var tt = parseInt($("f_total").value, 10), uu = parseInt($("f_used").value, 10) || 0;
          $("f_left").value = isNaN(tt) ? "" : tt - uu;
        });
      });
    })();
    if (!isNew) $("fDel").onclick = async function () {''')
# (2b) Nhân viên: ghi rõ khoảng ngày đang áp cho giờ công và lịch sử chấm công
swap('<div class="thead">Nhân viên · giờ công trong khoảng <span class="spacer"></span>', '<div class="thead">Giờ công <small class="ok nvrg" id="nvRgA"></small><span class="spacer"></span>')
swap('<div class="thead">Lịch sử chấm công <span class="spacer"></span>', '<div class="thead">Lịch sử chấm công <small class="ok nvrg" id="nvRgB"></small><span class="spacer"></span>')
# (3a) Hoạt động: ô thêm PT / tập tự do là ô tìm tên, nút thêm lớp cùng kiểu với các nút thêm khác
swap('<input class="cliIn" data-pt="new" placeholder="+ Thêm buổi PT" autocomplete="off">', '<input class="cliIn qadd" data-pt="new" placeholder="Gõ tên để thêm buổi PT…" aria-label="Thêm buổi PT: gõ tên hội viên" autocomplete="off">')
swap('<input class="grow" list="dlFreeHV" data-fr="new" placeholder="+ Thêm hội viên tập tự do">', '<input class="grow qadd" list="dlFreeHV" data-fr="new" placeholder="Gõ tên để thêm lượt tập tự do…" aria-label="Thêm lượt tập tự do: gõ tên hội viên" autocomplete="off">')
# (3b) Kho hàng: bấm cả dòng để sửa như bấm cả dòng hội viên để xem hồ sơ
swap('    var b = e.target.closest("button[data-act]"); if (b) editItem(b.closest("tr").dataset.id);\n',
     '    var b = e.target.closest("button[data-act]"); if (b) { editItem(b.closest("tr").dataset.id); return; }\n'
     '    var tr9 = e.target.closest("tr[data-id]"); if (tr9) editItem(tr9.dataset.id);\n')
swap("/* Mở tab dùng gần nhất */", """/* Nhân viên: hiện khoảng ngày đang xem cạnh tiêu đề Giờ công và Lịch sử chấm công */
(function () {
  var f = document.getElementById("nvFrom"), t = document.getElementById("nvTo"), a = document.getElementById("nvRgA"), b = document.getElementById("nvRgB");
  if (!f || !t || !a || !b) return;
  function d(v) { var p = (v || "").split("-"); return p.length === 3 ? p[2] + "/" + p[1] : ""; }
  function sync() { var s = d(f.value) && d(t.value) ? "· " + d(f.value) + " – " + d(t.value) : ""; a.textContent = s; b.textContent = s; }
  ["nvFrom", "nvTo", "nvRange"].forEach(function (id) { var el = document.getElementById(id); if (el) el.addEventListener("change", function () { setTimeout(sync, 0); }); });
  var seg = document.getElementById("nvSeg"); if (seg) seg.addEventListener("click", function () { setTimeout(sync, 0); });
  document.querySelectorAll('nav.tabs .tab[data-tab="nv"], #moreSheet button[data-go="nv"]').forEach(function (x) { x.addEventListener("click", function () { setTimeout(sync, 0); }); });
  setTimeout(sync, 400);
})();

/* Mở tab dùng gần nhất */""")

# ---- Hoạt động trên điện thoại (người dùng yêu cầu 2026-12-16): nút tạo báo cáo hiện sẵn, bỏ nút ⋯ và hàng chip nhảy mục
swap('      <button id="hdMore" type="button" class="phonly" aria-expanded="false" aria-label="Thao tác khác: tạo báo cáo hoạt động" title="Tạo báo cáo hoạt động">⋯</button>\n', '')
# ---- Nút báo cáo ở Hoạt động: cùng kiểu với nút "Báo cáo" ở Tổng quan (người dùng yêu cầu 2026-12-16)
IC_DOC_RPT = '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3.5h7l4 4V19a1.5 1.5 0 01-1.5 1.5h-9.5A1.5 1.5 0 015.5 19V5A1.5 1.5 0 017 3.5zM14 3.5v4h4M9 13h6M9 16.5h6"/></svg>'
swap('<button id="bcPrint" type="button">Tạo báo cáo hoạt động</button>', '<button id="bcPrint" type="button" class="gpill" title="Tạo báo cáo hoạt động" aria-label="Tạo báo cáo hoạt động">' + IC_DOC_RPT + 'Báo cáo</button>')
# Tính lương tháng: tên nút ngắn gọn (người dùng yêu cầu 2026-12-16)
swap('Bảng lương tổng hợp</button>\n', 'Bảng lương</button>\n')
swap('Xuất tất cả phiếu lương</button>\n', 'Phiếu lương</button>\n')
swap('<button id="paySum">', '<button id="paySum" title="Tải bảng lương tổng hợp">')
swap('<button id="payAll" class="primary">', '<button id="payAll" class="primary" title="Xuất tất cả phiếu lương">')
# Điện thoại: hai nút lương luôn nằm cùng một dòng, dưới ô chọn tháng
swap('<span class="spacer"></span>\n      <button id="paySum"', '<span class="spacer paybrk"></span>\n      <button id="paySum"')
between('      <nav class="hdjump" aria-label="Nhảy tới mục">\n', '    </div>\n    <button type="button" class="hdcare" id="hdCare"', '')

# ---- Báo cáo xuất ra: dựng lại theo bản mẫu đã duyệt (de-xuat/bao-cao), nền sáng
import re as _re
_css = (ROOT / "tools" / "ui_rpt.css").read_text(encoding="utf-8")
_css = _re.sub(r"/\*.*?\*/", "", _css, flags=_re.S)
_css = _re.sub(r"\s*\n\s*", "", _css).strip()
assert _css and '"' not in _css and "\\" not in _css
_js = (ROOT / "tools" / "ui_rpt.js").read_text(encoding="utf-8")


def _part(name):
    m = _re.search(r"/\*==%s==\*/\n(.*?)(?=/\*==|\Z)" % name, _js, _re.S)
    assert m, name
    return m.group(1).rstrip() + "\n"


_i = s.index("var LOGO = "); _i = s.index("\n", _i) + 1
s = s[:_i] + _part("RPT") + s[_i:]
between("  function printHTML() {", "  var PRINT_CSS = SHARED.PRINT_CSS = ", _part("DAY"))
between("  var PRINT_CSS = SHARED.PRINT_CSS = ", '  $("bcPrint").addEventListener', '  var PRINT_CSS = SHARED.PRINT_CSS = "' + _css + '";\n')
between("  var SLIP_CSS = ", "  function rowsOf(r) {", '  var SLIP_CSS = "";\n')
between("  function slipHTML(r, mk) {", "  function slipDoc(body, title) {", _part("SLIP"))
between('    var t5 = 0, t15 = 0, tt = 0, body = "";', '    var doc = slipDoc(html, "Bảng lương tổng hợp " + mk)', _part("SUM"))
between("  function reportHTML(g) {", '  $("gvHtml").addEventListener', _part("GV"))

DST.write_text(s, encoding="utf-8", newline="")
print("Đã ghi", DST, len(s.encode("utf-8")), "byte · đổi", n_dots, "dấu ba chấm")
