/* Mã dựng 4 báo cáo xuất ra theo bản mẫu de-xuat/bao-cao. apply_ui.py cắt theo các mốc ==TÊN== bên dưới. */

/*==RPT==*/
/* Khung chung của báo cáo xuất ra: đầu trang, thẻ số, khối, bảng */
var RPT = (function () {
  var IC = {
    cash: '<rect x="3" y="6.5" width="18" height="11" rx="2.5"/><circle cx="12" cy="12" r="2.5"/>',
    down: '<path d="M12 4v11M7.5 11l4.5 4.5 4.5-4.5M5 20h14"/>',
    chart: '<path d="M4 20h16M7 20v-7M12 20V5M17 20v-10"/>',
    cal: '<rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M8 3v4M16 3v4M3.5 10h17M9 15l2 2 4-4"/>',
    user: '<rect x="4" y="3.5" width="16" height="17" rx="3.5"/><circle cx="12" cy="10" r="2.8"/><path d="M7.5 17.5c.8-2 2.5-3 4.5-3s3.7 1 4.5 3"/>',
    bag: '<path d="M6 8h12l-1 12H7L6 8zM9 8V6a3 3 0 016 0v2"/>'
  };
  return {
    /* name, when: đã esc */
    head: function (name, when) {
      return '<div class="rlogo">' + LOGO + '</div><header class="rhead"><h1>' + name + '</h1><span class="when">' + when + "</span></header>";
    },
    /* items: [nhãn, số, biểu tượng, dòng phụ (HTML)] */
    kpis: function (items, cls) {
      return '<div class="kpis ' + (cls || "") + '">' + items.map(function (x) {
        return '<div class="kpi"><div class="l">' + x[0] + '<span class="sq"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + IC[x[2]] + "</svg></span></div>" +
          '<div class="v">' + x[1] + "</div>" + (x[3] ? '<div class="d">' + x[3] + "</div>" : "") + "</div>";
      }).join("") + "</div>";
    },
    sec: function (title, count, inner, amt) {
      return '<section class="sec"><h2>' + title + (count ? " <small>" + count + "</small>" : "") + (amt ? '<span class="amt">' + amt + "</span>" : "") + "</h2>" + inner + "</section>";
    },
    tbl: function (heads, body, cls) {
      return "<table" + (cls ? ' class="' + cls + '"' : "") + "><thead><tr>" + heads + "</tr></thead><tbody>" + body + "</tbody></table>";
    },
    sum: function (items) {
      return '<div class="sum">' + items.map(function (x) { return "<div><span>" + x[0] + "</span><b>" + x[1] + "</b></div>"; }).join("") + "</div>";
    }
  };
})();

