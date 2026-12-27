const wsUrl = 'ws://127.0.0.1:9333/devtools/page/AB08BC11E764F86A57BF4162C9437EF7';
const ws = new WebSocket(wsUrl);
let id = 0;
const pending = new Map();
const events = [];
function send(method, params = {}) {
  const msgId = ++id;
  ws.send(JSON.stringify({ id: msgId, method, params }));
  return new Promise((resolve, reject) => pending.set(msgId, { resolve, reject }));
}
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  if (msg.id && pending.has(msg.id)) {
    const p = pending.get(msg.id);
    pending.delete(msg.id);
    if (msg.error) p.reject(new Error(JSON.stringify(msg.error)));
    else p.resolve(msg.result);
  } else if (msg.method) events.push(msg);
};
async function evaluate(expression) {
  const result = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true, userGesture: true });
  if (result.exceptionDetails) throw new Error(JSON.stringify(result.exceptionDetails));
  return result.result.value;
}
ws.onopen = async () => {
  try {
    await send('Runtime.enable');
    await send('Page.reload', { ignoreCache: true });
    await new Promise(r => setTimeout(r, 4000));
    for (const ev of events) {
      if (ev.method === 'Runtime.exceptionThrown') console.log('EXCEPTION', JSON.stringify(ev.params.exceptionDetails).slice(0, 500));
    }
    await evaluate(`(() => {
      window.__copied = [];
      navigator.clipboard.writeText = async (text) => { window.__copied.push(String(text)); };
      document.addEventListener('copy', () => {
        const active = document.activeElement;
        if (active && active.tagName === 'TEXTAREA') window.__copied.push(active.value);
      }, true);
      document.getElementById('btn-skills').classList.add('open');
      return true;
    })()`);

    const state = await evaluate(`(() => ({
      status: document.getElementById('status').textContent,
      buttons: [...document.querySelectorAll('#tip-skills .copytip')].map(b => b.getAttribute('aria-label')),
      sections: [...document.querySelectorAll('#tip-skills .skilltree')].map(s => ({
        name: s.querySelector('.treelabel').textContent.trim(),
        lines: s.querySelector('.tiptext').textContent.split('\\n').length,
        start: s.querySelector('.tiptext').textContent.slice(0, 60)
      }))
    }))()`);
    console.log(JSON.stringify(state, null, 2));

    const expected = await evaluate(`(() => {
      const sections = [...document.querySelectorAll('#tip-skills .skilltree')].map(s => ({
        name: s.querySelector('.treelabel').textContent.trim(),
        text: s.querySelector('.tiptext').textContent
      }));
      return {
        'Copy all skills': sections.map(s => s.name + ':\\n' + s.text).join('\\n\\n'),
        'Copy adventuring': sections[0].text,
        'Copy fighting': sections[1].text,
        'Copy crafts': sections[2].text,
        'Copy inventory': document.querySelector('#tip-inv .tiptext').textContent,
        'Copy backpack': document.querySelector('#tip-pack .tiptext').textContent,
        'Copy score': document.querySelector('#tip-score .tiptext').textContent
      };
    })()`);

    for (const label of Object.keys(expected)) {
      const result = await evaluate(`(async () => {
        window.__copied = [];
        const button = document.querySelector('.copytip[aria-label="${label}"]');
        button.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true }));
        await new Promise(r => setTimeout(r, 400));
        return {
          text: window.__copied.length ? window.__copied[window.__copied.length - 1] : null,
          calls: window.__copied.length,
          highlighted: button.classList.contains('copied'),
          skillsOpen: document.getElementById('btn-skills').classList.contains('open')
        };
      })()`);
      console.log(JSON.stringify({
        label,
        matches: result.text === expected[label],
        calls: result.calls,
        highlighted: result.highlighted,
        skillsOpen: result.skillsOpen,
        length: result.text == null ? null : result.text.length
      }));
      if (label === 'Copy all skills' && result.text) {
        console.log('--- all copied headings ---');
        console.log(result.text.split('\n').filter(line => /^(Adventuring|Fighting|Crafts):$/.test(line) || /SKILLS/.test(line)).join('\n'));
        console.log('--- all copied start ---');
        console.log(result.text.slice(0, 180));
      }
    }
  } catch (err) {
    console.error(err);
    process.exitCode = 1;
  } finally {
    ws.close();
  }
};
