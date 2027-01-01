// Screenshot helper: drives headless Chrome over the DevTools protocol so the
// viewport is exactly the size we ask for (plain --window-size is unreliable
// under Windows display scaling).
// usage: node tools/shot.mjs <url> <out.png> <width> [height] [full=1]
import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";

const [url, out, w = "1440", h = "900", full = "1"] = process.argv.slice(2);
const CHROME = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const width = Number(w);
const height = Number(h);

const chrome = spawn(CHROME, [
  "--headless=new",
  "--disable-gpu",
  "--hide-scrollbars",
  "--no-first-run",
  "--remote-debugging-port=9333",
  `--user-data-dir=${process.env.TEMP}\\cdp-shot`,
  "about:blank",
], { stdio: ["ignore", "ignore", "pipe"] });

const wait = (ms) => new Promise((r) => setTimeout(r, ms));

async function getTargets() {
  for (let i = 0; i < 40; i++) {
    try {
      const r = await fetch("http://127.0.0.1:9333/json/list");
      const list = await r.json();
      const page = list.find((t) => t.type === "page");
      if (page) return page;
    } catch {}
    await wait(250);
  }
  throw new Error("devtools not ready");
}

const page = await getTargets();
const ws = new WebSocket(page.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
ws.addEventListener("message", (ev) => {
  const msg = JSON.parse(ev.data);
  if (msg.id && pending.has(msg.id)) {
    pending.get(msg.id)(msg.result || {});
    pending.delete(msg.id);
  }
});
await new Promise((r) => ws.addEventListener("open", r));
const send = (method, params = {}) =>
  new Promise((resolve) => {
    const mid = ++id;
    pending.set(mid, resolve);
    ws.send(JSON.stringify({ id: mid, method, params }));
  });

await send("Page.enable");
await send("Emulation.setDeviceMetricsOverride", {
  width, height, deviceScaleFactor: 1, mobile: width < 600,
});
await send("Page.navigate", { url });
await wait(3500);
let clip;
if (full === "1") {
  const m = await send("Page.getLayoutMetrics");
  const size = m.cssContentSize || m.contentSize;
  clip = { x: 0, y: 0, width, height: Math.min(size.height, 12000), scale: 1 };
}
const shot = await send("Page.captureScreenshot", {
  format: "png",
  captureBeyondViewport: full === "1",
  ...(clip ? { clip } : {}),
});
writeFileSync(out, Buffer.from(shot.data, "base64"));
console.log("wrote", out);
ws.close();
chrome.kill();
process.exit(0);