/*==DAY==*/
  function printHTML() {
    var d = day(), r = rep(), rv = revenue(), R = RPT;
    var pd = parseDate(d);
    var dow = pd ? ["Chủ nhật", "Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7"][pd.getDay()] : "";
    var html = R.head("Báo cáo hoạt động", esc(dow ? dow + " · " + d : d));

    var payTot = 0, payHtml = "", nPt = 0, nCl = 0;
    payRows().filter(function (x) { return x.sum > 0; }).forEach(function (x) {
      payTot += x.sum; nPt += +x.pt || 0; nCl += +x.cls || 0;
      payHtml += '<tr><td class="name">' + esc(x.coach) + "</td><td class='num'>" + x.pt + "</td><td class='num'>" + x.cls + "</td><td class='num'>" + money(x.sum) + "</td></tr>";
    });
    var sl = (SHARED.sales ? SHARED.sales() : []).filter(function (s) { return s.date === d; });
    var slTot = sl.reduce(function (a2, s) { return a2 + s.qty * s.price; }, 0);
    var slQty = sl.reduce(function (a2, s) { return a2 + (+s.qty || 0); }, 0);

    html += R.kpis([
      ["Tiền dạy HLV", money(payTot), "user"],
      ["Thu bán hàng", money(slTot), "bag"],
      ["Doanh thu ngày", money(rv.d), "cash"],
      ["Doanh thu tháng " + rv.mm + "/" + rv.yy, money(rv.m), "chart"]]);

    var cls = r.classes.filter(function (c) { return c.students.length; });
    var nStu = cls.reduce(function (a2, c) { return a2 + c.students.length; }, 0);
    var inner = "";
    cls.forEach(function (c) {
      inner += '<tr><td class="name">' + esc(c.name) + '</td><td data-l="HLV" class="nw"><span>' + esc(c.coach || "–") + '<span class="sl-inline"> · ' + c.students.length + ' học viên</span></span></td><td data-l="Học viên" class="wrapc">' +
        esc(c.students.map(function (s) { return s.n; }).join(", ") || "–") +
        '</td><td class="num hide-m">' + c.students.length + '</td><td data-l="Tiền dạy" class="num pay">' +
        (c.students.length && c.coach ? money(payFor(c, d)) : "–") + "</td></tr>";
    });
    html += R.sec("Lớp học", cls.length ? cls.length + " lớp · " + nStu + " học viên" : "", cls.length
      ? R.tbl("<th>Lớp</th><th>HLV</th><th>Học viên</th><th class='num'>SL</th><th class='num'>Tiền dạy</th>", inner, "stack")
      : '<div class="empty">Không có lớp nào có học viên.</div>');

    var pts = r.pts.filter(function (p) { return t(p.client) || p.coach; });
    inner = "";
    pts.forEach(function (p) { inner += '<tr><td class="name">' + esc(p.client || "–") + "</td><td>" + esc(p.coach || "–") + "</td><td class='num'>" + esc(p.time || "–") + "</td></tr>"; });
    html += R.sec("Private Training 1 – 1", pts.length ? pts.length + " buổi" : "", pts.length
      ? R.tbl("<th>Hội viên</th><th>HLV</th><th class='num'>Giờ</th>", inner)
      : '<div class="empty">Không có buổi PT.</div>');

    var free = r.free.filter(function (p) { return t(p.name); });
    if (free.length) {
      inner = "";
      free.forEach(function (p) { inner += '<tr><td class="name">' + esc(p.name) + "</td><td class='num'>" + esc(p.time || "–") + "</td></tr>"; });
      html += R.sec("Hội viên tập tự do", free.length + " lượt", R.tbl("<th>Hội viên</th><th class='num'>Giờ</th>", inner));
    }

    html += R.sec("Tổng kết tiền dạy", "", R.tbl(
      "<th>HLV</th><th class='num'>Buổi PT</th><th class='num'>Lớp</th><th class='num'>Tiền dạy</th>",
      payHtml ? payHtml + '<tr class="tot"><td>Tổng</td><td class="num">' + nPt + '</td><td class="num">' + nCl + '</td><td class="num">' + money(payTot) + "</td></tr>"
        : "<tr><td colspan='4' class='mut'>Chưa có buổi dạy nào</td></tr>"), money(payTot));

    if (sl.length) {
      inner = "";
      sl.forEach(function (s) { inner += '<tr><td class="name">' + esc(s.name) + "</td><td class='num'>" + s.qty + "</td><td class='num'>" + money(s.qty * s.price) + "</td></tr>"; });
      inner += '<tr class="tot"><td>Tổng</td><td class="num">' + slQty + '</td><td class="num">' + money(slTot) + "</td></tr>";
      html += R.sec("Hàng bán trong ngày", sl.length + " lượt", R.tbl("<th>Sản phẩm</th><th class='num'>SL</th><th class='num'>Thành tiền</th>", inner), money(slTot));
    }

    var cc = ccRows();
    if (cc.length) {
      inner = "";
      cc.forEach(function (x) {
        inner += '<tr><td class="name">' + esc(x.name) + '</td><td data-l="Ca 1">' + (esc(x.in1 || "") + (x.out1 ? " – " + esc(x.out1) : "") || "–") + '</td><td data-l="Ca 2">' +
          (esc(x.in2 || "") + (x.out2 ? " – " + esc(x.out2) : "") || "–") + '</td><td data-l="Tổng giờ" class="num pay">' + esc(x.total || "") + "</td></tr>";
      });
      html += R.sec("Chấm công nhân viên", cc.length + " người", R.tbl("<th>Tên</th><th>Ca 1</th><th>Ca 2</th><th class='num'>Tổng giờ</th>", inner, "stack"));
    }
    var care = SHARED.careList ? SHARED.careList() : [];
    if (care.length) {
      var innerC = "";
      care.slice(0, 80).forEach(function (r) {
        innerC += '<tr><td class="name">' + esc(r.name) + '</td><td data-l="SĐT">' + esc(r.phone || "–") + '</td><td data-l="Lý do"><span class="chip ' + (r.bad ? "b" : "w") + '">' + esc(r.reason) + '</span></td><td data-l="Gói">' + esc(r.pack || "–") + "</td></tr>";
      });
      html += R.sec("Hội viên cần liên hệ", care.length + " người", R.tbl("<th>Hội viên</th><th>SĐT</th><th>Lý do</th><th>Gói</th>", innerC, "stack") +
        '<p class="note">Còn 1–3 buổi, sắp hết hạn hoặc mới quá hạn không quá 3 ngày.</p>');
    }
    return html;
  }

