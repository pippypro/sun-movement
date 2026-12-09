/* Lớp nối Firebase cho bản chạy trên GitHub Pages.
   App gốc chỉ biết kho của claude.ai: db.doc(path).get() / .set(data) và db.collection(name).get().
   File này dựng đúng giao diện đó trên Firestore và lo phần đăng nhập Google.
   Dữ liệu nằm dưới spaces/<khu>/<nhóm>/<mã>: khu "main" là dữ liệu thật, "test" (mở bằng ?space=test) là khu thử. */
import { initializeApp } from 'https://www.gstatic.com/firebasejs/__FBV__/firebase-app.js';
import { getAuth, GoogleAuthProvider, onAuthStateChanged, signInWithPopup, signOut } from 'https://www.gstatic.com/firebasejs/__FBV__/firebase-auth.js';
import { getFirestore, doc, collection, query, where, getDocFromServer, getDocsFromServer, setDoc, writeBatch, serverTimestamp, Timestamp } from 'https://www.gstatic.com/firebasejs/__FBV__/firebase-firestore.js';

const T = window.__sm;
const app = initializeApp(__FBCONFIG__);
const auth = getAuth(app);
const fs = getFirestore(app);
const BASE = 'spaces/' + T.space + '/';
const ref = (p) => doc(fs, BASE + p);

function fail(e) {
  if (e && e.code === 'permission-denied') T.gate('denied', auth.currentUser && auth.currentUser.email);
  throw e;
}
/* Firestore không nhận undefined: bỏ các khoá đó. */
function clean(v) {
  if (Array.isArray(v)) return v.map((x) => (x === undefined ? null : clean(x)));
  if (!v || typeof v !== 'object') return v;
  const o = {};
  for (const k of Object.keys(v)) if (v[k] !== undefined) o[k] = clean(v[k]);
  return o;
}

/* ---------- document lớn ----------
   Một document Firestore tối đa 1 MiB. App có vài document chứa cả một khối JSON (bản chụp hằng ngày, khối cũ),
   có thể vượt mức đó khi dữ liệu nhiều lên. Trường json dài hơn PART ký tự được cắt thành nhiều phần:
   phần đầu nằm ở document chính (kèm _parts = số phần), các phần sau ở <mã>~1, <mã>~2... Khi đọc thì ghép lại. */
const PART = 250000;
function splitJson(j) {
  const out = [];
  let i = 0;
  while (i < j.length) {
    let e = Math.min(i + PART, j.length);
    /* không cắt giữa một cặp ký tự ghép (emoji...) */
    if (e < j.length) { const c = j.charCodeAt(e); if (c >= 0xDC00 && c <= 0xDFFF) e--; }
    out.push(j.slice(i, e));
    i = e;
  }
  return out;
}

/* ---------- bản sao trên máy của từng nhóm ----------
   Đọc cả một nhóm (hội viên, lịch sử buổi tập...) tốn một lượt đọc cho mỗi bản ghi, mà gói miễn phí chỉ có 50.000 lượt mỗi ngày.
   Vì vậy mỗi bản ghi mang dấu thời gian máy chủ _t, máy giữ một bản sao của nhóm trong IndexedDB và mỗi lần chỉ hỏi máy chủ
   các bản ghi có _t mới hơn lần trước. Lần đầu (hoặc khi bản sao bị xoá) thì đọc cả nhóm. */
const OVERLAP = 10000;
const IDB_NAME = 'sm-mirror-' + T.space;
let idbP = null;
function idb() {
  if (!idbP) idbP = new Promise((res) => {
    try {
      const r = indexedDB.open(IDB_NAME, 1);
      r.onupgradeneeded = () => { r.result.createObjectStore('col'); };
      r.onsuccess = () => res(r.result);
      r.onerror = () => res(null);
      r.onblocked = () => res(null);
    } catch (e) { res(null); }
  });
  return idbP;
}
function idbGet(k) {
  return idb().then((d) => (d ? new Promise((res) => {
    try { const q = d.transaction('col').objectStore('col').get(k); q.onsuccess = () => res(q.result || null); q.onerror = () => res(null); } catch (e) { res(null); }
  }) : null));
}
function idbPut(k, v) {
  return idb().then((d) => { if (d) { try { d.transaction('col', 'readwrite').objectStore('col').put(v, k); } catch (e) {} } });
}
function idbClear() {
  return idb().then((d) => { if (d) { try { d.transaction('col', 'readwrite').objectStore('col').clear(); } catch (e) {} } });
}
const cols = {};
function colState(name) {
  if (!cols[name]) cols[name] = idbGet(name).then((v) => ({ last: (v && v.last) || 0, docs: (v && v.docs) || {}, busy: Promise.resolve() }));
  return cols[name];
}
async function colGet(name) {
  const c = await colState(name);
  const run = c.busy.then(async () => {
    const all = collection(fs, BASE + name);
    const q = c.last ? query(all, where('_t', '>', Timestamp.fromMillis(c.last - OVERLAP))) : all;
    const qs = await getDocsFromServer(q);
    let last = c.last, n = 0;
    qs.forEach((s) => {
      const d = s.data();
      const t = d._t && d._t.toMillis ? d._t.toMillis() : 0;
      if (t > last) last = t;
      delete d._t;
      c.docs[s.id] = d; n++;
    });
    c.last = last;
    if (n) idbPut(name, { last: c.last, docs: c.docs });
    return { docs: Object.keys(c.docs).filter((id) => !c.docs[id]._part).map((id) => ({ id: id, data: () => Object.assign({}, c.docs[id]) })) };
  });
  c.busy = run.then(() => {}, () => {});
  return run;
}

