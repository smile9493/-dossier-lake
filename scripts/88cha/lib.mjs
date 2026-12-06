// 88查共享逻辑：CLI（88cha.mjs）与 sidecar 服务（server.mjs）共用
import fs from "fs";
import os from "os";
import path from "path";
import puppeteer from "puppeteer-core";

export const BASE = "https://88cha.com";
export const DEFAULT_PROFILE = path.join(os.homedir(), ".dossier-lake", "88cha-profile");

const CHROME_CANDIDATES = [
  process.env.CHROME_PATH,
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
  "/usr/bin/chromium",
  "/usr/bin/chromium-browser",
  "/usr/bin/google-chrome",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
].filter(Boolean);

export function findChrome() {
  for (const p of CHROME_CANDIDATES) {
    try { if (fs.existsSync(p)) return p; } catch {}
  }
  return null;
}

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export async function waitFor(fn, timeoutMs, stepMs = 400) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    if (fn()) return true;
    await sleep(stepMs);
  }
  return false;
}

// SSE 响应无 charset 时整段被按 latin1 解码：先按原样解析 JSON，再只修复文本值
export function fixMojibake(s) {
  if (/[ÃÂèåéæç]/.test(s) && !/[\u4e00-\u9fa5]/.test(s)) {
    try {
      const t = Buffer.from(s, "latin1").toString("utf8");
      if (/[\u4e00-\u9fa5]/.test(t)) return t;
    } catch {}
  }
  return s;
}
export const stripEm = (s) => String(s || "").replace(/<\/?em>/g, "");
export const parseJsonLoose = (t) => { try { return JSON.parse(t); } catch { return JSON.parse(fixMojibake(t)); } };

// 容器重建后旧 Chromium 的 SingletonLock 可能残留（记录旧主机名-pid），导致启动报
// "profile appears to be in use by another Chromium process on another computer"。
// 仅当锁记录的主机名与当前主机名不同才清理；Windows 宿主不走 symlink 机制，跳过。
function clearStaleProfileLock(dir) {
  if (process.platform === "win32") return;
  try {
    const lockPath = path.join(dir, "SingletonLock");
    let target = "";
    try { target = fs.readlinkSync(lockPath); }
    catch {
      try { target = fs.readFileSync(lockPath, "utf8"); } catch { return; }
    }
    const host = String(target).split("-")[0];
    if (host && host !== os.hostname()) {
      for (const name of ["SingletonLock", "SingletonSocket", "SingletonCookie"]) {
        try { fs.unlinkSync(path.join(dir, name)); } catch {}
      }
    }
  } catch {}
}

export async function launchBrowser({ profileDir, headless = true } = {}) {
  const chrome = findChrome();
  if (!chrome) throw new Error("未找到 Chrome/Chromium，可用 CHROME_PATH 指定");
  const dir = profileDir || process.env.CHA88_PROFILE || DEFAULT_PROFILE;
  fs.mkdirSync(dir, { recursive: true });
  clearStaleProfileLock(dir);
  const args = ["--lang=zh-CN", "--no-first-run", "--disable-dev-shm-usage",
    "--disable-blink-features=AutomationControlled", "--disable-features=Translate"];
  if (process.env.CHA88_NO_SANDBOX === "1" || process.getuid?.() === 0) args.push("--no-sandbox");
  const browser = await puppeteer.launch({
    executablePath: chrome,
    headless: headless ? "new" : false,
    userDataDir: dir,
    defaultViewport: { width: 1440, height: 900 },
    args,
  });
  return browser;
}

export async function newPage(browser) {
  const page = await browser.newPage();
  const ua = (await browser.userAgent()).replace("HeadlessChrome", "Chrome");
  await page.setUserAgent(ua);
  return page;
}