/*==GV==*/
  function reportHTML(g) {
    var R = RPT;
    var C = cmpRange(g.a, g.b), cur = null, prv = null;
    if (C) { cur = sumR(C.a, C.end); prv = sumR(C.pa, C.pb); }
    var html = R.head("Báo cáo tổng quan", esc(g.label));

    html += R.kpis([
      ["Thu thực", money(g.paid), "cash", C ? deltaHTML(cur.paid, prv.paid, "up", C, true, true) : ""],
      ["Giá trị bán ra", money(g.amount), "bag", ""],
      ["Công nợ phát sinh", money(g.debt), "cal", ""],
      ["Chi", money(g.chi), "down", C ? deltaHTML(cur.chi, prv.chi, "flat", C, true) : ""],
      ["Còn lại", money(g.paid - g.chi), "chart", "thực thu − chi"]], "five");
    if (g.showMtd) html += '<p class="rnote">Doanh thu tháng ' + g.mtdM + "/" + g.mtdY + " đến " + esc(fmtDate(g.mtdEnd)) + ": <b>" + money(g.mtd) + "</b></p>";

    /* Hai biểu đồ: cùng cách vẽ và cùng kỳ so sánh với tab Tổng quan */
    var PV = prevSeries(g.days);
    g.days.forEach(function (d, i) { d.pv = PV.rev[i]; });
    g.att.forEach(function (d, i) { d.pv = PV.att[i]; });
    var peak = null; g.days.forEach(function (d) { if (d.v > 0 && (!peak || d.v > peak.v)) peak = d; });
    var nDay = C ? C.days : g.days.length;
    var pvTot = PV.rev.reduce(function (a9, v) { return a9 + (v || 0); }, 0);
    var sc = 0, sp = 0, sf = 0, byW = [0, 0, 0, 0, 0, 0, 0];
    g.att.forEach(function (d) { sc += d.c || 0; sp += d.p || 0; sf += d.f || 0; var dd9 = parseDate(d.date); if (dd9) byW[dd9.getDay()] += d.v || 0; });
    var bw = -1; byW.forEach(function (v, i) { if (v > 0 && (bw < 0 || v > byW[bw])) bw = i; });
    html += '<div class="two">' +
      R.sec("Doanh thu", "theo ngày", '<div class="legend">' + lgd(BR, PV.cur) + lgd(GH, PV.label) + "</div>" +
        '<div class="chart">' + chartHTML(g.days, null, null, { prev: PV.rev, prevLabel: PV.label, axis: true, fmtTick: fmtTickM, bare: true, W: 500 }) + "</div>" +
        R.sum([["Trung bình ngày", esc(moneyC(Math.round(g.paid / Math.max(1, nDay))))], ["Ngày cao nhất", peak ? esc(dm(peak.date) + " · " + moneyC(peak.v)) : "–"], [esc(PV.label), esc(moneyC(pvTot))]]), money(g.paid)) +
      R.sec("Lượt tập", "theo ngày", '<div class="legend">' + lgd(A1, "Lớp " + sc) + lgd(A2, "PT " + sp) + lgd(A3, "Tự do " + sf) + "</div>" +
        '<div class="chart">' + chartAtt(g.att, { axis: true, bare: true, prevLabel: PV.label, W: 400 }) + "</div>" +
        R.sum([["Trung bình ngày có tập", g.attTot ? String(Math.round(g.attTot / Math.max(1, g.attDays) * 10) / 10).replace(".", ",") + " lượt" : "–"], ["Đông nhất", bw >= 0 ? WD[bw] : "–"]]), g.attTot + " lượt") +
      "</div>";

    var inner = "";
    if (g.comm.length) {
      g.comm.forEach(function (s) {
        inner += '<tr><td class="name">' + esc(s.name) + '</td><td data-l="Gói tập (thành tiền)" class="num">' + money(s.goi) + '</td><td data-l="HH gói" class="num">' + money(s.goiHH) + (s.mult != null ? " (bậc " + Math.round(s.mult * 100) + "%)" : "") +
          '</td><td data-l="Hàng (thành tiền)" class="num">' + money(s.hang) + '</td><td data-l="HH hàng" class="num">' + money(s.hangHH) +
          '</td><td data-l="Tổng hoa hồng" class="num pay">' + money(s.tot) + "</td></tr>";
      });
      html += R.sec("Hoa hồng sale", g.comm.length + " người", R.tbl(
        "<th>Người sale</th><th class='num'>Gói tập (thành tiền)</th><th class='num'>HH gói</th><th class='num'>Hàng (thành tiền)</th><th class='num'>HH hàng</th><th class='num'>Tổng hoa hồng</th>", inner, "stack") +
        '<p class="note">Từ 11/2026: hoa hồng = 10% số tiền đã thu của gói tập và hàng (supplements, quần áo), không phân nguồn, không áp bậc; đồ uống không tính. Các tháng trước 11/2026 giữ cách tính cũ.</p>', money(g.commTot));
    } else html += R.sec("Hoa hồng sale", "", '<div class="empty">Chưa có khoản thu nào tính hoa hồng trong khoảng này.</div>');

    inner = "";
    if (g.staff.length) {
      var maxH9 = g.staff.length ? g.staff[0].hrs : 0;
      g.staff.forEach(function (s) {
        var w9 = maxH9 > 0 ? Math.max(3, Math.round(s.hrs / maxH9 * 72)) : 0;
        inner += '<tr><td class="name">' + esc(s.name) + "</td><td class='num'>" + s.days + "</td><td class='num'>" + '<span class="hbar" style="width:' + w9 + 'px"></span>' + hrs(s.hrs) + "</td></tr>";
      });
      inner += '<tr class="tot"><td>Tổng</td><td></td><td class="num">' + hrs(g.totH) + " giờ</td></tr>";
      html += R.sec("Giờ công nhân viên", g.staff.length + " người", R.tbl("<th>Nhân viên</th><th class='num'>Ngày công</th><th class='num'>Tổng giờ</th>", inner));
    } else html += R.sec("Giờ công nhân viên", "", '<div class="empty">Chưa có dữ liệu chấm công trong khoảng này.</div>');

    var dd = g.days.filter(function (x) { return x.v > 0; });
    inner = "";
    if (dd.length) {
      var ddTot = 0;
      dd.forEach(function (x) { ddTot += x.v; inner += "<tr><td>" + esc(x.date) + "</td><td class='num'>" + money(x.v) + "</td></tr>"; });
      inner += '<tr class="tot"><td>Tổng</td><td class="num">' + money(ddTot) + "</td></tr>";
      html += R.sec("Doanh thu theo ngày", dd.length + " ngày", R.tbl("<th>Ngày</th><th class='num'>Doanh thu</th>", inner));
    } else html += R.sec("Doanh thu theo ngày", "", '<div class="empty">Không có doanh thu trong khoảng này.</div>');
    return html;
  }

