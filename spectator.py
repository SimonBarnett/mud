"""Spectator page. Pushes the log whenever a command or screen is written."""
import json
import re
import socket
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import disc_db
import hunt_loop

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "play-console.txt"
CMDS = ROOT / "cmds.txt"
PORT = 8765
CMD_LOCK = threading.Lock()
VIEW_LOCK = threading.Lock()
_view_key = None
_view_body = None
_log_cache = {"size": -1, "text": ""}

KEY_CMD = {
    "Numpad7": "northwest",
    "Numpad8": "north",
    "Numpad9": "northeast",
    "Numpad4": "west",
    "Numpad5": "look",
    "Numpad6": "east",
    "Numpad1": "southwest",
    "Numpad2": "south",
    "Numpad3": "southeast",
}
BLOCKED = ("can't go", "cannot go", "locked door", "what?", "try something else")

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Barleyfold — spectator</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css">
<style>
  html, body { height: 100%; }
  body { margin: 0; height: 100%; overflow: hidden; display: flex; flex-direction: column; background: #12140f; color: #d7d2c4; font: 15px/1.45 Consolas, monospace; }
  header { flex: 0 0 auto; display: flex; justify-content: space-between; gap: 16px; padding: 12px 16px; background: #1c2118; border-bottom: 1px solid #3a4230; }
  h1 { margin: 0; font-size: 16px; color: #e6d39a; }
  p { margin: 4px 0 0; color: #8d927f; }
  .side { display: flex; flex-direction: row; align-items: center; gap: 6px; }
  #map { position: relative; width: 126px; height: 117px; box-sizing: border-box; background: #12140f; border: 1px solid #5a4030; display: flex; align-items: center; justify-content: center; overflow: hidden; }
  #map pre { margin: 0; font: 9.75px/9.75px Consolas, monospace; letter-spacing: 0; white-space: pre; }
  #huntstep { display: none; position: absolute; top: 2px; right: 4px; color: #e6d39a; background: #12140f; font: 9px/9px Consolas, monospace; padding: 0 2px; }
  .hovers { display: flex; flex-direction: column; gap: 6px; }
  .hover { position: relative; width: 24px; height: 24px; padding: 0; background: #2a3324; color: #e6d39a; border: 1px solid #5a6848; font-size: 11.25px; display: flex; align-items: center; justify-content: center; }
  .tip { display: none; position: absolute; right: calc(100% + 4px); top: 0; width: max-content; min-width: 460px; max-width: calc(100vw - 48px); max-height: 320px; overflow: auto; z-index: 6; padding: 4px 8px 8px; text-align: left; background: #1c2118; color: #d7d2c4; border: 1px solid #3a4230; font: 13px/1.4 Consolas, monospace; }
  .tipbar { position: sticky; top: 0; display: flex; justify-content: flex-end; gap: 4px; padding: 0 10px 4px 0; background: #1c2118; }
  .tiptext { display: block; white-space: pre; }
  .skilltree { display: block; margin-top: 8px; }
  .tipbar + .skilltree { margin-top: 0; }
  .treebar { position: sticky; top: 26px; justify-content: space-between; align-items: center; padding: 2px 0 4px; }
  .treelabel { color: #e6d39a; }
  .copytip, .closetip { width: 22px; height: 22px; padding: 0; display: flex; align-items: center; justify-content: center; background: #2a3324; color: #ffffff; border: 1px solid #5a6848; cursor: pointer; }
  .copytip.copied { color: #9be08a; border-color: #9be08a; }
  .hover.open .tip { display: block; }
  #fight { margin: 8px 0 0; font-size: 15px; }
  #fight.ok { color: #9be08a; }
  #fight.warn { color: #ffe08a; }
  #fight.bad { color: #ff8b7a; }
  #plan { margin: 8px 0 0; color: #c9c3b0; }
  #log { flex: 1 1 auto; min-height: 0; overflow: auto; padding: 16px; white-space: pre-wrap; }
  .cmd { color: #f0d060; background: #2a2614; display: block; margin: 10px 0 4px; padding: 2px 6px; }
  #cmdbar { flex: 0 0 auto; z-index: 4; display: flex; gap: 8px; align-items: center; padding: 10px 16px; background: #1c2118; border-top: 1px solid #3a4230; }
  #cmd { flex: 1; background: #12140f; color: #e8e2d6; border: 1px solid #5a6848; font: 15px Consolas, monospace; padding: 6px 8px; }
  #cmdbar button { background: #2a3324; color: #e6d39a; border: 1px solid #5a6848; font: 15px Consolas, monospace; padding: 6px 12px; }
  #cmdbar button:disabled { opacity: 0.35; color: #8d927f; background: #1c2118; border-color: #3a4230; cursor: default; }
  #peoplebox { position: relative; width: 280px; height: 32px; flex: 0 0 280px; }
  #people { position: absolute; left: 0; right: 0; bottom: 0; z-index: 5; min-height: 32px; max-height: 180px; overflow: auto; box-sizing: border-box; background: #12140f; border: 1px solid #5a6848; padding: 4px 8px; color: #d7d2c4; font: 13px/1.35 Consolas, monospace; }
  #people .empty { color: #8d927f; }
  #people div { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  #people .person { cursor: pointer; }
  #people .person.selected { background: #2a3324; color: #e6d39a; }
  #fightbtn, #considerbtn { width: 36px; min-width: 36px; height: 32px; padding: 0; display: flex; align-items: center; justify-content: center; color: #ffffff; }
  #fightbtn:disabled, #considerbtn:disabled { opacity: 0.55; color: #ffffff; background: #1c2118; border-color: #3a4230; cursor: default; }
  #fightbtn svg, #considerbtn svg { width: 30px; height: 30px; stroke: #ffffff; fill: none; }
</style>
</head>
<body>
<header>
<div>
  <h1>Discworld spectator — Barleyfold</h1>
  <p id="status">Waiting for the next command or screen.</p>
  <p id="fight" class="ok">No fight yet.</p>
  <p id="plan">Keypad planning is idle. Keypad: 7 northwest, 8 north, 9 northeast, 4 west, 5 look, 6 east, 1 southwest, 2 south, 3 southeast.</p>
</div>
<aside class="side">
  <div id="map" aria-label="Room map"><span id="huntstep"></span><pre></pre></div>
  <div class="hovers">
    <button type="button" class="hover" id="btn-inv" aria-label="inv"><i class="fa-solid fa-shirt" aria-hidden="true"></i><span class="tip" id="tip-inv"><span class="tipbar"><span class="copytip" role="button" tabindex="-1" aria-label="Copy inventory" title="Copy"><i class="fa-solid fa-copy" aria-hidden="true"></i></span><span class="closetip" role="button" tabindex="-1" aria-label="Close inventory" title="Close"><i class="fa-solid fa-xmark" aria-hidden="true"></i></span></span><span class="tiptext">No inventory seen yet.</span></span></button>
    <button type="button" class="hover" id="btn-pack" aria-label="Containers"><i class="fa-solid fa-suitcase" aria-hidden="true"></i><span class="tip" id="tip-pack"><span class="tipbar"><span class="copytip" role="button" tabindex="-1" aria-label="Copy backpack" title="Copy"><i class="fa-solid fa-copy" aria-hidden="true"></i></span><span class="closetip" role="button" tabindex="-1" aria-label="Close backpack" title="Close"><i class="fa-solid fa-xmark" aria-hidden="true"></i></span></span><span class="tiptext">No backpack seen yet.</span></span></button>
    <button type="button" class="hover" id="btn-skills" aria-label="skills"><i class="fa-solid fa-sitemap" aria-hidden="true"></i><span class="tip" id="tip-skills"><span class="tipbar"><span class="copytip copyall" role="button" tabindex="-1" aria-label="Copy all skills" title="Copy all"><i class="fa-solid fa-copy" aria-hidden="true"></i></span><span class="closetip" role="button" tabindex="-1" aria-label="Close skills" title="Close"><i class="fa-solid fa-xmark" aria-hidden="true"></i></span></span><span class="skilltree" data-tree="adventuring"><span class="tipbar treebar"><span class="treelabel">Adventuring</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy adventuring" title="Copy adventuring"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No adventuring tree seen yet.</span></span><span class="skilltree" data-tree="fighting"><span class="tipbar treebar"><span class="treelabel">Fighting</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy fighting" title="Copy fighting"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No fighting tree seen yet.</span></span><span class="skilltree" data-tree="crafts"><span class="tipbar treebar"><span class="treelabel">Crafts</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy crafts" title="Copy crafts"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No crafts tree seen yet.</span></span></span></button>
    <button type="button" class="hover" id="btn-score" aria-label="score"><i class="fa-solid fa-star" aria-hidden="true"></i><span class="tip" id="tip-score"><span class="tipbar"><span class="copytip" role="button" tabindex="-1" aria-label="Copy score" title="Copy"><i class="fa-solid fa-copy" aria-hidden="true"></i></span><span class="closetip" role="button" tabindex="-1" aria-label="Close score" title="Close"><i class="fa-solid fa-xmark" aria-hidden="true"></i></span></span><span class="tiptext">No score seen yet.</span></span></button>
  </div>
</aside>
</header>
<div id="log">(waiting for the game)</div>
<form id="cmdbar" action="javascript:void(0)" method="post">
  <input id="cmd" autocomplete="off" spellcheck="false" placeholder="Emergency command. Numpad moves." aria-label="Emergency command">
  <button type="submit" id="sendbtn">Send</button>
  <div id="peoplebox"><div id="people" aria-label="People in this room"><div class="empty">Nobody here.</div></div></div>
  <button type="button" id="considerbtn" disabled aria-label="Consider selected" title="Consider selected"><svg viewBox="0 0 24 24" aria-hidden="true"><path stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M2.5 12s3.5-6.5 9.5-6.5S21.5 12 21.5 12s-3.5 6.5-9.5 6.5S2.5 12 2.5 12z"/><circle cx="12" cy="12" r="2.6" stroke-width="1.8"/></svg></button>
  <button type="button" id="fightbtn" disabled aria-label="Fight selected" title="Fight selected"><svg viewBox="0 0 24 24" aria-hidden="true"><path stroke-width="2.1" stroke-linecap="round" d="M5 19 15 9M16 4l4 4M6 18l-3 3M9 5 5 9"/><path stroke-width="2.1" stroke-linecap="round" d="M19 19 9 9M8 4 4 8M18 18l3 3M15 5l4 4"/></svg></button>
</form>
<script>
const log = document.getElementById('log');
const status = document.getElementById('status');
const fight = document.getElementById('fight');
const plan = document.getElementById('plan');
const fightbtn = document.getElementById('fightbtn');
const considerbtn = document.getElementById('considerbtn');
let selectedPerson = '';
let fightingNow = false;
let fightBusy = false;
function barePerson(name) {
  return String(name || '').replace(/^\\d+\\s+/, '');
}
function syncFightButton() {
  const ready = !!selectedPerson && !fightBusy;
  if (fightbtn) fightbtn.disabled = !ready;
  if (considerbtn) considerbtn.disabled = !selectedPerson;
}
function showPeople(names) {
  const people = document.getElementById('people');
  if (!people) return;
  const list = Array.isArray(names) ? names : [];
  if (selectedPerson && !list.some((name) => barePerson(name) === barePerson(selectedPerson))) {
    selectedPerson = '';
  }
  if (!selectedPerson && list.length) {
    selectedPerson = list[0];
  }
  people.textContent = '';
  if (!list.length) {
    const empty = document.createElement('div');
    empty.className = 'empty';
    empty.textContent = 'Nobody here.';
    people.appendChild(empty);
  } else {
    list.forEach((name) => {
      const row = document.createElement('div');
      row.className = 'person';
      row.textContent = name;
      if (selectedPerson && barePerson(name) === barePerson(selectedPerson)) row.classList.add('selected');
      row.addEventListener('click', () => { selectPerson(name); });
      people.appendChild(row);
    });
  }
  syncFightButton();
}
async function startFight(name) {
  if (!name || fightBusy) return;
  fightBusy = true;
  syncFightButton();
  cmdstatus.textContent = 'Fighting ' + barePerson(name) + '.';
  scrollTextEnd();
  try {
    const res = await fetch('/fight', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({name: name})
    });
    const msg = await res.json();
    cmdstatus.textContent = msg.message || '';
    if (!msg.ok) fightBusy = false;
  } catch (err) {
    fightBusy = false;
    cmdstatus.textContent = 'Fight send failed.';
  }
  syncFightButton();
}
function selectPerson(name) {
  selectedPerson = name;
  showPeople(Array.from(document.querySelectorAll('#people .person')).map((row) => row.textContent));
  if (fightingNow) startFight(name);
}
async function considerSelected() {
  if (!selectedPerson) return;
  scrollTextEnd();
  const sentSnap = serverLogText;
  try {
    const res = await fetch('/consider', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({name: selectedPerson})
    });
    const msg = await res.json();
    cmdstatus.textContent = msg.message || '';
    if (msg.ok && String(msg.message || '').indexOf('Queued: ') === 0) {
      showSentCommand(String(msg.message).slice(8), sentSnap);
    }
  } catch (err) {
    cmdstatus.textContent = 'Consider send failed.';
  }
}
if (considerbtn) {
  considerbtn.addEventListener('click', () => { considerSelected(); });
}
if (fightbtn) {
  fightbtn.addEventListener('click', () => { startFight(selectedPerson); });
}
const KEYS = {
  Numpad7: 'northwest', Numpad8: 'north', Numpad9: 'northeast',
  Numpad4: 'west', Numpad5: 'look', Numpad6: 'east',
  Numpad1: 'southwest', Numpad2: 'south', Numpad3: 'southeast'
};
let planned = false;
let busy = false;
function showPlan(msg) {
  const hunt = msg.hunt ? ('Hunt ' + msg.hunt + '. ') : '';
  const last = msg.last ? ('Last valid step: ' + msg.last + '. ') : '';
  const wait = msg.waiting_fight ? 'Waiting on a fight. ' : '';
  const lock = msg.busy ? 'Busy. ' : '';
  plan.textContent = hunt + last + wait + lock + (msg.message || '');
  planned = !!msg.hunt;
  busy = !!msg.busy;
}
async function loadPlan() {
  try {
    const res = await fetch('/plan/state');
    showPlan(await res.json());
  } catch (err) {}
}
const cmdbar = document.getElementById('cmdbar');
const cmd = document.getElementById('cmd');
const cmdstatus = { set textContent(_) {}, get textContent() { return ''; } };
const sendbtn = document.getElementById('sendbtn');
function setSendEnabled(on) {
  if (sendbtn) sendbtn.disabled = !on;
}
const HIST_KEY = 'barleyfold-cmd-history';
let history = [];
let histAt = 0;
let histDraft = '';
try { history = JSON.parse(localStorage.getItem(HIST_KEY) || '[]'); } catch (err) { history = []; }
if (!Array.isArray(history)) history = [];
histAt = history.length;
function rememberCommand(text) {
  if (!text) return;
  if (history[history.length - 1] !== text) history.push(text);
  if (history.length > 100) history = history.slice(-100);
  histAt = history.length;
  histDraft = '';
  try { localStorage.setItem(HIST_KEY, JSON.stringify(history)); } catch (err) {}
}
cmd.addEventListener('keydown', (event) => {
  if (event.key !== 'ArrowUp' && event.key !== 'ArrowDown') return;
  if (!history.length) return;
  event.preventDefault();
  if (event.key === 'ArrowUp') {
    if (histAt === history.length) histDraft = cmd.value;
    if (histAt > 0) histAt -= 1;
    cmd.value = history[histAt];
  } else {
    if (histAt < history.length) histAt += 1;
    cmd.value = histAt === history.length ? histDraft : history[histAt];
  }
  cmd.setSelectionRange(cmd.value.length, cmd.value.length);
});
let queuedCmd = '';
let queuedEchoes = 0;
let queuedSnap = '';
let queuedLast = '';
let serverLogText = '';
let pendingCmds = [];
function scrollTextEnd() {
  log.scrollTop = log.scrollHeight;
}
function echoCount(text, command) {
  const marker = ">> '" + command + "'";
  let count = 0;
  let at = 0;
  while (true) {
    const hit = text.indexOf(marker, at);
    if (hit < 0) return count;
    count += 1;
    at = hit + marker.length;
  }
}
function lastCommandIn(text) {
  const lines = String(text || '').split('\\n');
  for (let i = lines.length - 1; i >= 0; i--) {
    const line = lines[i].trim();
    if (line.startsWith('>> ')) return line;
  }
  return '';
}
function lastCommandLine() {
  return lastCommandIn(serverLogText);
}
function commandLine(command) {
  if (String(command).indexOf("'") >= 0) return '>> "' + command + '"';
  return ">> '" + command + "'";
}
function addedSince(snap, text) {
  if (!snap) return text;
  if (text === snap) return '';
  if (text.indexOf(snap) === 0) return text.slice(snap.length);
  const prev = snap.split('\\n');
  const next = text.split('\\n');
  const max = Math.min(prev.length, next.length);
  for (let k = max; k > 0; k--) {
    let same = true;
    for (let i = 0; i < k; i++) {
      if (prev[prev.length - k + i] !== next[i]) { same = false; break; }
    }
    if (same) return next.slice(k).join('\\n');
  }
  return text;
}
function echoArrived(command, before, snap) {
  if (echoCount(serverLogText, command) > before) return true;
  const need = before - echoCount(snap, command) + 1;
  return echoCount(addedSince(snap, serverLogText), command) >= need;
}
function appendPendingCommands() {
  pendingCmds = pendingCmds.filter((item) => !echoArrived(item.command, item.before, item.snap));
  log.querySelectorAll('.pending-cmd').forEach((node) => {
    const prev = node.previousSibling;
    node.remove();
    if (prev && prev.nodeType === 3 && prev.textContent === '\\n') prev.remove();
  });
  pendingCmds.forEach((item) => {
    const span = document.createElement('span');
    span.className = 'cmd pending-cmd';
    span.textContent = commandLine(item.command);
    log.appendChild(document.createTextNode('\\n'));
    log.appendChild(span);
  });
}
function showSentCommand(command, snap) {
  if (!command) return;
  const base = snap || '';
  const already = pendingCmds.filter((item) => item.command === command).length;
  pendingCmds.push({command: command, before: echoCount(base, command) + already, snap: base});
  appendPendingCommands();
  scrollTextEnd();
}
function showServerLog(html) {
  log.innerHTML = html;
  serverLogText = log.textContent;
  appendPendingCommands();
}
function noteQueued(command, snap) {
  queuedCmd = command;
  queuedSnap = snap || '';
  queuedEchoes = echoCount(queuedSnap, command);
  queuedLast = lastCommandIn(queuedSnap);
  cmdstatus.textContent = 'Queued: ' + command;
  setSendEnabled(false);
  showSentCommand(command, queuedSnap);
}
function clearQueuedIfSent() {
  if (!queuedCmd) return;
  const text = serverLogText;
  if (text === queuedSnap) return;
  const marker = ">> '" + queuedCmd + "'";
  const sent = echoArrived(queuedCmd, queuedEchoes, queuedSnap) || (lastCommandLine() === marker && queuedLast !== marker);
  if (!sent) return;
  cmdstatus.textContent = '';
  queuedCmd = '';
  queuedEchoes = 0;
  queuedSnap = '';
  queuedLast = '';
  setSendEnabled(true);
  scrollTextEnd();
}
cmdbar.addEventListener('submit', async (event) => {
  event.preventDefault();
  const text = cmd.value.trim();
  if (!text) {
    cmdstatus.textContent = 'Type a command first.';
    return;
  }
  cmdstatus.textContent = 'Sending.';
  setSendEnabled(false);
  scrollTextEnd();
  const sentSnap = serverLogText;
  try {
    const res = await fetch('/cmd', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({cmd: text})
    });
    const msg = await res.json();
    if (msg.ok) {
      rememberCommand(text);
      cmd.value = '';
      noteQueued(text, sentSnap);
    } else {
      cmdstatus.textContent = msg.message || 'Queued.';
      setSendEnabled(true);
    }
  } catch (err) {
    cmdstatus.textContent = 'Command send failed.';
    setSendEnabled(true);
  }
  cmd.focus();
});
let cmdKeyBusy = false;
document.addEventListener('keydown', async (event) => {
  if (!KEYS[event.code]) return;
  const fromCmd = event.target === cmd;
  if (!fromCmd) {
    event.preventDefault();
    if (!planned) return;
    if (busy) return;
    busy = true;
    plan.textContent = 'Sending ' + KEYS[event.code] + '.';
    try {
      const res = await fetch('/plan/key', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({code: event.code})
      });
      showPlan(await res.json());
      busy = false;
    } catch (err) {
      busy = false;
      plan.textContent = 'Key send failed. Press the keypad again.';
    }
    return;
  }
  event.preventDefault();
  if (event.repeat || cmdKeyBusy) return;
  if (planned) {
    if (busy) return;
    busy = true;
    cmdKeyBusy = true;
    plan.textContent = 'Sending ' + KEYS[event.code] + '.';
    try {
      const res = await fetch('/plan/key', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({code: event.code})
      });
      showPlan(await res.json());
      busy = false;
    } catch (err) {
      busy = false;
      plan.textContent = 'Key send failed. Press the keypad again.';
    }
    cmdKeyBusy = false;
    cmd.focus();
    return;
  }
  cmdKeyBusy = true;
  cmdstatus.textContent = 'Sending ' + KEYS[event.code] + '.';
  scrollTextEnd();
  const sentSnap = serverLogText;
  try {
    const res = await fetch('/cmd', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({cmd: KEYS[event.code]})
    });
    const msg = await res.json();
    if (msg.ok) noteQueued(KEYS[event.code], sentSnap);
    else cmdstatus.textContent = msg.message || 'Queued.';
  } catch (err) {
    cmdstatus.textContent = 'Command send failed.';
  }
  cmdKeyBusy = false;
  cmd.focus();
});
loadPlan();
const HOVER_CMD = {inv: ['inv'], skills: ['skills ad', 'skills fi', 'skills cr'], pack: ['look in backpack', 'look pouch', 'l sa', 'look waterskin', 'look scabbards'], score: ['score']};
const HOVER_BTN = {inv: 'btn-inv', skills: 'btn-skills', pack: 'btn-pack', score: 'btn-score'};
const HOVER_TIP = {inv: 'tip-inv', skills: 'tip-skills', pack: 'tip-pack', score: 'tip-score'};
let hoverWait = null;
let packReady = false;
function hoverButton(key) {
  return document.getElementById(HOVER_BTN[key]);
}
function clearHoverOpen() {
  Object.keys(HOVER_BTN).forEach((key) => {
    const btn = hoverButton(key);
    if (btn) btn.classList.remove('open');
  });
}
function commandReplyDone(command) {
  const marker = ">> '" + command + "'";
  const at = serverLogText.lastIndexOf(marker);
  if (at < 0) return false;
  const lines = serverLogText.slice(at + marker.length).split('\\n');
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trim();
    if (!line || line === ">> ''" || line === '>> ""') continue;
    if (line.startsWith('>> ')) return false;
    if (line.startsWith('>')) return true;
  }
  return false;
}
function tipSnapshot(tip) {
  if (!tip) return '';
  return Array.from(tip.querySelectorAll('.tiptext')).map((node) => node.textContent || '').join('\\n');
}
function finishHoverIfUpdated() {
  if (!hoverWait) return;
  const commands = hoverWait.commands;
  for (let i = 0; i < commands.length; i++) {
    if (echoCount(serverLogText, commands[i]) <= hoverWait.beforeEcho[i]) return;
  }
  if (hoverWait.key === 'pack') {
    if (!packReady) return;
    const btn = hoverButton(hoverWait.key);
    if (btn) btn.classList.add('open');
    hoverWait = null;
    return;
  }
  const tip = document.getElementById(HOVER_TIP[hoverWait.key]);
  const filled = tip && tipSnapshot(tip) && tipSnapshot(tip) !== hoverWait.beforeTip;
  if (!commandReplyDone(commands[commands.length - 1]) && !filled) return;
  const btn = hoverButton(hoverWait.key);
  if (btn) btn.classList.add('open');
  hoverWait = null;
}
async function beginHover(key) {
  const btn = hoverButton(key);
  const tip = document.getElementById(HOVER_TIP[key]);
  const commands = HOVER_CMD[key];
  if (!btn || !tip || !tip.querySelector('.tiptext') || !commands || !commands.length || hoverWait) return;
  clearHoverOpen();
  hoverWait = {
    key: key,
    commands: commands,
    beforeEcho: commands.map((command) => echoCount(serverLogText, command)),
    beforeTip: tipSnapshot(tip)
  };
  try {
    for (let i = 0; i < commands.length; i++) {
      const command = commands[i];
      const sentSnap = serverLogText;
      const res = await fetch('/cmd', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({cmd: command})
      });
      const msg = await res.json();
      if (!msg.ok) {
        hoverWait = null;
        cmdstatus.textContent = msg.message || 'Command send failed.';
        return;
      }
      showSentCommand(command, sentSnap);
    }
  } catch (err) {
    hoverWait = null;
    cmdstatus.textContent = 'Command send failed.';
  }
}
async function copyTipText(copybtn) {
  const tree = copybtn ? copybtn.closest('.skilltree') : null;
  const tip = copybtn ? copybtn.closest('.tip') : null;
  let text = '';
  if (copybtn && copybtn.classList.contains('copyall') && tip) {
    const sections = [];
    tip.querySelectorAll('.skilltree').forEach((section) => {
      const label = section.querySelector('.treelabel');
      const body = section.querySelector('.tiptext');
      const name = label ? (label.textContent || '').trim() : '';
      const content = body ? (body.textContent || '') : '';
      sections.push((name ? name + ':\\n' : '') + content);
    });
    text = sections.join('\\n\\n');
  } else {
    const tiptext = tree ? tree.querySelector('.tiptext') : (tip ? tip.querySelector('.tiptext') : null);
    if (!tiptext) return;
    text = tiptext.textContent || '';
  }
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(text);
    } else {
      const box = document.createElement('textarea');
      box.value = text;
      document.body.appendChild(box);
      box.select();
      document.execCommand('copy');
      box.remove();
    }
    if (copybtn) {
      copybtn.classList.add('copied');
      setTimeout(() => { copybtn.classList.remove('copied'); }, 800);
    }
  } catch (err) {
    cmdstatus.textContent = 'Copy failed.';
  }
}
Object.keys(HOVER_CMD).forEach((key) => {
  const btn = hoverButton(key);
  if (!btn) return;
  const tip = document.getElementById(HOVER_TIP[key]);
  const copybtns = tip ? tip.querySelectorAll('.copytip') : [];
  const closebtn = tip ? tip.querySelector('.closetip') : null;
  if (tip) {
    tip.addEventListener('mousedown', (event) => { event.stopPropagation(); });
    tip.addEventListener('click', (event) => { event.stopPropagation(); });
  }
  copybtns.forEach((copybtn) => {
    copybtn.addEventListener('mousedown', (event) => {
      event.preventDefault();
      event.stopPropagation();
    });
    copybtn.addEventListener('click', (event) => {
      event.preventDefault();
      event.stopPropagation();
      copyTipText(copybtn);
    });
  });
  if (closebtn) {
    closebtn.addEventListener('mousedown', (event) => {
      event.preventDefault();
      event.stopPropagation();
    });
    closebtn.addEventListener('click', (event) => {
      event.preventDefault();
      event.stopPropagation();
      btn.classList.remove('open');
    });
  }
  btn.addEventListener('click', (event) => {
    if (event.target.closest('.tip')) return;
    beginHover(key);
  });
});
const source = new EventSource('/events');
source.onopen = () => { status.textContent = 'Live. Updates when a command is sent or the screen changes.'; };
source.onerror = () => { status.textContent = 'Reconnecting…'; };
source.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  showServerLog(msg.log);
  document.querySelector('#map pre').innerHTML = msg.map || '';
  const huntstep = document.getElementById('huntstep');
  if (msg.huntstep) {
    huntstep.style.display = 'block';
    huntstep.textContent = msg.huntstep;
  } else {
    huntstep.style.display = 'none';
    huntstep.textContent = '';
  }
  packReady = !!(msg.panels && msg.panels.packReady);
  const tips = {inv: 'tip-inv', pack: 'tip-pack', score: 'tip-score'};
  Object.keys(tips).forEach((key) => {
    const node = document.getElementById(tips[key]);
    const tiptext = node ? node.querySelector('.tiptext') : null;
    if (tiptext && msg.panels && msg.panels[key]) tiptext.textContent = msg.panels[key];
  });
  const skilltip = document.getElementById('tip-skills');
  const skilltrees = msg.panels && msg.panels.skills;
  if (skilltip && skilltrees && typeof skilltrees === 'object') {
    ['adventuring', 'fighting', 'crafts'].forEach((name) => {
      const node = skilltip.querySelector('.skilltree[data-tree="' + name + '"] .tiptext');
      if (node && skilltrees[name]) node.textContent = skilltrees[name];
    });
  }
  finishHoverIfUpdated();
  fight.textContent = msg.fight;
  fight.className = msg.tone;
  fightingNow = !!msg.fighting;
  if (msg.fightjob) {
    fightBusy = !!msg.fightjob.busy;
    if (msg.fightjob.message) cmdstatus.textContent = msg.fightjob.message;
    else if (!fightBusy && cmdstatus.textContent.indexOf('Fighting ') === 0) cmdstatus.textContent = '';
  }
  showPeople(msg.people);
  if (msg.plan) showPlan(msg.plan);
  clearQueuedIfSent();
  scrollTextEnd();
  requestAnimationFrame(scrollTextEnd);
};
</script>
</body>
</html>
"""


# Standard and bright ANSI colours. Black is lifted so it stays visible on the dark page.
FG = {
    30: "#5c564c", 31: "#e07060", 32: "#7dba6a", 33: "#e6c15a",
    34: "#7aa2e3", 35: "#c58ad4", 36: "#6ec4c4", 37: "#e8e2d6",
    90: "#8a8478", 91: "#ff8b7a", 92: "#9be08a", 93: "#ffe08a",
    94: "#a9c4ff", 95: "#e2b0f0", 96: "#9aeeee", 97: "#ffffff",
}
BG = {
    40: "#1a1814", 41: "#6a2820", 42: "#244820", 43: "#6a5418",
    44: "#1c3058", 45: "#4a2858", 46: "#1a4848", 47: "#3a3830",
    100: "#2a2824", 101: "#8a3830", 102: "#346830", 103: "#8a7428",
    104: "#2c4070", 105: "#6a3870", 106: "#2a5858", 107: "#5a5850",
}
TOKEN = re.compile(r"\x1b\[([0-9;]*)m|(?<![A-Za-z0-9])((?:\d{1,3};)*\d{1,3})m")


def escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def xterm(n: int) -> str:
    if n < 16:
        base = [30, 31, 32, 33, 34, 35, 36, 37, 90, 91, 92, 93, 94, 95, 96, 97]
        return FG[base[n]]
    if n < 232:
        n -= 16
        r, g, b = n // 36, (n // 6) % 6, n % 6
        step = (0, 95, 135, 175, 215, 255)
        return f"#{step[r]:02x}{step[g]:02x}{step[b]:02x}"
    grey = 8 + (n - 232) * 10
    return f"#{grey:02x}{grey:02x}{grey:02x}"


def apply_sgr(params: str, fg: str | None, bg: str | None, bold: bool):
    parts = [int(p) for p in params.split(";") if p != ""] or [0]
    i = 0
    while i < len(parts):
        code = parts[i]
        if code == 0:
            fg, bg, bold = None, None, False
        elif code == 1:
            bold = True
        elif code == 22:
            bold = False
        elif code == 39:
            fg = None
        elif code == 49:
            bg = None
        elif code in FG:
            fg = FG[code]
        elif code in BG:
            bg = BG[code]
        elif code in (38, 48) and i + 1 < len(parts):
            if parts[i + 1] == 5 and i + 2 < len(parts):
                colour = xterm(parts[i + 2])
                i += 2
            elif parts[i + 1] == 2 and i + 4 < len(parts):
                colour = f"#{parts[i+2]:02x}{parts[i+3]:02x}{parts[i+4]:02x}"
                i += 4
            else:
                i += 1
                continue
            if code == 38:
                fg = colour
            else:
                bg = colour
        i += 1
    return fg, bg, bold


def paint(text: str, fg, bg, bold) -> str:
    style = []
    if fg:
        style.append(f"color:{fg}")
    if bg:
        style.append(f"background:{bg}")
    if bold:
        style.append("font-weight:bold")
    body = escape(text)
    if not style or not body:
        return body
    return f'<span style="{";".join(style)}">{body}</span>'


def colourise(text: str, state: dict) -> str:
    out = []
    pos = 0
    for match in TOKEN.finditer(text):
        out.append(paint(text[pos:match.start()], state["fg"], state["bg"], state["bold"]))
        params = match.group(1) if match.group(1) is not None else match.group(2)
        state["fg"], state["bg"], state["bold"] = apply_sgr(
            params, state["fg"], state["bg"], state["bold"]
        )
        pos = match.end()
    out.append(paint(text[pos:], state["fg"], state["bg"], state["bold"]))
    return "".join(out)


ANSI = re.compile(r"\x1b\[[0-9;]*m")
HP = re.compile(r"Hp:\s*(\d+)\s*\((\d+)\)\s*Gp:\s*(\d+)\s*\((\d+)\)\s*Xp:\s*(\d+)")
PREPARE = re.compile(r"You prepare to attack (.+?)\.")
KILL = re.compile(r"You kill (.+?)\.")
ARRIVE = re.compile(r"^(.{1,80}) arrives\b", re.M)


def fight_summary(text: str) -> dict:
    """Latest combat line from the plain log. Red at the 20% flee point."""
    plain = ANSI.sub("", text[-24000:].replace("\r", ""))
    tail = plain[-20000:]
    prompts = list(HP.finditer(tail))
    prepares = list(PREPARE.finditer(tail))
    kills = list(KILL.finditer(tail))
    if not prompts and not prepares:
        return {"fight": "No fight yet.", "tone": "ok"}
    hp = prompts[-1] if prompts else None
    last_prepare = prepares[-1].start() if prepares else -1
    last_kill = kills[-1].start() if kills else -1
    fighting = last_prepare > last_kill and "You are dead" not in tail[last_prepare:]
    who = ""
    if prepares:
        who = prepares[-1].group(1).strip()
    elif kills:
        who = kills[-1].group(1).strip()
    if hp:
        cur, full, gp, gpfull, xp = (int(n) for n in hp.groups())
        pct = round(100 * cur / full) if full else 0
        vitals = f"Hp {cur}/{full} ({pct}%)  Gp {gp}/{gpfull}  Xp {xp}"
    else:
        cur = full = pct = 0
        vitals = "No hit-point line yet"
    since = tail[last_prepare:] if last_prepare >= 0 else ""
    arrivals = [m.group(1).strip() for m in ARRIVE.finditer(since) if fighting]
    if "You are dead" in tail[-1500:]:
        return {"fight": f"Dead. {vitals}", "tone": "bad"}
    if fighting:
        extra = ""
        if arrivals:
            extra = "  Also here: " + ", ".join(arrivals[-3:])
        tone = "bad" if (full and pct <= 20) or arrivals else "warn"
        label = "FLEE" if full and pct <= 20 else "Fighting"
        return {"fight": f"{label}: {who}. {vitals}.{extra}", "tone": tone}
    if kills and last_kill > last_prepare:
        return {"fight": f"Killed {kills[-1].group(1).strip()}. {vitals}.", "tone": "ok"}
    return {"fight": f"Not fighting. {vitals}.", "tone": "ok"}


MAP_GLYPHS = set("*$@&+#%|^-=/\\xX")
MAP_COLS = 12
VIEW_W = 13
VIEW_H = 11


def plain_text(line: str) -> str:
    return TOKEN.sub("", line).replace("\r", "")


def desc_start(plain: str) -> int | None:
    """First room-text letter. Map glyph x is not the description."""
    for i, ch in enumerate(plain):
        if ch.isalpha() and ch not in MAP_GLYPHS:
            return i
    return None


def map_prefix(line: str) -> str | None:
    """Map glyphs sit to the left of the room text, including rows that use x."""
    plain = plain_text(line)
    start = desc_start(plain)
    prefix = plain if start is None else plain[:start]
    if not any(ch in MAP_GLYPHS for ch in prefix):
        return None
    if any(ch not in MAP_GLYPHS and ch != " " for ch in prefix):
        return None
    return prefix


def line_cells(line: str) -> list[tuple[str, str | None, str | None, bool]]:
    state = {"fg": None, "bg": None, "bold": False}
    cells = []
    text = line.replace("\r", "")
    pos = 0
    for match in TOKEN.finditer(text):
        for ch in text[pos:match.start()]:
            cells.append((ch, state["fg"], state["bg"], state["bold"]))
        params = match.group(1) if match.group(1) is not None else match.group(2)
        state["fg"], state["bg"], state["bold"] = apply_sgr(
            params, state["fg"], state["bg"], state["bold"]
        )
        pos = match.end()
    for ch in text[pos:]:
        cells.append((ch, state["fg"], state["bg"], state["bold"]))
    return cells


def latest_map_block(lines: list[str]) -> tuple[int, int, int] | None:
    """Last map block that contains @. Returns start, end, and the @ row."""
    for i in range(len(lines) - 1, -1, -1):
        prefix = map_prefix(lines[i])
        if not prefix or "@" not in prefix:
            continue
        start = i
        while start > 0 and map_prefix(lines[start - 1]):
            start -= 1
        end = i
        while end + 1 < len(lines) and map_prefix(lines[end + 1]):
            end += 1
        return (start, end, i)
    return None


def render_map(text: str) -> str:
    """Colour the latest room map with @ fixed at the centre of the view."""
    blank = (" ", None, None, False)
    grid = [[blank for _ in range(VIEW_W)] for _ in range(VIEW_H)]
    cx, cy = VIEW_W // 2, VIEW_H // 2
    lines = text.splitlines()
    block = latest_map_block(lines)
    if block is None:
        grid[cy][cx] = ("@", FG[33], None, True)
    else:
        start, end, at_row = block
        prefix = map_prefix(lines[at_row]) or ""
        at_col = prefix.index("@") if "@" in prefix else 5
        width = MAP_COLS
        for row in range(start, end + 1):
            row_prefix = map_prefix(lines[row]) or ""
            width = max(width, len(row_prefix.rstrip()), at_col + 1)
        left = max(at_col, width - 1 - at_col)
        view_w = left * 2 + 1
        view_h = max(at_row - start, end - at_row) * 2 + 1
        grid = [[blank for _ in range(view_w)] for _ in range(view_h)]
        cx, cy = view_w // 2, view_h // 2
        for row in range(start, end + 1):
            row_prefix = map_prefix(lines[row]) or ""
            cells = line_cells(lines[row])[:len(row_prefix)]
            while len(cells) < width:
                cells.append(blank)
            vy = cy + (row - at_row)
            if not 0 <= vy < view_h:
                continue
            for col, cell in enumerate(cells[:width]):
                vx = cx + (col - at_col)
                if 0 <= vx < view_w:
                    grid[vy][vx] = cell
        if grid[cy][cx][0] != "@":
            grid[cy][cx] = ("@", FG[33], None, True)
    rows = []
    for row in grid:
        bits = []
        for ch, fg, bg, bold in row:
            bits.append(" " if ch == " " else paint(ch, fg, bg, bold))
        rows.append("".join(bits))
    return "\n".join(rows)


def command_matches(cmd: str, commands: tuple[str, ...], exact: bool = False) -> bool:
    if cmd in commands:
        return True
    if exact:
        return False
    return any(cmd.startswith(name + " ") for name in commands)


def reply_body(lines: list[str], start: int, missing: str) -> str:
    out = []
    for line in lines[start + 1:]:
        plain = plain_text(line)
        stripped = plain.strip()
        if stripped in (">> ''", '>> ""'):
            continue
        if plain.startswith(">> ") or plain.startswith(">"):
            break
        out.append(plain.rstrip())
    body = "\n".join(out).strip()
    return body or missing


def last_reply(text: str, commands: tuple[str, ...], missing: str, exact: bool = False) -> str:
    lines = text.splitlines()
    for i in range(len(lines) - 1, -1, -1):
        plain = plain_text(lines[i]).strip()
        if not (plain.startswith(">> '") and plain.endswith("'")):
            continue
        if command_matches(plain[4:-1], commands, exact):
            return reply_body(lines, i, missing)
    return missing


def keep_person(name: str) -> str:
    """Clean a room name and drop scenery that is not a person."""
    cleaned = hunt_loop.clean_being(name)
    cleaned = re.sub(r"^the\s+", "", cleaned, flags=re.I).strip()
    low = cleaned.lower()
    if not cleaned or low == "here" or re.search(r"\b(?:corpse|pole|signpost|note)\b", low):
        return ""
    directions = r"(?:northeast|northwest|southeast|southwest|north|south|east|west|up|down)"
    if re.fullmatch(rf"{directions}(?:(?:\s*,\s*|\s+and\s+|\s+){directions})*", low):
        return ""
    return cleaned


def person_names(clause: str) -> list[str]:
    """Split a Discworld name list such as 'A and B, C and D'."""
    clause = re.sub(r"black and white", "black\0white", clause, flags=re.I)
    clause = clause.replace(",", " and ")
    names = []
    for part in re.split(r"\band\b", clause, flags=re.I):
        name = part.replace("black\0white", "black and white").strip().strip(".")
        if name:
            names.append(name)
    return names


def event_lines(lines: list[str]) -> list[str]:
    """Join a wrapped arrival or leave onto the name line above it."""
    joined = []
    i = 0
    while i < len(lines):
        stripped = re.sub(r"^>\s*", "", lines[i].strip())
        nxt = ""
        if i + 1 < len(lines):
            nxt = re.sub(r"^>\s*", "", lines[i + 1].strip())
        next_verb = bool(nxt and re.match(r"^(?:arrives?|leaves?)\b", nxt, re.I))
        unfinished = bool(
            re.search(r"\b(?:arrives?\s+from|leaves?)\s*(?:the)?\s*$", stripped, re.I)
        )
        next_dir = bool(
            nxt
            and re.match(
                r"^(?:the\s+)?(?:north|south|east|west|northeast|northwest|southeast|southwest|up|down|above|below|in|out)\b",
                nxt,
                re.I,
            )
        )
        continues_place = bool(
            unfinished
            and nxt
            and not nxt.startswith(">>")
            and re.search(r"\b(?:leave|leaves)\s*$", stripped, re.I)
        )
        if next_verb or (unfinished and next_dir) or continues_place:
            stripped = (stripped + " " + nxt).strip()
            i += 1
        if stripped:
            joined.append(stripped)
        i += 1
    return joined


def recent_text(text: str, window: int = 40000) -> str:
    """Prefer the live tail. Fall back to the whole log if the tail has no room."""
    if len(text) <= window:
        return text
    tail = text[-window:]
    if "obvious exit" in hunt_loop.plain(tail).lower():
        return tail
    return text


_LEAVE_DIR = (
    r"(?:northeast|northwest|southeast|southwest|north|south|east|west|"
    r"up|down|in|out|backward|forward)"
)
_DEPARTURE = re.compile(
    rf"^(?P<who>.+?)\s+"
    rf"(?:moves?(?:\s+{_LEAVE_DIR})?\s+and\s+)?"
    rf"leaves?\s+"
    rf"(?!(?:it|them|very|little)\b)"
    rf"(?:{_LEAVE_DIR}\b|the\s+\S|a\s+stall\b|into\s+\S|through\s+\S|"
    rf"(?:[A-Z][\w']*|of|the)(?:\s+(?:[A-Z][\w']*|of|the))*\.?\s*$)",
    re.I,
)


def departure_names(line: str):
    """Names in '<person> leaves <direction>' and '<person> moves ... and leaves ...'."""
    stripped = re.sub(r"^>\s*", "", line.strip())
    match = _DEPARTURE.match(stripped)
    if not match:
        return None
    who = match.group("who").strip()
    low = who.lower()
    if low.startswith("you ") or low == "you":
        return None
    if "noise of" in low or "falls behind you" in low:
        return None
    if re.search(r"\b(?:corpse|remains)\b", low) and "leaves" in stripped.lower():
        # "recovers the corpse ... and leaves it here" is not someone leaving the room.
        if re.search(r"\bleaves?\s+(?:it|them)\b", stripped, re.I):
            return None
    names = []
    for name in person_names(who):
        count = 1
        words = name.split()
        if words and words[0].lower() in {
            "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
        }:
            count = {
                "two": 2, "three": 3, "four": 4, "five": 5,
                "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
            }[words[0].lower()]
            name = " ".join(words[1:])
        names.extend([name] * count)
    return names


def room_people(text: str) -> list[str]:
    """Living people in the latest room, updated by later arrivals, leaves, and kills."""
    plain = hunt_loop.plain(recent_text(text))
    at = plain.lower().rfind("obvious exit")
    if at < 0:
        return []
    start = plain.rfind("\n", 0, at)
    room = plain[start + 1 :]
    counts = {}
    order = []

    def add(name: str) -> None:
        cleaned = keep_person(name)
        if not cleaned:
            return
        low = cleaned.lower()
        if low not in counts:
            order.append(cleaned)
            counts[low] = 0
        counts[low] += 1

    def remove(name: str) -> None:
        cleaned = keep_person(name)
        if not cleaned:
            return
        low = cleaned.lower()
        if counts.get(low):
            counts[low] -= 1
            return
        # The list can keep a count in the name, as in "two bodyguards".
        wanted = re.sub(r"^(?:two|three|four|five|six|seven|eight|nine|ten)\s+", "", low)
        words = {
            "two": 2, "three": 3, "four": 4, "five": 5,
            "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
        }
        for index, shown in enumerate(order):
            key = shown.lower()
            if not counts.get(key):
                continue
            parts = key.split()
            prefix = words.get(parts[0]) if parts else None
            base = " ".join(parts[1:]) if prefix else key
            same = base == wanted or base.rstrip("s") == wanted.rstrip("s")
            if not same:
                continue
            if prefix and prefix > 1:
                counts[key] -= 1
                if counts[key] <= 0:
                    reduced = prefix - 1
                    number = {v: k for k, v in words.items()}.get(reduced, str(reduced))
                    label = base if reduced == 1 else f"{number} {base}"
                    if reduced == 1 and base.endswith("s") and not base.endswith("ss"):
                        label = base[:-1]
                    order[index] = label
                    counts[label.lower()] = 1
                    counts[key] = 0
                return
            counts[key] -= 1
            return

    for name in hunt_loop.beings(room):
        add(name)
    for stripped in event_lines(plain[at:].splitlines()[1:]):
        arrived = re.match(r"^(.+?)\s+arrives? from\b", stripped, re.I)
        if arrived:
            for name in person_names(arrived.group(1)):
                add(name)
            continue
        killed = re.match(r"^You kill (?:the |a |an )?(.+?)\.?$", stripped, re.I)
        if killed:
            remove(killed.group(1))
            continue
        dead = re.match(r"^(?:The |A |An )?(.+?) is dead\.?$", stripped, re.I)
        if dead:
            remove(dead.group(1))
            continue
        corpse = re.search(r"\bcorpse of (?:a |an |the )?(.+?)(?:\.|$)", stripped, re.I)
        if corpse:
            remove(corpse.group(1))
            continue
        left = departure_names(stripped)
        if left is not None:
            for name in left:
                remove(name)
    shown = []
    for name in order:
        n = counts.get(name.lower(), 0)
        if n > 0:
            shown.append(name if n == 1 else f"{n} {name}")
    return shown


CONTAINERS = (
    ("Backpack", ("look in backpack", "l bp", "look bp", "look backpack"), "This is a large canvas backpack"),
    ("Pouch", ("look pouch", "look in pouch", "l po"), "It is a durable simple brown leather shoulder pouch"),
    ("Satchel", ("l sa", "look sa", "look satchel", "look in satchel"), "It is a durable brown linen medium satchel"),
    ("Waterskin", ("look waterskin", "look waterbottle"), "Camel skin has been scraped clean"),
    ("Scabbards", ("look scabbards", "l scabbards"), "A long, curved scabbard"),
)


def output_line(line: str) -> str:
    plain = plain_text(line).rstrip()
    if plain.startswith(">") and not plain.startswith(">>"):
        plain = plain[1:]
        if plain.startswith(" "):
            plain = plain[1:]
    return plain.rstrip()


def container_result(lines: list[str], start: int, signature: str) -> tuple[str, bool]:
    """Return the result of one container look and whether that look has finished.

    A command that the game queues prints "Queued command: ..." and its
    description can arrive after a later command echo and prompt.
    """
    signatures = tuple(item[2] for item in CONTAINERS)
    body = []
    found_signature = False
    failure = ""
    ended = False
    for line in lines[start + 1:]:
        plain = output_line(line)
        stripped = plain.strip()
        if plain.startswith(">> "):
            if found_signature:
                ended = True
                break
            continue
        if not stripped or stripped in (">> ''", '>> ""'):
            continue
        if stripped.startswith("Queued command:"):
            continue
        if not found_signature:
            if stripped.startswith(signature):
                found_signature = True
                body.append(plain)
                continue
            if stripped.startswith("Cannot find") or "no match" in stripped.lower():
                failure = stripped
                break
            continue
        if any(stripped.startswith(other) for other in signatures if other != signature):
            ended = True
            break
        if stripped.startswith("(One)") or stripped.startswith("(one)"):
            ended = True
            break
        if stripped.startswith("You ") and "condition" not in stripped:
            ended = True
            break
        body.append(plain)
    if found_signature:
        text = "\n".join(body).strip()
        last = body[-1].strip() if body else ""
        finished_line = last in (
            "It is open.",
            "It is closed.",
        ) or bool(re.search(r"^It is in .+ condition\.$", last))
        has_condition = "condition" in text
        return text, has_condition and (ended or finished_line)
    if failure:
        return failure, True
    return "", False


def container_listing(lines: list[str]) -> tuple[str, bool]:
    """Latest listing of every carried container, and whether all looks finished."""
    latest = {}
    for i, line in enumerate(lines):
        plain = plain_text(line).strip()
        if not (plain.startswith(">> '") and plain.endswith("'")):
            continue
        cmd = plain[4:-1]
        for label, commands, signature in CONTAINERS:
            if command_matches(cmd, commands):
                latest[label] = i
    sections = []
    ready = True
    for label, commands, signature in CONTAINERS:
        if label not in latest:
            ready = False
            continue
        body, done = container_result(lines, latest[label], signature)
        if not done:
            ready = False
        if body:
            sections.append(label + ":\n" + body)
    return ("\n\n".join(sections) if sections else "No containers seen yet."), ready


def container_texts(text: str) -> str:
    """Show the latest look at each carried container."""
    return container_listing(text.splitlines())[0]


def skill_trees(text: str) -> dict:
    """Show adventuring, fighting, and crafts skill trees separately."""
    return {
        "adventuring": last_reply(text, ("skills ad", "skills adventuring"), "No adventuring tree seen yet.", exact=True),
        "fighting": last_reply(text, ("skills fi", "skills fighting"), "No fighting tree seen yet.", exact=True),
        "crafts": last_reply(text, ("skills cr", "skills crafts"), "No crafts tree seen yet.", exact=True),
    }


def panel_texts(text: str) -> dict:
    """Latest inv, skills, containers, and score, found in one backward scan."""
    lines = text.splitlines()
    wanted = (
        ("inv", ("inv",), False, "No inventory seen yet."),
        ("adventuring", ("skills ad", "skills adventuring"), True, "No adventuring tree seen yet."),
        ("fighting", ("skills fi", "skills fighting"), True, "No fighting tree seen yet."),
        ("crafts", ("skills cr", "skills crafts"), True, "No crafts tree seen yet."),
        ("score", ("score",), False, "No score seen yet."),
    )
    found = {}
    for i in range(len(lines) - 1, -1, -1):
        if len(found) == len(wanted):
            break
        plain = plain_text(lines[i]).strip()
        if not (plain.startswith(">> '") and plain.endswith("'")):
            continue
        cmd = plain[4:-1]
        for key, commands, exact, missing in wanted:
            if key not in found and command_matches(cmd, commands, exact):
                found[key] = reply_body(lines, i, missing)
    pack, pack_ready = container_listing(lines)
    return {
        "inv": found.get("inv", "No inventory seen yet."),
        "skills": {
            "adventuring": found.get("adventuring", "No adventuring tree seen yet."),
            "fighting": found.get("fighting", "No fighting tree seen yet."),
            "crafts": found.get("crafts", "No crafts tree seen yet."),
        },
        "pack": pack,
        "packReady": pack_ready,
        "score": found.get("score", "No score seen yet."),
    }


def render_log() -> str:
    if not LOG.exists():
        return "(waiting for the game)"
    text = LOG.read_text(encoding="utf-8", errors="replace")
    return render_log_text(text)


def render_log_text(text: str) -> str:
    lines = text.splitlines()[-500:]
    state = {"fg": None, "bg": None, "bold": False}
    parts = []
    for line in lines:
        if line.startswith(">> "):
            parts.append(f'<span class="cmd">{escape(line)}</span>')
            state = {"fg": None, "bg": None, "bold": False}
        else:
            parts.append(colourise(line, state))
    body = "\n".join(parts)
    return body or "(waiting for the game)"


PLAN_LOCK = threading.Lock()
PLAN = {
    "hunt": "",
    "route": "",
    "purpose": "",
    "notes": "",
    "last": "",
    "busy": False,
    "waiting_fight": False,
    "message": "Keypad planning is idle.",
}


HUNT_LOGS = (
    ("_morpork.py", ROOT / "morpork.log"),
    ("_waycir.py", ROOT / "waycir.log"),
    ("_longhunt.py", ROOT / "longhunt.log"),
)
_PROGRESS = {"at": 0.0, "commands": "", "text": ""}


def python_commands() -> str:
    now = time.time()
    if now - _PROGRESS["at"] < 5 and _PROGRESS["commands"]:
        return _PROGRESS["commands"]
    try:
        out = subprocess.check_output(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python' } | ForEach-Object { $_.CommandLine }",
            ],
            text=True,
            errors="replace",
        )
    except (OSError, subprocess.CalledProcessError):
        out = ""
    _PROGRESS["at"] = now
    _PROGRESS["commands"] = out
    return out


def progress_from_log(path: Path) -> str:
    """Completed step and route length from a live hunt log."""
    if not path.exists():
        return ""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    total = None
    current = 0
    for line in lines:
        found = re.search(r"steps=(\d+)\s+start=(\d+)", line)
        if found:
            total = int(found.group(1))
            current = int(found.group(2))
            continue
        step = re.match(r"(\d+)\s+\S+", line)
        if step and total is not None:
            current = int(step.group(1))
            continue
        if total is not None and line.startswith("step "):
            current += 1
    if total is None:
        found = None
        for line in lines:
            match = re.search(r"steps=(\d+)", line)
            if match and line.startswith("LONG"):
                total = int(match.group(1))
                current = 0
        if total is None:
            return ""
        for line in lines:
            if line.startswith("step "):
                current += 1
    if total is None:
        return ""
    tail = "\n".join(lines[-8:])
    if "CIRCUIT DONE" in tail or "FAULT" in tail or "HALT" in tail:
        return ""
    # Steps are numbered from 1. The last step is total/total.
    # _qfil prints "step <dir>" after a completed move, so the step underway is the next number.
    if "DONE" in tail or current >= total:
        shown = total
    else:
        shown = current + 1
    return f"{shown}/{total}"


def qfil_progress() -> str:
    """Live _qfil.py step, counted from 1 through the saved route length."""
    folder = Path(r"C:\Users\Administrator\.grok\agent-host\projects\C-mud\terminals")
    if not folder.exists():
        return ""
    newest = None
    newest_mtime = 0.0
    for path in folder.glob("*.txt"):
        try:
            head = path.read_text(encoding="utf-8", errors="replace")[:400]
        except OSError:
            continue
        if "_qfil.py" not in head or "status: running" not in head:
            continue
        mtime = path.stat().st_mtime
        if mtime >= newest_mtime:
            newest = path
            newest_mtime = mtime
    if newest is None:
        return ""
    return progress_from_log(newest)


def hunt_progress() -> str:
    """x/n while a hunt walker or keypad hunt is active. Empty otherwise."""
    commands = python_commands()
    for script, log_path in HUNT_LOGS:
        if script in commands:
            text = progress_from_log(log_path)
            if text:
                return text
    if "_qfil.py" in commands:
        text = qfil_progress()
        if text:
            return text
    with PLAN_LOCK:
        hunt = PLAN["hunt"]
        route = PLAN["route"] or hunt
    if not hunt:
        return ""
    count = len(disc_db.load_route(route))
    return f"{count}/{count}"


def plan_state() -> dict:
    with PLAN_LOCK:
        return dict(PLAN)


def set_plan(**fields) -> dict:
    with PLAN_LOCK:
        PLAN.update(fields)
        return dict(PLAN)


def fight_writer_running() -> bool:
    """True when a hunt command writer other than this spectator is alive."""
    try:
        out = subprocess.check_output(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python' } | ForEach-Object { $_.CommandLine }",
            ],
            text=True,
            errors="replace",
        )
    except (OSError, subprocess.CalledProcessError):
        return False
    for line in out.splitlines():
        low = line.lower()
        if "python" not in low:
            continue
        if "spectator.py" in low or "play_session.py" in low or "_roommap.py" in low:
            continue
        if "mon.py" in low:
            continue
        return True
    return False


def hunt_walker_running() -> bool:
    """True when a python command writer other than this spectator or play_session is alive."""
    try:
        out = subprocess.check_output(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python' } | ForEach-Object { $_.CommandLine }",
            ],
            text=True,
            errors="replace",
        )
    except (OSError, subprocess.CalledProcessError):
        return False
    for line in out.splitlines():
        low = line.lower()
        if "python" not in low:
            continue
        if "spectator.py" in low or "play_session.py" in low or "_roommap.py" in low:
            continue
        if "mon.py" in low:
            continue
        return True
    return False


def resolve_route(name: str) -> str:
    """Use the named route, or the route already linked to that hunt."""
    disc_db.ensure()
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute("SELECT name FROM dbo.route WHERE name = ?", name)
        if cur.fetchone():
            return name
        cur.execute(
            """
            SELECT r.name
            FROM dbo.hunt h
            JOIN dbo.route r ON r.route_id = h.route_id
            WHERE h.name = ?
            """,
            name,
        )
        row = cur.fetchone()
        return row[0] if row and row[0] else name


def room_note(room: str) -> str:
    text = hunt_loop.plain(room)
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(">>") or stripped.startswith(">"):
            continue
        if "obvious exit" in stripped.lower():
            break
        lines.append(stripped)
    blob = " ".join(lines)
    blob = " ".join(blob.split())
    sentence = blob.split(".")[0].strip()
    return (sentence or blob)[:180]


def blocked_move(text: str) -> bool:
    low = hunt_loop.plain(text).lower()
    return any(mark in low for mark in BLOCKED)


def has_arrival(text: str) -> bool:
    return "obvious exit" in hunt_loop.plain(text).lower()


def send_safe(cmd: str, timeout: float = 40) -> str:
    """hunt_loop.send halts the process on a blocked direction. Keep the spectator up."""
    try:
        return hunt_loop.send(cmd, timeout=timeout)
    except SystemExit:
        return hunt_loop.console()[-4000:]


def is_dark(text: str) -> bool:
    return "it's dark here, isn't it" in hunt_loop.plain(text).lower()


def light_if_dark(room: str) -> str:
    """Dark rooms hide the description. Flick the ring, then look once."""
    if not is_dark(room):
        return room
    send_safe("flick ring", timeout=20)
    send_safe("look")
    return hunt_loop.latest_room(hunt_loop.console())


def current_room(already_looked: bool = False) -> str:
    room = hunt_loop.latest_room(hunt_loop.console())
    if has_arrival(room) or already_looked:
        return room
    send_safe("look")
    return hunt_loop.latest_room(hunt_loop.console())


def wait_until_clear() -> None:
    deadline = time.time() + 180
    while time.time() < deadline:
        if not hunt_loop.still_fighting(hunt_loop.console()):
            return
        hunt_loop.draw_for_combat()
        time.sleep(0.4)


def record_step(direction: str, note: str) -> None:
    route = PLAN["route"]
    hunt = PLAN["hunt"]
    steps = disc_db.load_route(route)
    steps.append((direction, note))
    purpose = PLAN["purpose"] or "Keypad hunt planned from the spectator."
    notes = PLAN["notes"] or "Recorded valid keypad moves only."
    disc_db.save_route(route, steps, purpose, hunt, notes)
    set_plan(purpose=purpose, notes=notes, last=f"{direction} — {note}" if note else direction)


def start_hunt(name: str) -> dict:
    name = (name or "").strip()
    if not name:
        return set_plan(message="Keypad planning is idle.")
    if hunt_walker_running():
        return set_plan(message="Another hunt walker is running. Stop it before planning.")
    with PLAN_LOCK:
        if PLAN["busy"]:
            return dict(PLAN)
    route = resolve_route(name)
    steps = disc_db.load_route(route)
    purpose, notes = disc_db.route_meta(route)
    hunt_purpose, hunt_notes = disc_db.route_meta(name)
    purpose = purpose or hunt_purpose
    notes = notes or hunt_notes
    existed = bool(steps) or bool(purpose) or route != name
    if not existed:
        with disc_db.connect() as con:
            cur = con.cursor()
            cur.execute("SELECT hunt_id FROM dbo.hunt WHERE name = ?", name)
            existed = bool(cur.fetchone())
            if not existed:
                cur.execute("SELECT route_id FROM dbo.route WHERE name = ?", route)
                existed = bool(cur.fetchone())
    if not purpose:
        purpose = "Keypad hunt planned from the spectator."
    if not notes:
        notes = "Recorded valid keypad moves only."
    if not existed:
        disc_db.save_route(route, [], purpose, name, notes)
        message = f"Created hunt {name}. Keypad steps will be saved."
    else:
        message = f"Appending to hunt {name}. {len(steps)} saved steps."
    return set_plan(
        hunt=name,
        route=route,
        purpose=purpose,
        notes=notes,
        last="",
        message=message,
    )


def plan_key(code: str) -> dict:
    cmd = KEY_CMD.get(code or "")
    if not cmd:
        return plan_state()
    with PLAN_LOCK:
        if not PLAN["hunt"]:
            PLAN["message"] = "Keypad planning is idle."
            return dict(PLAN)
        if PLAN["busy"]:
            PLAN["message"] = "Busy. Wait for the move or fight to finish."
            return dict(PLAN)
        PLAN["busy"] = True
        PLAN["waiting_fight"] = False
        PLAN["message"] = f"Sending {cmd}."
    try:
        if hunt_walker_running():
            set_plan(message="Another hunt walker is running. Stop it before planning.")
        elif cmd == "look":
            send_safe("look")
            light_if_dark(hunt_loop.latest_room(hunt_loop.console()))
            hunt_loop.loot_precious(hunt_loop.latest_room(hunt_loop.console()))
            set_plan(message="Look sent. Look is not recorded.")
        else:
            reply = send_safe(cmd)
            looked = False
            if blocked_move(reply) or not has_arrival(reply):
                set_plan(message=f"{cmd} was not recorded.")
            else:
                room = current_room(already_looked=looked)
                room = light_if_dark(room)
                note = room_note(room)
                record_step(cmd, note)
                set_plan(waiting_fight=True, message=f"Recorded {cmd}. Considering and fighting.")
                try:
                    with hunt_loop.fight_anywhere():
                        hunt_loop.fight_room(room)
                except SystemExit:
                    pass
                hunt_loop.loot_precious(hunt_loop.latest_room(hunt_loop.console()))
                wait_until_clear()
                set_plan(waiting_fight=False, message=f"Ready. Last valid step: {PLAN['last']}.")
    except Exception as err:
        set_plan(waiting_fight=False, message=f"Planner error: {err}")
    finally:
        set_plan(busy=False, waiting_fight=False)
    return plan_state()


def queue_command(cmd: str) -> dict:
    """Append one emergency command. play_session.py sends it from cmds.txt."""
    text = " ".join(str(cmd).splitlines()).strip()
    if not text:
        return {"ok": False, "message": "Type a command first."}
    if text == "[[QUITSESSION]]":
        return {"ok": False, "message": "That command is not allowed here."}
    with CMD_LOCK:
        with CMDS.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")
    return {"ok": True, "message": "Queued: " + text}


FIGHT_LOCK = threading.Lock()
FIGHT = {"busy": False, "message": "", "target": ""}


def fight_state() -> dict:
    with FIGHT_LOCK:
        return dict(FIGHT)


def set_fight(**fields) -> dict:
    with FIGHT_LOCK:
        FIGHT.update(fields)
        return dict(FIGHT)


def bare_person(name: str) -> str:
    return re.sub(r"^\d+\s+", "", str(name).strip())


def room_target(name: str) -> str:
    """Return the live room name for a selected list row, or empty."""
    raw = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""
    want = bare_person(name).lower()
    if not want:
        return ""
    for item in room_people(raw):
        if bare_person(item).lower() == want:
            return bare_person(item)
    return ""


def person_alive(people: list[str], idword: str) -> bool:
    for item in people:
        bare = bare_person(item)
        if hunt_loop.prey_id(bare) == idword or idword in bare.lower():
            return True
    return False


def run_manual_fight(name: str) -> None:
    """Attack the selected person, run specials, then sheathe and loot."""
    idword = hunt_loop.prey_id(name)
    mark = len(hunt_loop.console())
    try:
        if not idword:
            set_fight(message="No target.")
            return
        if hunt_loop.still_fighting(hunt_loop.console()):
            set_fight(message=f"Killing {name}.")
            hunt_loop.draw_for_combat()
            hunt_loop.send(f"kill {idword}")
        else:
            set_fight(message=f"Fighting {name}.")
            if hunt_loop.sabre_held():
                hunt_loop.send("sheathe sabre")
            hunt_loop.send(f"clubiai {idword}")
        hunt_loop._spec_at = 0
        hunt_loop._spec_stop = False
        hunt_loop._spec_i = 0
        quiet_since = time.time()
        saw_combat = False
        while True:
            text = hunt_loop.console()
            low = text[mark:].lower()
            if "your feet run away" in low:
                set_fight(message="Fled. Weapons stay out.")
                return
            if "you cannot attack" in low or "temporary pacifist" in low:
                if not hunt_loop.still_fighting(hunt_loop.console()):
                    if hunt_loop.club_held() or hunt_loop.sabre_held():
                        hunt_loop.send("sh")
                set_fight(message="Attack failed.")
                return
            people = room_people(text)
            fighting_now = hunt_loop.still_fighting(text)
            target_alive = person_alive(people, idword)
            if fighting_now:
                saw_combat = True
                quiet_since = time.time()
                hunt_loop.draw_for_combat()
                if not target_alive and people:
                    name = bare_person(people[0])
                    idword = hunt_loop.prey_id(name) or idword
                    set_fight(message=f"Killing {name}.", target=name)
                    hunt_loop.send(f"kill {idword}")
                hunt_loop.try_special(idword, text[-8000:].lower())
            elif (saw_combat or "you kill" in low) and not target_alive:
                break
            elif time.time() - quiet_since >= 10:
                hunt_loop.close_fight()
                break
            time.sleep(0.4)
        hunt_loop.sheathe_and_loot()
        set_fight(message="Fight over.")
    except Exception as err:
        set_fight(message=f"Fight error: {err}")
    finally:
        set_fight(busy=False)


def queue_consider(name: str) -> dict:
    """Queue consider for the selected person in this room."""
    target = room_target(name)
    if not target:
        return {"ok": False, "message": "Select someone in this room."}
    idword = hunt_loop.prey_id(target)
    if not idword:
        return {"ok": False, "message": "No target."}
    return queue_command("consider " + idword)


def queue_fight(name: str) -> dict:
    """Start one manual fight. Refuse while a hunt writer is already sending."""
    if fight_writer_running():
        return {"ok": False, "message": "Another hunt walker is running."}
    target = room_target(name)
    if not target:
        return {"ok": False, "message": "Select someone in this room."}
    with FIGHT_LOCK:
        if FIGHT["busy"]:
            return {"ok": False, "message": "A fight is already underway."}
        FIGHT.update(busy=True, message="Fighting " + target + ".", target=target)
    threading.Thread(target=run_manual_fight, args=(target,), daemon=True).start()
    return {"ok": True, "message": "Fighting " + target + "."}


def console_text() -> str:
    """Keep the console in memory and read only the bytes added since last time."""
    if not LOG.exists():
        _log_cache["size"] = -1
        _log_cache["text"] = ""
        return ""
    size = LOG.stat().st_size
    if size == _log_cache["size"]:
        return _log_cache["text"]
    if size < _log_cache["size"] or _log_cache["size"] < 0:
        text = LOG.read_text(encoding="utf-8", errors="replace")
    else:
        with LOG.open("rb") as handle:
            handle.seek(_log_cache["size"])
            text = _log_cache["text"] + handle.read().decode("utf-8", errors="replace")
    _log_cache["size"] = size
    _log_cache["text"] = text
    return text


def live_view() -> dict:
    """Render the log once per console change. SSE clients share that result."""
    global _view_key, _view_body
    if LOG.exists():
        stat = LOG.stat()
        key = (stat.st_mtime_ns, stat.st_size)
    else:
        key = None
    with VIEW_LOCK:
        if key == _view_key and _view_body is not None:
            return _view_body
        raw = console_text() if key else ""
        summary = fight_summary(raw)
        body = {
            "log": render_log_text(raw),
            "fight": summary["fight"],
            "tone": summary["tone"],
            "map": render_map(raw),
            "panels": panel_texts(raw),
            "people": room_people(raw),
            "fighting": hunt_loop.still_fighting(raw[-30000:]),
        }
        _view_key = key
        _view_body = body
        return body


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/plan/state"):
            data = json.dumps(plan_state()).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if self.path.startswith("/events"):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            last = None
            try:
                while True:
                    view = live_view()
                    packet = dict(view)
                    packet["plan"] = plan_state()
                    packet["fightjob"] = fight_state()
                    packet["huntstep"] = hunt_progress()
                    encoded = json.dumps(packet)
                    if encoded != last:
                        self.wfile.write(f"data: {encoded}\n\n".encode("utf-8"))
                        self.wfile.flush()
                        last = encoded
                    time.sleep(0.1)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError, OSError):
                return
            return
        data = PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            body = {}
        if self.path.startswith("/cmd"):
            payload = queue_command(str(body.get("cmd", "")))
        elif self.path.startswith("/plan/start"):
            payload = start_hunt(str(body.get("name", "")))
        elif self.path.startswith("/plan/key"):
            payload = plan_key(str(body.get("code", "")))
        elif self.path.startswith("/consider"):
            payload = queue_consider(str(body.get("name", "")))
        elif self.path.startswith("/fight"):
            payload = queue_fight(str(body.get("name", "")))
        else:
            payload = {"message": "Unknown planner path."}
        data = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        return


class DualServer(ThreadingHTTPServer):
    address_family = socket.AF_INET6
    daemon_threads = True

    def server_bind(self):
        self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        super().server_bind()


if __name__ == "__main__":
    DualServer(("::", PORT), Handler).serve_forever()
