// 88查 sidecar HTTP 服务（compose 服务 cha88）
//   GET  /healthz        → {ok}
//   GET  /status         → {logged_in}
//   GET  /login          → 登录页（手机号登录表单 + 扫码 tab 实时预览 + 状态轮询）
//   POST /login/send     → {phone} 填手机号并发验证码（可能触发滑块）
//   POST /login/sms      → {code} 填验证码并提交登录
//   GET  /login/qr       → 切到扫码登录 tab，返回当前画面 PNG
//   GET  /login/frame    → 登录页实时画面（预览轮询用）
//   GET  /login/refresh  → 重新加载登录页并回到扫码 tab（换码）
//   GET  /login/status   → {logged_in, modal_open}；?force=1 强制复核
//   GET|POST /query      → 企业检索 JSON（q 参数或 {"q":"..."}）
import http from "http";
import {
  BASE, launchBrowser, newPage, attachCapture, checkLogin, queryOne,
  openLoginPage, sendSms, submitSms, showQrTab, screenshotLogin,
} from "./lib.mjs";

const PORT = Number(process.env.CHA88_PORT || 8866);

const LOGIN_HTML = `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<title>88查 · 账号登录</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{font-family:system-ui,-apple-system,"Segoe UI","Microsoft YaHei",sans-serif;background:#f6f7f4;color:#22312a;display:flex;justify-content:center;padding:36px 16px;margin:0}
.card{width:520px;background:#fff;border:1px solid #dfe5dd;border-radius:14px;box-shadow:0 8px 24px rgba(30,60,40,.08);padding:20px 22px}
h1{font-size:18px;margin:0 0 6px}
.muted{color:#7b8a80;font-size:13px;line-height:1.6}
.tabs{display:flex;gap:8px;margin:14px 0}
.tab{flex:1;padding:9px;text-align:center;border:1px solid #cdd8ce;border-radius:9px;cursor:pointer;font-size:14px;background:#fff}
.tab.on{background:#2f6b4f;border-color:#2f6b4f;color:#fff}
.panel{display:none}.panel.on{display:block}
label{font-size:13px;color:#5d6d63;display:block;margin:10px 0 4px}
input{width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid #cdd8ce;border-radius:9px;font-size:14px;outline:none}
input:focus{border-color:#2f6b4f}
.row{display:flex;gap:10px;margin-top:12px}
button{flex:1;padding:10px 12px;border:1px solid #cdd8ce;background:#fff;border-radius:9px;cursor:pointer;font-size:14px}
button.primary{background:#2f6b4f;border-color:#2f6b4f;color:#fff}
button:disabled{opacity:.55;cursor:not-allowed}
img.screen{width:100%;border-radius:10px;border:1px solid #eef1ec;background:#fafbf8;display:block;margin-top:10px;min-height:240px;object-fit:contain}
.state{font-size:13px;margin-top:12px;min-height:18px;color:#5d6d63}
.state.ok{color:#2f6b4f;font-weight:600}.state.warn{color:#a17739}
.tip{font-size:12.5px;color:#7b8a80;line-height:1.6;margin-top:10px}
</style></head><body>
<div class="card">
  <h1>88查账号登录</h1>
  <div class="muted">登录态保存在 data/88cha-profile，容器重建不丢。手机号登录需接收短信验证码。</div>

  <div class="tabs">
    <div class="tab on" id="tab-phone">手机号登录</div>
    <div class="tab" id="tab-qr">扫码登录</div>
  </div>

  <div class="panel on" id="panel-phone">
    <label>手机号</label>
    <input id="phone" placeholder="请输入手机号" autocomplete="tel">
    <div class="row">
      <button id="send">获取验证码</button>
    </div>
    <label>短信验证码</label>
    <input id="code" placeholder="请输入验证码" autocomplete="one-time-code">
    <div class="row">
      <button id="submit" class="primary">登录</button>
    </div>
    <div class="tip">88查 没有账号密码通道；账号即手机号。若点「获取验证码」出现滑块/安全验证，需用宿主 CLI（--headed）人工过。</div>
  </div>

  <div class="panel" id="panel-qr">
    <img class="screen" id="screen" alt="登录页实时画面（扫码 tab）">
    <div class="row">
      <button id="refresh">换一张二维码</button>
    </div>
    <div class="tip">这是浏览器内的实时画面；二维码过期时点「换一张」。扫码后本页自动检测登录。</div>
  </div>

  <div class="state" id="state"></div>
</div>
<script>
let logged = false, frameTimer = null, fails = 0;
const $ = (id) => document.getElementById(id);
const setState = (t, c) => { const s = $('state'); s.textContent = t || ''; s.className = 'state' + (c ? ' ' + c : ''); };
const post = (path, body) => fetch(path, { method: 'POST', cache: 'no-store', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) }).then(r => r.json());

function stopLoops() { if (frameTimer) { clearInterval(frameTimer); frameTimer = null; } }
function onLoggedIn() {
  if (logged) return;
  logged = true;
  setState('✅ 已登录成功，可以关闭本页去查询了', 'ok');
  stopLoops();
  setTimeout(() => location.reload(), 8000);
}

async function pollStatus(force) {
  if (logged) return;
  try {
    const j = await (await fetch('/login/status' + (force ? '?force=1' : ''), { cache: 'no-store' })).json();
    if (j.logged_in) return onLoggedIn();
    if (force) setState('还没检测到登录：请确认验证码/手机端确认后重试', 'warn');
  } catch (e) {}
}

async function loadQr() {
  setState('正在打开扫码登录…');
  try {
    const r = await fetch('/login/qr?ts=' + Date.now(), { cache: 'no-store' });
    if ((r.headers.get('content-type') || '').includes('image')) {
      $('screen').src = URL.createObjectURL(await r.blob());
      setState('等待扫码…');
      startFrames();
    } else {
      const j = await r.json();
      setState('打开扫码 tab 失败：' + (j.error || '未知错误'), 'warn');
    }
  } catch (e) { setState('连接 sidecar 失败', 'warn'); }
}

function startFrames() {
  if (frameTimer) return;
  frameTimer = setInterval(async () => {
    if (logged) return stopLoops();
    try {
      const r = await fetch('/login/frame?ts=' + Date.now(), { cache: 'no-store' });
      if (r.ok && (r.headers.get('content-type') || '').includes('image')) {
        $('screen').src = URL.createObjectURL(await r.blob()); fails = 0;
      } else if (++fails >= 4) { fails = 0; loadQr(); }
    } catch (e) { if (++fails >= 4) { fails = 0; loadQr(); } }
  }, 2000);
}

function switchTab(qr) {
  $('tab-phone').classList.toggle('on', !qr);
  $('tab-qr').classList.toggle('on', qr);
  $('panel-phone').classList.toggle('on', !qr);
  $('panel-qr').classList.toggle('on', qr);
  if (qr) loadQr(); else stopLoops();
}

$('tab-phone').onclick = () => switchTab(false);
$('tab-qr').onclick = () => switchTab(true);
$('refresh').onclick = () => loadQr();
$('send').onclick = async () => {
  const phone = ($('phone').value || '').trim();
  if (!/^1\\d{10}$/.test(phone)) return setState('请输入 11 位手机号', 'warn');
  $('send').disabled = true; setState('正在发送验证码…');
  try {
    const j = await post('/login/send', { phone });
    setState(j.ok ? '验证码已发送，请注意查收短信' : ('发送失败：' + (j.error || '未知')), j.ok ? '' : 'warn');
  } catch (e) { setState('请求失败', 'warn'); }
  finally { setTimeout(() => { $('send').disabled = false; }, 30000); }
};
$('submit').onclick = async () => {
  const code = ($('code').value || '').trim();
  if (!code) return setState('请输入短信验证码', 'warn');
  $('submit').disabled = true; setState('正在登录…');
  try {
    const j = await post('/login/sms', { code });
    if (j.logged_in) return onLoggedIn();
    setState(j.error || '登录未成功', 'warn');
  } catch (e) { setState('请求失败', 'warn'); }
  finally { $('submit').disabled = false; }
};
setInterval(() => pollStatus(false), 3000);
pollStatus(false);
</script>
</body></html>`;