// 挂载一次，长期复用：把 mtop 响应解析进 cap
export function attachCapture(page) {
  const cap = { loggedIn: null, companies: null, summary: "", summaryAt: 0, summaryDone: false, captcha: false, lastUserAcct: "" };
  page.on("response", async (res) => {
    const name = (res.url().match(/mtop\.([a-zA-Z0-9.]+)/) || [])[1];
    if (!name) return;
    try {
      if (name === "com.alibaba.business.query.getuseraccount") {
        const b = await res.text();
        cap.lastUserAcct = b.slice(0, 400);
        cap.loggedIn = /"SUCCESS::/.test(b) && !/SESSION_EXPIRED/.test(b);
      } else if (name === "com.alibaba.business.query.recommendcompany") {
        const j = parseJsonLoose(await res.text());
        cap.companies = (j?.data?.data || []).map((c) => ({
          ent_name: stripEm(c.ent_name),
          social_credit_code: c.social_credit_code || "",
          legal_name: c.legal_name || "",
          reg_cap: c.reg_cap || c.reg_cap_num || "",
          es_date: c.es_date || "",
          ent_status: c.ent_status || "",
          address: c.address || "",
          labels: c.ability_label_outside || "",
          company_id: c.companyId || "",
          modules: (c.sorted_module || []).filter((m) => m.display).map((m) => m.name),
        }));
      } else if (name === "com.alibaba.business.query.supersearchreasoning") {
        const raw = await res.text();
        for (const line of raw.split("\n")) {
          const m = line.match(/^data:\s*(\{.*\})$/);
          if (!m) continue;
          try {
            const j = JSON.parse(m[1]);
            let d = typeof j.data === "string" ? JSON.parse(j.data) : j.data;
            if (d && typeof d.data === "string" && d.data.trim().startsWith("{")) {
              try { d = JSON.parse(d.data); } catch {}
            }
            if (d && typeof d.summary === "string") {
              const summary = fixMojibake(d.summary);
              if (summary.length > cap.summary.length) {
                cap.summary = summary;
                cap.summaryAt = Date.now();
              }
              if (d.phase === "text" && /^(end|finish|finished|completed)$/.test(String(d.status))) {
                cap.summaryDone = true;
              }
            }
          } catch {}
        }
      }
    } catch {}
  });
  page.on("response", (res) => {
    if (!cap.captcha && /nocaptcha|punish|captcha/i.test(res.url())) cap.captcha = true;
  });
  return cap;
}

export async function checkLogin(page, cap) {
  cap.loggedIn = null;
  await page.goto(BASE + "/search", { waitUntil: "networkidle2", timeout: 45000 }).catch(() => {});
  await waitFor(() => cap.loggedIn !== null, 10000);
  return { logged_in: !!cap.loggedIn, raw: cap.lastUserAcct.slice(0, 200) };
}

export async function queryOne(page, cap, q) {
  cap.companies = null; cap.summary = ""; cap.summaryAt = 0; cap.summaryDone = false; cap.captcha = false;
  const url = BASE + "/AIReply?query=" + encodeURIComponent(q) + "&toolType=AISearch";
  await page.goto(url, { waitUntil: "networkidle2", timeout: 45000 }).catch(() => {});
  // 等公司卡片 + AI 总结：总结结束或连续 4s 无新增即视为稳定
  await waitFor(
    () => cap.summaryDone || (cap.companies !== null && cap.summaryAt > 0 && Date.now() - cap.summaryAt > 4000),
    70000, 500
  );
  await sleep(1200);
  const bodyText = await page.evaluate(() => (document.body.innerText || "").slice(0, 4000)).catch(() => "");
  const captcha = cap.captcha || /滑块|拖动滑块|安全验证|人机验证/.test(bodyText);
  return {
    query: q,
    url: page.url(),
    logged_in: !!cap.loggedIn,
    captcha: captcha || undefined,
    company_count: cap.companies ? cap.companies.length : 0,
    companies: cap.companies || [],
    ai_summary: cap.summary || undefined,
  };
}

// ── 88查 passport 登录页（手机登录 / 扫码登录 两个 tab）──
export const PASSPORT_URL =
  "https://passport.88cha.com/havanaone/login/login.htm?bizName=cbu_88cha&bizEntrance=cbu_88cha_pc&returnUrl=" +
  encodeURIComponent("https://88cha.com/search");

export async function openLoginPage(page) {
  await page.goto(PASSPORT_URL, { waitUntil: "networkidle2", timeout: 45000 });
  await sleep(1500);
  return { ok: true, url: page.url() };
}

// 按可见文本点击（登录页 tab/按钮）
export async function clickText(page, text) {
  return page.evaluate((t) => {
    const els = [...document.querySelectorAll("div,span,a,button,li")]
      .filter((e) => (e.innerText || "").trim() === t && e.children.length < 2);
    const hit = els[els.length - 1];
    if (!hit) return false;
    hit.click();
    return true;
  }, text);
}

async function fillByPlaceholder(page, placeholder, value) {
  const el = await page.$(`input[placeholder="${placeholder}"]`);
  if (!el) return false;
  await el.click({ clickCount: 3 });
  await page.keyboard.press("Backspace");
  await el.type(String(value), { delay: 30 });
  return true;
}

