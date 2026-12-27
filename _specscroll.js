const pages = await fetch("http://127.0.0.1:9224/json").then((r) => r.json());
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
await send("Page.navigate", { url: "http://127.0.0.1:8765/" });
await new Promise((resolve) => setTimeout(resolve, 3000));

async function measure(width) {
  await send("Emulation.setDeviceMetricsOverride", {
    width,
    height: 700,
    deviceScaleFactor: 1,
    mobile: false,
  });
  await new Promise((resolve) => setTimeout(resolve, 500));
  const expression = `(() => {
    const log = document.getElementById("log");
    const skills = document.getElementById("btn-skills");
    skills.classList.add("open");
    const tip = skills.querySelector(".tip");
    const people = document.getElementById("people");
    return {
      width: window.innerWidth,
      page: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      log: log.scrollWidth - log.clientWidth,
      tip: tip.scrollWidth - tip.clientWidth,
      people: people.scrollWidth - people.clientWidth,
      logStart: log.textContent.slice(0, 70)
    };
  })()`;
  const result = await send("Runtime.evaluate", { expression, returnByValue: true });
  return result.result.value;
}

console.log(JSON.stringify(await measure(900)));
console.log(JSON.stringify(await measure(640)));
ws.close();
