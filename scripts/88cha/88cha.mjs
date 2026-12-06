#!/usr/bin/env node
/**
 * 88cha.mjs — 88查企业查询 CLI（本机 Chrome，自用账号低频）
 *
 *   node 88cha.mjs --login                # 有头窗口扫码登录（微信扫码），登录态存专用 profile
 *   node 88cha.mjs "贵州茅台"              # 无头查询 → JSON（企业卡片 + AI 概览）
 *   node 88cha.mjs "贵州茅台" "宁德时代"     # 一次进程查多家
 *   node 88cha.mjs --status                # 检查登录态
 *   node 88cha.mjs "贵州茅台" --headed      # 有头调试（看滑块/验证码）
 *
 * 容器化部署见同目录 server.mjs（sidecar，compose 服务 cha88）。
 * 边界：单账号低频自用；遇滑块/验证码退出码 2，用 --headed 人工处理，不绕过。
 */
import readline from "readline";
import { launchBrowser, newPage, attachCapture, checkLogin, queryOne, sleep, DEFAULT_PROFILE } from "./lib.mjs";

const argv = process.argv.slice(2);
const flags = new Set(argv.filter((a) => a.startsWith("--")));
const queries = argv.filter((a) => !a.startsWith("--"));
const loginMode = flags.has("--login");
const statusMode = flags.has("--status");
const headed = loginMode || flags.has("--headed");

async function main() {
  const browser = await launchBrowser({ headless: !headed });
  const page = await newPage(browser);
  const cap = attachCapture(page);

  try {
    if (loginMode) {
      await page.goto("https://88cha.com/search", { waitUntil: "domcontentloaded", timeout: 45000 }).catch(() => {});
      console.log("已打开 88查 登录窗口：请在浏览器中完成微信扫码登录。");
      console.log("登录完成后回到本终端按 Enter 保存登录态……");
      await new Promise((resolve) => {
        const rl = readline.createInterface({ input: process.stdin });
        rl.once("line", resolve);
        rl.once("close", resolve);
        setTimeout(() => { try { rl.close(); } catch {} resolve(); }, 10 * 60 * 1000);
      });
      const st = await checkLogin(page, cap);
      console.log(JSON.stringify({ ok: st.logged_in, logged_in: st.logged_in, profile: DEFAULT_PROFILE }, null, 1));
      process.exitCode = st.logged_in ? 0 : 2;
      return;
    }
    if (statusMode) {
      console.log(JSON.stringify({ ok: true, profile: DEFAULT_PROFILE, ...(await checkLogin(page, cap)) }, null, 1));
      return;
    }
    if (!queries.length) {
      console.log(JSON.stringify({ ok: false, error: '用法: node 88cha.mjs "公司名" [--headed] | --login | --status' }));
      process.exitCode = 1;
      return;
    }
    const results = [];
    for (const q of queries) {
      const r = await queryOne(page, cap, q);
      results.push(r);
      if (r.captcha) {
        console.error(JSON.stringify({ ok: false, error: "触发滑块/安全验证，请用 --headed 人工处理后再试", query: q }));
        process.exitCode = 2;
        break;
      }
    }
    console.log(JSON.stringify(results.length === 1 ? { ok: !results[0].captcha, ...results[0] } : { ok: true, results }, null, 1));
  } finally {
    await browser.close();
  }
}

main().catch((e) => {
  console.error(JSON.stringify({ ok: false, error: String(e).slice(0, 300) }));
  process.exit(1);
});
