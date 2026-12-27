const pages = await fetch("http://127.0.0.1:9225/json").then((r) => r.json());
const page = pages.find((p) => p.type === "page") || pages[0];
const ws = new WebSocket(page.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
function send(method, params = {}) {
  const next = ++id;
  ws.send(JSON.stringify({ id: next, method, params }));
  return new Promise((resolve, reject) => pending.set(next, { resolve, reject }));
}
ws.addEventListener("message", (event) => {
  const msg = JSON.parse(event.data);
  if (msg.id && pending.has(msg.id)) {
    const wait = pending.get(msg.id);
    pending.delete(msg.id);
    if (msg.error) wait.reject(new Error(msg.error.message));
    else wait.resolve(msg.result);
  }
});
await new Promise((resolve) => ws.addEventListener("open", resolve));
await send("Page.enable");
await send("Emulation.setDeviceMetricsOverride", {
  width: 1100,
  height: 800,
  deviceScaleFactor: 1,
  mobile: false,
});
await send("Page.navigate", { url: "http://127.0.0.1:8765/" });
await new Promise((resolve) => setTimeout(resolve, 3000));
const expression = `(() => {
  const header = document.querySelector("header").getBoundingClientRect();
  const map = document.getElementById("map").getBoundingClientRect();
  const fight = document.getElementById("fight").textContent;
  const people = document.getElementById("people").getBoundingClientRect();
  return {
    fight,
    headerBottom: Math.round(header.bottom),
    mapTop: Math.round(map.top),
    mapBottom: Math.round(map.bottom),
    mapRight: Math.round(map.right),
    mapPosition: getComputedStyle(document.getElementById("map")).position,
    peopleBottom: Math.round(people.bottom)
  };
})()`;
const result = await send("Runtime.evaluate", { expression, returnByValue: true });
console.log(JSON.stringify(result.result.value));
const shot = await send("Page.captureScreenshot", { format: "png" });
const fs = await import("node:fs");
fs.writeFileSync("C:/mud/_spec-vitals.png", Buffer.from(shot.data, "base64"));
ws.close();
