// Phone-width check: real mobile emulation through the Chrome DevTools Protocol (like DevTools' device toolbar).
// usage: python -m http.server 8765 (repo root), then: node tools/phone_check.mjs <outDir> index.html "talents.html#druid" ...
// Prints per page: horizontal overflow, small tap targets (inline text links are fine), script errors; saves a 390x844 screenshot.
// outDir should be outside the repo (it also holds a throwaway Chrome profile).
import { spawn } from "node:child_process";
import { writeFileSync, mkdirSync } from "node:fs";
const [outDir, ...pages] = process.argv.slice(2);
mkdirSync(outDir, { recursive: true });
const CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const port = 9333;
const chrome = spawn(CHROME, ["--headless=new", `--remote-debugging-port=${port}`, "--no-first-run",
  `--user-data-dir=${process.cwd()}/${outDir}/profile`, "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let ver;
for (let i = 0; i < 160 && !ver; i++) { try { ver = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json(); } catch { await sleep(250); } }
const tab = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: "PUT" })).json();
const ws = new WebSocket(tab.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener("open", r));
let id = 0; const waits = new Map(); const errors = [];
ws.addEventListener("message", (e) => {
  const m = JSON.parse(e.data);
  if (m.id && waits.has(m.id)) { waits.get(m.id)(m); waits.delete(m.id); }
  if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.exception?.description?.split("\n")[0] || m.params.exceptionDetails.text);
  if (m.method === "Log.entryAdded" && m.params.entry.level === "error") errors.push(m.params.entry.text + " " + (m.params.entry.url || ""));
});
const send = (method, params = {}) => new Promise((r) => { const i = ++id; waits.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
await send("Runtime.enable"); await send("Log.enable"); await send("Page.enable");
await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
await send("Emulation.setTouchEmulationEnabled", { enabled: true, maxTouchPoints: 5 });
await send("Network.setUserAgentOverride", { userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1" });
const PROBE = `(() => {
  const vw = document.documentElement.clientWidth, out = [], small = [];
  for (const el of document.querySelectorAll("body *")) {
    const cs = getComputedStyle(el); if (cs.display === "none" || cs.visibility === "hidden" || cs.position === "fixed") continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    let p = el.parentElement, clipped = false;
    while (p && p !== document.body) { const o = getComputedStyle(p).overflowX; if (o === "auto" || o === "scroll" || o === "hidden") { clipped = true; break; } p = p.parentElement; }
    if (!clipped && r.right > vw + 1) out.push((el.tagName + "." + (el.className.baseVal ?? el.className)).slice(0, 60) + " right=" + Math.round(r.right));
    if (el.matches("a,button,input,select,[role=button]") && (r.width < 24 || r.height < 24) && r.top < 20000) small.push((el.tagName + " '" + (el.textContent || el.getAttribute("aria-label") || "").trim().slice(0, 25) + "' " + Math.round(r.width) + "x" + Math.round(r.height)));
  }
  return JSON.stringify({ vw, scrollW: document.documentElement.scrollWidth, overflow: out.slice(0, 8), overflowCount: out.length, small: small.slice(0, 8), smallCount: small.length });
})()`;
const report = {};
for (const page of pages) {
  errors.length = 0;
  await send("Page.navigate", { url: "http://localhost:8765/" + page });
  await sleep(3500);
  await send("Runtime.evaluate", { expression: "window.scrollTo(0, document.body.scrollHeight)" }); await sleep(800);
  await send("Runtime.evaluate", { expression: "window.scrollTo(0, 0)" }); await sleep(400);
  const r = await send("Runtime.evaluate", { expression: PROBE, returnByValue: true });
  const shot = await send("Page.captureScreenshot", { format: "png", captureBeyondViewport: false });
  const name = page.replace(/[\/?#=&]/g, "_");
  writeFileSync(`${outDir}/${name}.png`, Buffer.from(shot.result.data, "base64"));
  report[page] = { ...JSON.parse(r.result.result.value), errors: [...new Set(errors)].slice(0, 5) };
}
console.log(JSON.stringify(report, null, 1));
ws.close(); chrome.kill();
process.exit(0);