// 手机登录：填手机号 + 点「获取验证码」（可能触发阿里滑块，返回 captcha 提示）
export async function sendSms(page, phone) {
  await clickText(page, "手机登录");
  await sleep(500);
  if (!(await fillByPlaceholder(page, "请输入手机号", phone))) {
    return { ok: false, error: "找不到手机号输入框" };
  }
  const clicked = await clickText(page, "获取验证码");
  await sleep(1500);
  const captcha = await page.evaluate(() => {
    const t = document.body.innerText || "";
    return /滑块|拖动|安全验证|人机验证/.test(t) ||
      !!document.querySelector("#nocaptcha, [id*=nocaptcha], iframe[src*=punish], iframe[src*=captcha]");
  });
  return { ok: clicked && !captcha, captcha: captcha || undefined,
           error: captcha ? "触发安全验证，需人工处理" : (clicked ? undefined : "找不到「获取验证码」按钮") };
}

// 填验证码 → 勾协议 → 提交登录 → 回 88cha.com 复核
export async function submitSms(page, cap, code) {
  if (!(await fillByPlaceholder(page, "请输入验证码", code))) {
    return { ok: false, logged_in: false, error: "找不到验证码输入框" };
  }
  await page.evaluate(() => {
    const cb = document.querySelector('input[type="checkbox"]');
    if (cb && !cb.checked) cb.click();
  });
  await clickText(page, "登录");
  // 等跳转或登录态变化
  const t0 = Date.now();
  let logged = false;
  while (Date.now() - t0 < 20000) {
    await sleep(800);
    if (cap.loggedIn === true) { logged = true; break; }
    const u = page.url();
    if (/88cha\.com/.test(u) && !/passport/.test(u)) { logged = true; break; }
  }
  // 回应用域再复核一次（触发 getuseraccount）
  await page.goto(BASE + "/search", { waitUntil: "networkidle2", timeout: 45000 }).catch(() => {});
  await waitFor(() => cap.loggedIn !== null, 10000);
  logged = !!cap.loggedIn;
  return { ok: true, logged_in: logged,
           error: logged ? undefined : "未检测到登录成功（可能是验证码错误或还需手机端确认）" };
}

// 切到「扫码登录」tab
export async function showQrTab(page) {
  await clickText(page, "手机登录"); // 确保在登录页默认态
  await sleep(300);
  return clickText(page, "扫码登录");
}

// 登录页截图：优先裁剪到二维码附近（扫码 tab），否则回退整页
export async function screenshotLogin(page) {
  try {
    const box = await page.evaluate(() => {
      const imgs = [...document.querySelectorAll("img")]
        .filter((i) => i.offsetParent && i.width >= 120 && i.height >= 120);
      const img = imgs.find((i) => /passport|qr|login/i.test(i.src || "")) || imgs[0];
      if (!img) return null;
      const r = img.getBoundingClientRect();
      return { x: r.x, y: r.y, w: r.width, h: r.height };
    });
    if (!box) return await page.screenshot({ type: "png" });
    const padX = 70, padTop = 110, padBottom = 80;
    const vp = page.viewport() || { width: 1440, height: 900 };
    const x = Math.max(0, box.x - padX);
    const y = Math.max(0, box.y - padTop);
    const width = Math.max(1, Math.min(box.w + padX * 2, vp.width - x));
    const height = Math.max(1, Math.min(box.h + padTop + padBottom, vp.height - y));
    return await page.screenshot({ type: "png", clip: { x, y, width, height } });
  } catch {
    return null;
  }
}

// 登录弹层仍在时，只截 iframe 区域（用于登录页实时预览，不重新导航）
export async function captureLoginFrame(page) {
  const frame = await page.$("iframe[src*='passport.88cha.com']").catch(() => null);
  if (!frame) return null;
  try {
    return await frame.screenshot({ type: "png" });
  } catch {
    return null;
  }
}

// 打开登录弹层（passport.88cha.com iframe，微信扫码），返回二维码 PNG
export async function openLoginQr(page) {
  await page.goto(BASE + "/search", { waitUntil: "networkidle2", timeout: 45000 }).catch(() => {});
  const trigger = await page.$(".ant-dropdown-trigger");
  if (!trigger) return { ok: false, error: "未找到用户菜单" };
  await trigger.hover();
  await sleep(1000);
  await trigger.click().catch(() => {});
  await sleep(1000);
  const clicked = await page.evaluate(() => {
    const nodes = [...document.querySelectorAll("*")]
      .filter((e) => (e.innerText || "").trim() === "立即登录" && e.children.length < 2);
    if (!nodes.length) return false;
    nodes[nodes.length - 1].click();
    return true;
  });
  if (!clicked) return { ok: false, error: "未出现「立即登录」入口（可能已登录）" };
  let frame = null;
  for (let i = 0; i < 30; i++) {
    frame = await page.$("iframe[src*='passport.88cha.com']");
    if (frame) break;
    await sleep(500);
  }
  if (!frame) return { ok: false, error: "登录弹层未加载" };
  await sleep(2500); // 等二维码渲染
  const png = await frame.screenshot({ type: "png" });
  return { ok: true, png };
}
