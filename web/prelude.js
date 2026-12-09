/* Chạy trước app gốc: dựng chỗ chờ cho kho dữ liệu (app chờ tới khi đăng nhập xong) và điều khiển màn hình đăng nhập. */
(function () {
  var q = '';
  try { q = new URLSearchParams(location.search).get('space') || ''; } catch (e) {}
  var T = window.__sm = { space: q === 'test' ? 'test' : 'main', account: '' };
  var done;
  T.dbReady = new Promise(function (res) { done = res; });
  T.ready = function (db) { done(db); };
  /* App giữ một bản dữ liệu trong localStorage của trình duyệt. Khu thử dùng bộ khoá riêng (tiền tố "test:")
     để dữ liệu thử không bao giờ lẫn vào dữ liệu thật trên cùng một máy. */
  var P = T.space === 'test' ? 'test:' : '';
  window.__ls = {
    getItem: function (k) { return localStorage.getItem(P + k); },
    setItem: function (k, v) { localStorage.setItem(P + k, v); },
    removeItem: function (k) { localStorage.removeItem(P + k); }
  };
  function el(id) { return document.getElementById(id); }
  /* Trình duyệt nhúng của app chat: Google chặn đăng nhập ở đây nên chỉ hướng dẫn mở bằng trình duyệt thật. */
  T.inApp = /FBAN|FBAV|FB_IAB|FBIOS|Messenger|Instagram|Zalo|MicroMessenger|TikTok|BytedanceWebview|\bLine\//i.test(navigator.userAgent || '');
  function copyUrl(btn) {
    function ok() { btn.textContent = 'Đã sao chép'; setTimeout(function () { btn.textContent = 'Sao chép địa chỉ'; }, 2000); }
    function old() { var i = document.createElement('input'); i.value = location.href; document.body.appendChild(i); i.select(); try { document.execCommand('copy'); ok(); } catch (e) {} document.body.removeChild(i); }
    try { navigator.clipboard.writeText(location.href).then(ok, old); } catch (e) { old(); }
  }
  var state = 'loading';
  T.gate = function (st, email, msg) {
    state = st;
    var g = el('gate'); if (!g) return;
    g.hidden = st === 'open'; g.setAttribute('data-state', st);
    var inApp = st === 'signin' && T.inApp;
    el('gateCopy').hidden = !inApp;
    el('gateText').textContent = inApp ? 'Hãy mở trang này bằng Safari hoặc Chrome.' : st === 'signin' ? 'Quản lý phòng tập.' : st === 'denied' ? 'Tài khoản ' + (email || 'này') + ' chưa được cấp quyền.' : st === 'error' ? 'Chưa kết nối được. Kiểm tra mạng rồi tải lại trang.' : 'Đang mở.';
    el('gateIn').hidden = st !== 'signin' || inApp;
    el('gateOut').hidden = st !== 'denied';
    el('gateReload').hidden = st !== 'error';
    el('gateMsg').hidden = !msg; el('gateMsg').textContent = msg || '';
    var a = el('acctBtn'); if (a) a.title = T.account ? 'Đăng xuất ' + T.account : 'Đăng xuất';
  };
  /* thư viện Firebase không tải được (mất mạng, bị chặn) thì lớp nối không chạy: báo sau 15 giây */
  setTimeout(function () { if (state === 'loading') T.gate('error'); }, 15000);
  document.addEventListener('click', function (e) {
    var t = e.target.closest ? e.target.closest('#gateIn, #gateOut, #gateReload, #gateCopy, #acctBtn') : null;
    if (!t) return;
    if (t.id === 'gateCopy') { copyUrl(t); return; }
    if (t.id === 'gateIn') { if (T.signIn) T.signIn(); return; }
    if (t.id === 'gateReload') { location.reload(); return; }
    if (t.id === 'acctBtn') {
      var pend = false;
      try { pend = typeof SHARED !== 'undefined' && SHARED.hasPending && SHARED.hasPending(); } catch (er) {}
      if (!confirm(pend ? 'Còn thay đổi chưa lưu lên kho. Bấm "Lưu ngay" trước khi đăng xuất, nếu không các thay đổi này chỉ nằm trên máy này.\n\nVẫn đăng xuất?' : 'Đăng xuất khỏi ' + (T.account || 'tài khoản này') + '?')) return;
    }
    if (T.signOut) T.signOut();
  });
  document.addEventListener('DOMContentLoaded', function () { if (T.space === 'test') el('spaceBadge').hidden = false; });
})();
