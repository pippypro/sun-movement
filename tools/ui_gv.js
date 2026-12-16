  var A1 = "var(--a1,#1c1a19)", A2 = "var(--a2,#8a8581)", A3 = "var(--a3,#cfcac5)", BR = "var(--brand,#ea4f39)", GH = "var(--soft2,#dcd8d3)";
  function svgIc(d) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + "</svg>"; }
  var IC = {
    cash: '<rect x="3" y="6.5" width="18" height="11" rx="2.5"/><circle cx="12" cy="12" r="2.5"/>',
    down: '<path d="M12 4v11M7.5 11l4.5 4.5 4.5-4.5M5 20h14"/>',
    chart: '<path d="M4 20h16M7 20v-7M12 20V5M17 20v-10"/>',
    cal: '<rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M8 3v4M16 3v4M3.5 10h17M9 15l2 2 4-4"/>',
    user: '<rect x="4" y="3.5" width="16" height="17" rx="3.5"/><circle cx="12" cy="10" r="2.8"/><path d="M7.5 17.5c.8-2 2.5-3 4.5-3s3.700 1 4.500 3"/>',
    chev: '<path d="M9 5l7 7-7 7"/>'
  };
  function fmtTickM(v) {
    if (v >= 1e6) { var t9 = v / 1e6; return (t9 % 1 ? String(Math.round(t9 * 10) / 10).replace(".", ",") : t9) + " tr"; }
    if (v >= 1e3) return Math.round(v / 1e3) + "k";
    return v;
  }
  function cut(x, d) { var k = Math.pow(10, d); return String(Math.floor(x * k + 1e-9) / k).replace(".", ","); }
  /* Số gọn: cắt bớt, không làm tròn lên. Trả [số, đơn vị] */
  function moneyP(n) {
    var sg = n < 0 ? "−" : "", v = Math.abs(n || 0);
    if (v >= 1e9) return [sg + cut(v / 1e9, 2), "tỷ"];
    if (v >= 1e6) return [sg + cut(v / 1e6, 1), "tr"];
    return [sg + v.toLocaleString("vi-VN"), "đ"];
  }
  function moneyC(n) { var p9 = moneyP(n); return p9[0] + " " + p9[1]; }
  function dm(ds) { return parseInt(ds.slice(0, 2), 10) + "/" + parseInt(ds.slice(3, 5), 10); }
  function axisSvg(days, maxV, drawBars, opt) {
    opt = opt || {};
    var n = days.length, W = opt.W || 640, H = 220, L = opt.axis ? (opt.fmtTick ? 38 : 28) : 6, B = 22, T = 8;
    var cw = (W - L - 8) / n, CH = H - T - B;
    var nt = niceTop(maxV || 1), top = opt.axis ? nt.top : (maxV || 1);
    var todayS = fmtDate(startOfToday());
    var sv = '<svg viewBox="0 0 ' + W + " " + H + '" xmlns="http://www.w3.org/2000/svg" role="img"' + (opt.label ? ' aria-label="' + esc(opt.label) + '"' : "") + ' style="display:block;width:100%;height:auto">';
    if (opt.axis) {
      for (var v9 = 0; v9 <= top + 0.001; v9 += nt.step) {
        var gy = T + CH - v9 / top * CH;
        sv += '<line x1="' + L + '" y1="' + gy + '" x2="' + W + '" y2="' + gy + '" stroke="var(--hline,var(--hair))" stroke-width="1"></line>';
        sv += '<text x="' + (L - 6) + '" y="' + (gy + 4) + '" font-size="12" text-anchor="end" fill="var(--muted)">' + (opt.fmtTick ? opt.fmtTick(v9) : v9) + "</text>";
      }
    }
    var stepX = Math.max(1, Math.ceil(n / (W < 500 ? 4 : 5)));
    var fx = opt.prev ? 0.27 : 0.18, fw = opt.prev ? 0.46 : 0.64;
    days.forEach(function (d, i) {
      var x0 = L + cw * i;
      var pv = opt.prev ? opt.prev[i] : null;
      if (pv > 0) {
        var ph = Math.max(2, Math.min(1, pv / top) * CH);
        sv += '<rect' + (drawBars.tip ? ' data-tip="' + drawBars.tip(d) + '"' : "") + ' x="' + (x0 + cw * 0.08) + '" y="' + (T + CH - ph) + '" width="' + (cw * 0.84) + '" height="' + ph + '" rx="3" fill="' + GH + '"></rect>';
      }
      sv += drawBars.bar(d, x0 + cw * fx, Math.max(2, cw * fw), T, CH, top, d.date === todayS);
      if (i % stepX === 0 || d.date === todayS && opt.markToday) {
        var isT = d.date === todayS && opt.markToday;
        if (isT || !(opt.markToday && days.some(function (z, j) { return z.date === todayS && Math.abs(j - i) < stepX / 2 && j !== i; })))
          sv += '<text x="' + (x0 + cw / 2) + '" y="' + (H - 6) + '" font-size="12" text-anchor="middle" fill="' + (isT ? "var(--text)" : "var(--muted)") + '"' + (isT ? ' font-weight="600"' : "") + ">" + dm(d.date) + "</text>";
      }
    });
    sv += "</svg>";
    return sv;
  }
  function lgd(color, text) { return '<span><i style="background:' + color + '"></i>' + esc(text) + "</span>"; }
  function chartAtt(days, opt) {
    opt = opt || {};
    var has = days.some(function (d) { return d.v > 0; });
    if (!has) return '<div class="ok">Chưa có lượt tập nào trong khoảng này.</div>';
    var SEG = [["c", A1], ["p", A2], ["f", A3]];
    var max = 0;
    days.forEach(function (d) { if (d.v > max) max = d.v; });
    function tipOf(d) { return esc(d.date) + "|" + esc(d.v + " lượt · Lớp " + d.c + " · PT " + d.p + " · Tự do " + d.f + (d.pv != null ? " · " + (opt.prevLabel || "Kỳ trước") + ": " + d.pv + " lượt" : "")); }
    return (opt.bare ? "" : '<div class="chmax">Cao nhất: ' + max + " lượt</div>") + axisSvg(days, max, {
      tip: tipOf,
      bar: function (d, x, bw, TOPP, CH, top) {
        var tipv = tipOf(d);
        if (!d.v) return "";
        var out = "", yCur = TOPP + CH, k = 0;
        SEG.forEach(function (sg) {
          var val = d[sg[0]] || 0; if (!val) return;
          var bh = Math.max(2, val / top * CH);
          yCur -= bh;
          out += '<rect data-tip="' + tipv + '" x="' + x + '" y="' + yCur + '" width="' + bw + '" height="' + Math.max(1, bh - (k ? 1 : 0)) + '" rx="2" fill="' + sg[1] + '"></rect>';
          k++;
        });
        return out;
      }
    }, { axis: opt.axis, W: opt.W, label: "Lượt tập theo ngày, chia theo Lớp, PT và Tự do" });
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
    return (opt.bare ? "" : '<div class="chmax">Cao nhất: ' + esc(fmt(max)) + "</div>") + axisSvg(days, Math.max(max, maxP), {
      tip: tipOf,
      bar: function (d, x, bw, TOPP, CH, top, isToday) {
        var tipv = tipOf(d);
        if (!d.v) return "";
        var bh = Math.max(2, d.v / top * CH), y = TOPP + CH - bh, td = isToday && opt.markToday;
        var out = '<rect data-tip="' + tipv + '" x="' + x + '" y="' + y + '" width="' + bw + '" height="' + bh + '" rx="3" fill="' + BR + '" fill-opacity=".38"' + (td ? ' stroke="' + BR + '" stroke-dasharray="3 3"' : "") + "></rect>";
        if (!td) out += '<rect data-tip="' + tipv + '" x="' + x + '" y="' + y + '" width="' + bw + '" height="' + Math.min(5, bh) + '" rx="2.5" fill="' + BR + '"></rect>';
        return out;
      }
    }, { axis: opt.axis, fmtTick: opt.fmtTick, prev: pv, markToday: opt.markToday, W: opt.W, label: "Doanh thu theo ngày" });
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
    return { rev: rev, att: att, label: label, cur: isMonth ? "Tháng " + (a.getMonth() + 1) : "Kỳ này" };
  }
  /* So sánh cùng số ngày đã trôi qua: tháng → cùng kỳ tháng trước; khoảng khác → khoảng liền trước */
  function cmpRange(a, b) {
    var today = startOfToday(), end = b < today ? b : today;
    if (end < a) return null;
    var lastD = new Date(a.getFullYear(), a.getMonth() + 1, 0).getDate();
    var isMonth = a.getDate() === 1 && b.getFullYear() === a.getFullYear() && b.getMonth() === a.getMonth() && b.getDate() === lastD;
    var pa, pb, label, long;
    if (isMonth) {
      pa = new Date(a.getFullYear(), a.getMonth() - 1, 1);
      var pl = new Date(a.getFullYear(), a.getMonth(), 0).getDate();
      pb = new Date(pa.getFullYear(), pa.getMonth(), end.getDate() === lastD ? pl : Math.min(end.getDate(), pl));
      label = "cùng kỳ"; long = "cùng kỳ tháng " + (pa.getMonth() + 1);
    } else {
      var N = Math.round((b - a) / 86400000) + 1, n = Math.round((end - a) / 86400000) + 1;
      pa = new Date(a.getFullYear(), a.getMonth(), a.getDate() - N);
      pb = new Date(pa.getFullYear(), pa.getMonth(), pa.getDate() + n - 1);
      label = "kỳ trước"; long = "kỳ trước";
    }
    return { a: a, end: end, pa: pa, pb: pb, label: label, long: long, days: Math.round((end - a) / 86400000) + 1 };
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
  function deltaHTML(cur, prev, kind, C, isMoney, long) {
    var lab = long ? C.long : C.label;
    var show = isMoney ? money(prev) : String(prev);
    var tipv = esc(fmtDate(C.pa).slice(0, 5) + "–" + fmtDate(C.pb).slice(0, 5) + ": " + show);
    if (prev <= 0 || (!isMoney && prev < 5)) return '<span title="' + tipv + '">' + esc(lab) + ": " + esc(isMoney ? moneyC(prev) : show) + "</span>";
    var p = (cur - prev) / prev * 100, ap = Math.abs(p);
    var txt = ap >= 1000 ? ">999" : (ap < 10 ? String(Math.round(ap * 10) / 10).replace(".", ",") : String(Math.round(ap)));
    var cls = kind === "flat" || !p ? "flat" : (p > 0 ? "up" : "down");
    return '<span class="' + cls + '" title="' + tipv + '">' + (p > 0 ? "▲" : p < 0 ? "▼" : "–") + " " + txt + "%</span> " + esc(lab);
  }
  function tile(label, icon, num, unit, exact, sub) {
    return '<div class="kpi" title="' + esc(exact) + '"><div class="l">' + esc(label) + '<span class="sq">' + svgIc(IC[icon]) + '</span></div>' +
      '<div class="v"><span class="vc">' + esc(num) + (unit ? "<small>" + esc(unit) + "</small>" : "") + '</span><span class="vx">' + esc(exact) + "</span></div>" +
      '<div class="d">' + (sub || "&nbsp;") + "</div></div>";
  }
  function mTile(label, icon, n, sub) { var p9 = moneyP(n); return tile(label, icon, p9[0], p9[1], money(n), sub); }
  function syncSeg() {
    var v = $("gvRange").value;
    $("gvSeg").querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.p === v || (b.dataset.p === "c" && (v === "pw" || v === "pm")) ? "true" : "false"); });
    $("gvDates").hidden = !(v === "c" || v === "pw" || v === "pm");
  }
  function ini(nm) { var p9 = t(nm).split(/\s+/); return (p9[p9.length - 1] || "?").charAt(0).toUpperCase(); }
  var WD = ["Chủ Nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
  function renderGV() {
    var g = gvData();
    syncSeg();
    var small = window.innerWidth < 900;
    var C = cmpRange(g.a, g.b), cur = null, prv = null;
    if (C) { cur = sumR(C.a, C.end); prv = sumR(C.pa, C.pb); }
    var mem = SHARED.members ? SHARED.members() : [];
    var act = mem.filter(function (m) { var st = SHARED.statusOf(m); return !st.expired && !st.noLeft; }).length;
    var now = startOfToday();
    var newM = mem.filter(function (m) { var j = parseDate(m.joined); return j && j.getMonth() === now.getMonth() && j.getFullYear() === now.getFullYear(); }).length;
    var net = g.paid - g.chi;
    $("gvKpi").innerHTML =
      mTile("Thực thu", "cash", g.paid, C ? deltaHTML(cur.paid, prv.paid, "up", C, true, true) : "") +
      mTile("Chi", "down", g.chi, C ? deltaHTML(cur.chi, prv.chi, "flat", C, true) : "") +
      mTile("Còn lại", "chart", net, C ? deltaHTML(cur.paid - cur.chi, prv.paid - prv.chi, "up", C, true) : "") +
      tile("Lượt tập", "cal", String(g.attTot), "", g.attTot + " lượt", C ? deltaHTML(cur.att, prv.att, "up", C, false) : "") +
      tile("Đang tập", "user", String(act), "hội viên", act + " / " + mem.length + " hội viên", newM + " mới tháng này");
    $("gvStaffSum").textContent = g.staff.length + " người · " + hrs(g.totH) + " giờ";
    $("gvCommSum").textContent = money(g.commTot || 0);
    $("gvMTDWrap").hidden = !g.showMtd;
    if (g.showMtd) {
      $("gvMTD").textContent = money(g.mtd);
      $("gvMTDL").textContent = "Doanh thu tháng " + g.mtdM + "/" + g.mtdY + " tính đến " + fmtDate(g.mtdEnd);
    }
    var PV = prevSeries(g.days);
    g.days.forEach(function (d, i) { d.pv = PV.rev[i]; });
    g.att.forEach(function (d, i) { d.pv = PV.att[i]; });

    /* Doanh thu */
    $("gvRevTot").textContent = money(g.paid);
    $("gvRevLg").innerHTML = lgd(BR, PV.cur) + lgd(GH, PV.label);
    $("gvChart").innerHTML = chartHTML(g.days, null, null, { prev: PV.rev, prevLabel: PV.label, axis: true, fmtTick: fmtTickM, markToday: true, bare: true, W: small ? 360 : 640 });
    var peak = null; g.days.forEach(function (d) { if (d.v > 0 && (!peak || d.v > peak.v)) peak = d; });
    var nDay = C ? C.days : g.days.length;
    $("gvRevSum").innerHTML = "<div><span>Trung bình ngày</span><b>" + esc(moneyC(Math.round(g.paid / Math.max(1, nDay)))) + "</b></div>" +
      "<div><span>Ngày cao nhất</span><b>" + (peak ? esc(dm(peak.date) + " · " + moneyC(peak.v)) : "–") + "</b></div>" +
      "<div><span>Giá trị bán ra</span><b>" + esc(moneyC(g.amount)) + "</b></div>";

    /* Lượt tập */
    var sc = 0, sp = 0, sf = 0, byW = [0, 0, 0, 0, 0, 0, 0];
    g.att.forEach(function (d) { sc += d.c || 0; sp += d.p || 0; sf += d.f || 0; var dd = parseDate(d.date); if (dd) byW[dd.getDay()] += d.v || 0; });
    var bw = -1; byW.forEach(function (v, i) { if (v > 0 && (bw < 0 || v > byW[bw])) bw = i; });
    $("gvAttBig").textContent = g.attTot + " lượt";
    $("gvAttMeta").innerHTML = lgd(A1, "Lớp " + sc) + lgd(A2, "PT " + sp) + lgd(A3, "Tự do " + sf);
    $("gvAtt").innerHTML = chartAtt(g.att, { axis: true, bare: true, prevLabel: PV.label, W: small ? 360 : 440 });
    $("gvAttSum").innerHTML = "<div><span>Trung bình ngày có tập</span><b>" + (g.attTot ? String(Math.round(g.attTot / Math.max(1, g.attDays) * 10) / 10).replace(".", ",") : "–") + "</b></div>" +
      "<div><span>Đông nhất</span><b>" + (bw >= 0 ? WD[bw] : "–") + "</b></div>";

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
    $("gvCareMeta").textContent = care.length ? care.length + " hội viên" : "";
    $("gvCareAll").hidden = !care.length;
    $("gvCareB").innerHTML = care.length ? care.slice(0, 5).map(function (r) {
      return '<button type="button" class="lrow" data-mid="' + esc(r.id) + '"><span class="av" aria-hidden="true">' + esc(ini(r.name)) + '</span><span class="who"><b>' + esc(r.name) + "</b><span>" + esc([r.phone, r.pack].filter(Boolean).join(" · ") || "–") + "</span></span>" +
        '<span class="chip ' + (r.bad ? "b" : "w") + '">' + esc(r.short || r.reason) + '</span><svg class="go" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + IC.chev + "</svg></button>";
    }).join("") : '<div class="lempty">Không có hội viên nào cần liên hệ.</div>';

    /* Công nợ chưa thu (cùng số với tab Thu – Chi) */
    var debts = SHARED.debts ? SHARED.debts() : [];
    $("gvDebtMeta").textContent = debts.length ? debts.length + " khoản" : "";
    $("gvDebtTot").textContent = debts.length ? money(debts.reduce(function (a9, r) { return a9 + r.owed; }, 0)) : "";
    $("gvDebtB").innerHTML = debts.length ? debts.slice(0, 4).map(function (r) {
      return '<div class="lrow"><span class="who"><b>' + esc(r.who || "–") + "</b><span>" + esc([r.item, r.date ? "bán " + r.date.slice(0, 5) : "", "nợ " + r.days + " ngày"].filter(Boolean).join(" · ")) + "</span></span>" +
        '<span class="amt">' + money(r.owed) + '</span><button type="button" class="gpill" data-dn="' + esc(r.id) + '" aria-label="Ghi đã thu của ' + esc(r.who || "") + '">Ghi thu</button></div>';
    }).join("") + (debts.length > 4 ? '<button type="button" class="lrow" id="gvDebtAll"><span class="who"><span>Xem tất cả ' + debts.length + " khoản</span></span></button>" : "")
      : '<div class="lempty">Không còn khoản nợ nào.</div>';

    /* Kho và sao lưu */
    var out9 = 0, neg9 = 0;
    (SHARED.items ? SHARED.items() : []).forEach(function (i) { if (i.stock == null) return; if (i.stock === 0) out9++; else if (i.stock < 0) neg9++; });
    var last9 = 0; try { last9 = +localStorage.getItem("pt_lastbak_v1") || 0; } catch (e9) {}
    var bd = last9 ? Math.floor((Date.now() - last9) / 86400000) : null;
    $("gvStrip").innerHTML = '<button type="button" id="gvGoWh"><span>Hàng đã hết</span><b>' + (out9 + neg9) + " mặt hàng</b></button>" +
      '<button type="button" id="gvBak" class="' + (bd == null || bd >= 7 ? "warn" : "") + '" title="Tải file sao lưu"><span>Sao lưu gần nhất</span><b>' + (bd == null ? "Chưa có" : bd === 0 ? "Hôm nay" : bd + " ngày trước") + "</b></button>";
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
    if (e.target.closest("#gvBak")) { if (SHARED.doBackup) { var r9 = SHARED.doBackup(); if (r9 && r9.then) r9.then(function () { renderGV(); }); } return; }
    if ((b = e.target.closest(".kpi"))) b.classList.toggle("exact");
  });
  /* đóng hộp thoại (vd. vừa ghi thu nợ) thì tính lại Tổng quan */
  if (window.MutationObserver) new MutationObserver(function () { if ($("ov").hidden && !$("tab-gv").hidden) renderGV(); }).observe($("ov"), { attributes: true, attributeFilter: ["hidden"] });
  var gvRsT = null, gvRsW = window.innerWidth < 900;
  window.addEventListener("resize", function () { clearTimeout(gvRsT); gvRsT = setTimeout(function () { var s9 = window.innerWidth < 900; if (s9 !== gvRsW) { gvRsW = s9; if (!$("tab-gv").hidden) renderGV(); } }, 200); });