async function docGet(path) {
  const id = path.slice(path.indexOf('/') + 1);
  const s = await getDocFromServer(ref(path));
  if (!s.exists()) return { id: id, exists: false, data: () => undefined };
  const d = s.data();
  delete d._t;
  if (d._parts > 1) {
    const rest = [];
    for (let i = 1; i < d._parts; i++) rest.push(getDocFromServer(ref(path + '~' + i)));
    const got = await Promise.all(rest);
    d.json = (d.json || '') + got.map((r) => ((r.exists() && r.data().json) || '')).join('');
  }
  delete d._parts;
  return { id: id, exists: true, data: () => d };
}
async function docSet(path, data) {
  const name = path.slice(0, path.indexOf('/')), id = path.slice(name.length + 1);
  const d = clean(data);
  const j = typeof d.json === 'string' ? d.json : '';
  if (j.length > PART) {
    const parts = splitJson(j);
    const main = Object.assign({}, d, { json: parts[0], _parts: parts.length, _t: serverTimestamp() });
    if (j.length <= PART * 8) {
      /* ghi tất cả các phần trong một lần: hoặc cùng thành công, hoặc không phần nào đổi */
      const b = writeBatch(fs);
      for (let i = 1; i < parts.length; i++) b.set(ref(path + '~' + i), { _part: i, json: parts[i], _t: serverTimestamp() });
      b.set(ref(path), main);
      await b.commit();
    } else {
      for (let i = 1; i < parts.length; i++) await setDoc(ref(path + '~' + i), { _part: i, json: parts[i], _t: serverTimestamp() });
      await setDoc(ref(path), main);
    }
  } else {
    await setDoc(ref(path), Object.assign({}, d, { _t: serverTimestamp() }));
  }
  if (cols[name]) { const c = await cols[name]; c.docs[id] = d; }
}

const db = {
  doc(path) {
    return {
      get: () => docGet(path).catch(fail),
      set: (data) => docSet(path, data).catch(fail)
    };
  },
  collection(name) {
    return { get: () => colGet(name).catch(fail) };
  }
};
T.db = db;

let opened = false;
onAuthStateChanged(auth, (user) => {
  if (!user) { if (opened) location.reload(); else T.gate('signin'); return; }
  if (opened) return;
  T.gate('loading');
  /* đọc thử một document để biết tài khoản này có được quy tắc bảo mật cho vào không */
  getDocFromServer(ref('app/meta')).then(() => {
    opened = true;
    T.account = user.email || '';
    T.gate('open');
    T.ready(db);
  }, (e) => {
    if (e && e.code === 'permission-denied') T.gate('denied', user.email);
    else T.gate('error');
  });
}, () => T.gate('error'));

let busy = false;
T.signIn = () => {
  if (busy) return;
  busy = true;
  const p = new GoogleAuthProvider();
  p.setCustomParameters({ prompt: 'select_account' });
  signInWithPopup(auth, p).then(() => { busy = false; }, (e) => {
    busy = false;
    const c = e && e.code;
    if (c === 'auth/popup-closed-by-user' || c === 'auth/cancelled-popup-request') return;
    T.gate('signin', null, c === 'auth/popup-blocked' ? 'Trình duyệt đang chặn cửa sổ đăng nhập. Hãy cho phép cửa sổ bật lên rồi thử lại.' : c === 'auth/unauthorized-domain' ? 'Địa chỉ trang này chưa được thêm vào Authorized domains của Firebase.' : 'Chưa đăng nhập được, hãy thử lại.');
  });
};
T.signOut = () => signOut(auth).then(() => { if (!opened) T.gate('signin'); });
T.clearMirror = idbClear;