/*==SLIP==*/
  function slipHTML(r, mk) {
    var s = r.s;
    function v9(x) { return t(x) ? esc(x) : "–"; }
    function f9(lb, val) { return "<div><dt>" + lb + "</dt><dd>" + val + "</dd></div>"; }
    var html = '<section class="slip"><div class="sh"><div class="t"><div class="k">Phiếu lương tháng ' + esc(mk) + "</div><h2>" + esc(s.name) +
      (s.hlv ? ' <span class="chip g">HLV</span>' : "") + "</h2>" + (t(s.title) ? '<div class="role">' + esc(s.title) + "</div>" : "") + "</div>" + LOGO + "</div>";
    html += '<dl class="info">' + f9("Nhận việc", v9(s.joined)) + f9("Ngày sinh", v9(s.dob)) + f9("Giới tính", v9(s.gender)) +
      f9("Lương cơ bản", s.msal ? moneyV(s.msal) + "/tháng" : s.rate ? moneyV(s.rate) + "/giờ" : "–") +
      f9("SĐT", v9(s.phone)) + f9("Số CCCD", v9(s.cccd)) + f9("Số TK", v9(s.bank)) + f9("Ngân hàng", v9(s.bankName)) + "</dl>";

    var R = rowsOf(r);
    var c1 = colTbl(R.c1, "–"), c2 = colTbl(R.c2, "Không có buổi dạy trong tháng"), c3 = colTbl(R.c3, "Không có khoản trừ");

    html += '<div class="cols">' +
      '<div class="scol add"><h3>Lương &amp; hoa hồng</h3>' + c1 + '<div class="ssum"><span>Tổng lương &amp; hoa hồng (1)</span><span>' + moneyV(r.p1) + "</span></div></div>" +
      '<div class="scol add"><h3>Tiền dạy</h3>' + c2 + '<div class="ssum"><span>Tổng lương dạy (2)</span><span>' + moneyV(r.teach) + "</span></div></div>" +
      '<div class="scol subt"><h3>Khấu trừ</h3>' + c3 + '<div class="ssum"><span>Tổng trừ (3)</span><span>' + moneyV(r.deduct) + "</span></div></div></div>";
    html += '<div class="total"><span class="l">Thực lĩnh<small>(1) + (2) − (3)</small></span><b>' + moneyV(r.total) + "</b></div>";
    if (r.adj.note) html += '<p class="memo">Ghi chú: ' + esc(r.adj.note) + "</p>";
    return html + "</section>";
  }

