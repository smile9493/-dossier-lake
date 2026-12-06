// 88查 sidecar HTTP 服务（compose 服务 cha88）
//   GET  /healthz        → {ok}
//   GET  /status         → {logged_in}
//   GET  /login          → 登录页（实时预览 + 状态轮询 + 刷新按钮）
//   GET  /login/qr       → 打开登录弹层并返回二维码 PNG
//   GET  /login/frame    → 仅截取当前登录 iframe（登录页每 2s 刷新用）
//   GET  /login/refresh  → 重新打开登录弹层（换新二维码）
//   GET  /login/status   → {logged_in, modal_open}
//   GET|POST /query      → 企业检索 JSON（q 参数或 {"q":"..."}）
import http from "http";
import { launchBrowser, newPage, attachCapture, checkLogin, queryOne, openLoginQr, captureLoginFrame } from "./lib.mjs";

const PORT = Number(process.env.CHA88_PORT || 8866);

const LOGIN_HTML = `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<title>88查 · 账号登录</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{font-family:system-ui,-apple-system,"Segoe UI","Microsoft YaHei",sans-serif;background:#f6f7f4;color:#22312a;display:flex;justify-content:center;padding:40px 16px;margin:0}
.card{width:460px;background:#fff;border:1px solid #dfe5dd;border-radius:14px;box-shadow:0 8px 24px rgba(30,60,40,.08);padding:20px 22px}
h1{font-size:18px;margin:0 0 6px}
.muted{color:#7b8a80;font-size:13px;line-height:1.6}
.qr{width:100%;border-radius:10px;border:1px solid #eef1ec;background:#fafbf8;display:block;min-height:300px;object-fit:contain}
.row{display:flex;gap:10px;margin-top:14px}
button{flex:1;padding:9px 12px;border:1px solid #cdd8ce;background:#fff;border-radius:9px;cursor:pointer;font-size:14px}
button.primary{background:#2f6b4f;border-color:#2f6b4f;color:#fff}
.state{font-size:13px;margin-top:12px;min-height:18px}
.state.ok{color:#2f6b4f;font-weight:600}
.state.warn{color:#a17739}
.steps{font-size:12.5px;color:#5d6d63;line-height:1.7;margin:10px 0 0;padding-left:18px}
</style></head><body>
<div class="card">
  <h1>88查账号登录</h1>
  <div class="muted">微信扫一扫登录。登录态保存在 data/88cha-profile，容器重建不丢。</div>
  <img id="qr" class="qr" src="/login/qr" alt="登录二维码">
  <div class="row">
    <button id="refresh">换一张二维码</button>
    <button id="check" class="primary">我已完成扫码</button>
  </div>
  <div id="state" class="state">二维码加载中…</div>
  <ol class="steps">
    <li>手机微信「扫一扫」扫描上方二维码</li>
    <li>在手机端确认登录</li>
    <li>本页自动检测，变绿即完成；若一直未变，点「我已完成扫码」</li>
  </ol>
</div>
<script>
let logged = false, frameTimer = null, fails = 0;
const $ = (id) => document.getElementById(id);
function setState(text, cls) { const s = $('state'); s.textContent = text; s.className = 'state' + (cls ? ' ' + cls : ''); }
async function onLoggedIn() {
  if (logged) return;
  logged = true;
  setState('✅ 已登录成功，可以关闭本页去查询了', 'ok');
  $('qr').style.opacity = .35;
  stopFrame();
  setTimeout(() => { location.reload(); }, 8000);
}
async function pollStatus(force) {
  if (logged) return;
  try {
    const r = await fetch('/login/status' + (force ? '?force=1' : ''), { cache: 'no-store' });
    const j = await r.json();
    if (j.logged_in) return onLoggedIn();
    if (force) setState('还没检测到登录，请确认手机端已确认；稍后可再试', 'warn');
  } catch (e) {}
}
async function refreshFrame() {
  if (logged) return;
  try {
    const r = await fetch('/login/frame?ts=' + Date.now(), { cache: 'no-store' });
    if (r.ok && (r.headers.get('content-type') || '').includes('image')) {
      const b = await r.blob();
      $('qr').src = URL.createObjectURL(b);
      fails = 0;
      setState('等待扫码…');
    } else if (++fails >= 3) { await reOpen(); fails = 0; }
  } catch (e) { if (++fails >= 3) { await reOpen(); fails = 0; } }
}
async function reOpen() {
  setState('正在获取新二维码…');
  try { await fetch('/login/refresh', { cache: 'no-store' }); } catch (e) {}
  $('qr').src = '/login/qr?ts=' + Date.now();
}
function stopFrame() { if (frameTimer) { clearInterval(frameTimer); frameTimer = null; } }
$('refresh').onclick = () => { fails = 0; reOpen(); };
$('check').onclick = () => pollStatus(true);
setInterval(() => pollStatus(false), 3000);
pollStatus(false);
setTimeout(() => { frameTimer = setInterval(refreshFrame, 2000); }, 1500);
</script>
</body></html>`;

