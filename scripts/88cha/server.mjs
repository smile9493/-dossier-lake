// 88查 sidecar HTTP 服务（compose 服务 cha88）
//   GET  /healthz        → {ok}
//   GET  /status         → {logged_in}
//   GET  /login/qr       → 登录二维码 PNG（弹层 iframe 截图，微信扫码）
//   GET  /login/status   → {logged_in, modal_open}
//   GET|POST /query      → 企业检索 JSON（q 参数或 {"q":"..."}）
import http from "http";
import { launchBrowser, newPage, attachCapture, checkLogin, queryOne, openLoginQr } from "./lib.mjs";

const PORT = Number(process.env.CHA88_PORT || 8866);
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
    const r = await withLock(async () => {
      await ensurePage();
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