/*==SUM==*/
    var t5 = 0, t15 = 0, tt = 0, body = "", css = "";
    function cell(v, pay) { return '<td class="num' + (pay ? " pay" : "") + '"' + (v < 0 ? ' style="color:var(--bad)"' : "") + ">" + moneyV(v).replace(" đ", '<span class="u"> đ</span>') + "</td>"; }
    rows.forEach(function (r, i) {
      var a5 = r.base + r.addTot - r.deduct, a15 = r.cm.tot + r.teach, at = a5 + a15;
      t5 += a5; t15 += a15; tt += at;
      body += '<tr><td class="num mut hide-m">' + (i + 1) + '</td><td class="name">' + esc(r.s.name) + (t(r.s.title) ? "<small>" + esc(r.s.title) + "</small>" : "") + '</td><td class="sub hide-m">' + esc(r.s.title || "–") + "</td>" + cell(a5) + cell(a15) + cell(at, 1) + "</tr>";
    });
    body += '<tr class="tot"><td class="hide-m"></td><td class="name">Tổng cộng</td><td class="hide-m"></td>' + cell(t5) + cell(t15) + cell(tt, 1) + "</tr>";
    var html = RPT.head("Bảng lương tổng hợp", "Tháng " + esc(mk)) +
      RPT.kpis([
        ["Trả ngày " + d5, moneyV(t5), "cal", "lương cứng sau cộng/trừ"],
        ["Trả ngày " + d15, moneyV(t15), "cal", "hoa hồng + tiền dạy"],
        ["Tổng cả tháng", moneyV(tt), "cash", rows.length + " nhân sự"]], "three") +
      RPT.sec("Chi tiết theo nhân sự", '<span class="sh-s">đơn vị: đồng</span>', RPT.tbl(
        '<th class="num hide-m">STT</th><th>Nhân sự</th><th class="hide-m">Chức danh</th>' +
        '<th class="num"><span class="sh-l">Lương cứng sau cộng/trừ<br>(trả ' + d5 + ')</span><span class="sh-s">Lương cứng<br>trả ' + d5.slice(0, 5) + "</span></th>" +
        '<th class="num"><span class="sh-l">Hoa hồng + tiền dạy<br>(trả ' + d15 + ')</span><span class="sh-s">HH + dạy<br>trả ' + d15.slice(0, 5) + "</span></th>" +
        '<th class="num"><span class="sh-l">Tổng cả tháng</span><span class="sh-s">Tổng</span></th>', body, "keep"));