let browser = null, page = null, cap = null;
let loginOpen = false;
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
  res.writeHead(code, { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" });
  res.end(JSON.stringify(obj));
}

async function readBody(req) {
  if (req.method !== "POST") return {};
  const chunks = [];
  for await (const c of req) chunks.push(c);
  try { return JSON.parse(Buffer.concat(chunks).toString("utf8") || "{}"); } catch { return {}; }
}

async function handle(req, res) {
  const u = new URL(req.url, "http://x");
  const path = u.pathname;

  if (path === "/healthz") return json(res, 200, { ok: true });

  if (path === "/status") {
    const r = await withLock(async () => {
      await ensurePage();
      if (loginOpen || cap.loggedIn !== null) return { logged_in: !!cap.loggedIn };
      const st = await checkLogin(page, cap);
      return { logged_in: st.logged_in };
    });
    return json(res, 200, r);
  }

  if (path === "/login") {
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" });
    return res.end(LOGIN_HTML);
  }

  if (path === "/login/send" && req.method === "POST") {
    const body = await readBody(req);
    const phone = String(body.phone || "").trim();
    if (!/^1\d{10}$/.test(phone)) return json(res, 400, { ok: false, error: "手机号须为 11 位" });
    const r = await withLock(async () => {
      await ensurePage();
      await openLoginPage(page);
      loginOpen = true;
      return sendSms(page, phone);
    });
    return json(res, 200, r);
  }

  if (path === "/login/sms" && req.method === "POST") {
    const body = await readBody(req);
    const code = String(body.code || "").trim();
    if (!code) return json(res, 400, { ok: false, error: "缺少验证码" });
    const r = await withLock(async () => {
      await ensurePage();
      const out = await submitSms(page, cap, code);
      if (out.logged_in) loginOpen = false;
      return out;
    });
    return json(res, 200, r);
  }

  if (path === "/login/qr") {
    const r = await withLock(async () => {
      await ensurePage();
      await openLoginPage(page);
      await showQrTab(page);
      await new Promise((r2) => setTimeout(r2, 2500)); // 等二维码渲染
      loginOpen = true;
      const png = await screenshotLogin(page);
      return png ? { ok: true, png } : { ok: false, error: "截图失败" };
    });
    if (!r.ok) return json(res, 200, { ok: false, error: r.error });
    res.writeHead(200, { "Content-Type": "image/png", "Cache-Control": "no-store" });
    return res.end(r.png);
  }

  if (path === "/login/frame") {
    const r = await withLock(async () => {
      await ensurePage();
      if (!loginOpen) return { ok: false };
      const png = await screenshotLogin(page);
      return png ? { ok: true, png } : { ok: false };
    });
    if (!r.ok) return json(res, 200, { ok: false, need_qr: true });
    res.writeHead(200, { "Content-Type": "image/png", "Cache-Control": "no-store" });
    return res.end(r.png);
  }

  if (path === "/login/refresh") {
    const r = await withLock(async () => {
      await ensurePage();
      await openLoginPage(page);
      await showQrTab(page);
      await new Promise((r2) => setTimeout(r2, 2500));
      loginOpen = true;
      return { ok: true };
    });
    return json(res, 200, r);
  }

  if (path === "/login/status") {
    const force = u.searchParams.get("force") === "1";
    const r = await withLock(async () => {
      await ensurePage();
      if (force && loginOpen) {
        loginOpen = false;
        await page.goto(BASE + "/search", { waitUntil: "networkidle2", timeout: 45000 }).catch(() => {});
        const st = await checkLogin(page, cap);
        return { logged_in: st.logged_in, modal_open: false, checked: true };
      }
      if (!loginOpen && cap.loggedIn === null) await checkLogin(page, cap);
      const logged = !!cap.loggedIn;
      if (logged) loginOpen = false;
      return { logged_in: logged, modal_open: loginOpen };
    });
    return json(res, 200, r);
  }

  if (path === "/query" && (req.method === "GET" || req.method === "POST")) {
    let q = u.searchParams.get("q") || "";
    if (req.method === "POST") {
      const body = await readBody(req);
      q = body.q || q;
    }
    if (!String(q).trim()) return json(res, 400, { ok: false, error: "缺少 q" });
    const r = await withLock(async () => {
      await ensurePage();
      return queryOne(page, cap, String(q).trim());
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