let browser = null, page = null, cap = null;
let modalOpen = false;
let lock = Promise.resolve();
const withLock = (fn) => {
  const p = lock.then(fn, fn);
  lock = p.catch(() => {}); // 保证队列不因单个任务失败卡死
  return p;
};

async function ensurePage() {
  if (page) return;
  browser = await launchBrowser({ headless: true });
  page = await newPage(browser);
  cap = attachCapture(page);
}

function json(res, code, obj) {
  const body = JSON.stringify(obj);
  res.writeHead(code, { "Content-Type": "application/json; charset=utf-8" });
  res.end(body);
}

async function handle(req, res) {
  const u = new URL(req.url, "http://x");
  const path = u.pathname;

  if (path === "/healthz") return json(res, 200, { ok: true });

  if (path === "/status") {
    const r = await withLock(async () => {
      await ensurePage();
      if (modalOpen || cap.loggedIn !== null) return { logged_in: !!cap.loggedIn };
      const st = await checkLogin(page, cap);
      return { logged_in: st.logged_in };
    });
    return json(res, 200, r);
  }

  if (path === "/login") {
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" });
    return res.end(LOGIN_HTML);
  }

  if (path === "/login/frame") {
    const r = await withLock(async () => {
      await ensurePage();
      if (!modalOpen) return { ok: false };
      const png = await captureLoginFrame(page);
      return png ? { ok: true, png } : { ok: false };
    });
    if (!r.ok) return json(res, 200, { ok: false, need_qr: true });
    res.writeHead(200, { "Content-Type": "image/png", "Cache-Control": "no-store" });
    return res.end(r.png);
  }

  if (path === "/login/refresh") {
    const r = await withLock(async () => {
      await ensurePage();
      modalOpen = false;
      await page.keyboard.press("Escape").catch(() => {});
      const qr = await openLoginQr(page);
      modalOpen = !!qr.ok;
      return { ok: !!qr.ok, error: qr.error };
    });
    return json(res, 200, r);
  }

  if (path === "/login/qr") {
    const r = await withLock(async () => {
      await ensurePage();
      modalOpen = true;
      const qr = await openLoginQr(page);
      if (!qr.ok) modalOpen = false;
      return qr;
    });
    if (!r.ok) return json(res, 200, { ok: false, error: r.error });
    res.writeHead(200, { "Content-Type": "image/png", "Cache-Control": "no-store" });
    return res.end(r.png);
  }

  if (path === "/login/status") {
    const force = u.searchParams.get("force") === "1";
    const r = await withLock(async () => {
      await ensurePage();
      if (force && modalOpen) {
        // 用户点「我已完成扫码」：收弹层后导航复核（会先确认登录态再返回）
        modalOpen = false;
        await page.keyboard.press("Escape").catch(() => {});
        const st = await checkLogin(page, cap);
        return { logged_in: st.logged_in, modal_open: false, checked: true };
      }
      // 弹层打开时被动读取（不导航，避免二维码失效）；已登录则收弹层
      if (!modalOpen && cap.loggedIn === null) await checkLogin(page, cap);
      const logged = !!cap.loggedIn;
      if (logged && modalOpen) {
        modalOpen = false;
        await page.keyboard.press("Escape").catch(() => {});
      }
      return { logged_in: logged, modal_open: modalOpen };
    });
    return json(res, 200, r);
  }

  if (path === "/query" && (req.method === "GET" || req.method === "POST")) {
    let q = u.searchParams.get("q") || "";
    if (req.method === "POST") {
      const chunks = [];
      for await (const c of req) chunks.push(c);
      try { q = JSON.parse(Buffer.concat(chunks).toString("utf8")).q || q; } catch {}
    }
    if (!q.trim()) return json(res, 400, { ok: false, error: "缺少 q" });
    const r = await withLock(async () => {
      await ensurePage();
      return queryOne(page, cap, q.trim());
    });
    if (r.captcha) return json(res, 200, { ok: false, ...r, error: "触发滑块/安全验证，需人工处理" });
    return json(res, 200, { ok: true, ...r });
  }

  return json(res, 404, { ok: false, error: "unknown path" });
}

http.createServer((req, res) => {
  handle(req, res).catch((e) => json(res, 500, { ok: false, error: String(e).slice(0, 300) }));
}).listen(PORT, "0.0.0.0", () => console.log(`cha88 sidecar listening :${PORT}`));

for (const sig of ["SIGTERM", "SIGINT"]) {
  process.on(sig, async () => {
    try { await browser?.close(); } catch {}
    process.exit(0);
  });
}
