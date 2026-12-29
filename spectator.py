"""Spectator page. Pushes the log whenever a command or screen is written."""
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import daftjunk_minimap
import disc_db
import hunt_loop
import quow_map
import room_map
import route_graph
import _mapgo

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "play-console.txt"
CMDS = ROOT / "cmds.txt"
HOVER_SNAP = ROOT / "hover-panels.json"
VAULT_SNAP = ROOT / "vault-panels.json"
TELL_LOG = ROOT / "tell-log.jsonl"
TELL_SCAN = ROOT / "tell-scan.json"
PORT = 8765
CMD_LOCK = threading.Lock()
VIEW_LOCK = threading.Lock()
HOVER_LOCK = threading.Lock()
HOVER_SEQ = (
    "inv",
    "l containers",
    "skills ad",
    "skills co",
    "skills cr",
    "skills fa",
    "skills fi",
    "skills ma",
    "skills pe",
    "languages",
    "score",
)
SKILL_TREES = (
    "adventuring",
    "covert",
    "crafts",
    "faith",
    "fighting",
    "magic",
    "people",
    "languages",
)
SKILL_COMMANDS = (
    "skills ad",
    "skills co",
    "skills cr",
    "skills fa",
    "skills fi",
    "skills ma",
    "skills pe",
    "languages",
)
_hover_snap = {"key": None, "panels": None, "size": -1, "complete": False, "pending": False}
_vault_snap = {"size": -1, "text": None}
_vault_scan = {"chars": -1, "looks": {}}
_login_watch = {"from": None, "seen": None, "busy": False}
_skill_repair = {"stats": None}
PAGE_TAIL = {"crafts": "husbandry", "magic": "dancing"}
_view_key = None
_view_body = None
_view_seq = 0
_RENDER_LOCK = threading.Lock()
_log_cache = {
    "size": -1,
    "text": "",
    "parts": [],
    "joined": -1,
    "tail": "",
    "fresh": "",
}
_LOG_COND = threading.Condition()
_log_gen = 0
_cmd_cursor = {"size": None, "lines": [], "console_from": None}
CMD_VIEW_LOCK = threading.Lock()
_LOG_LOCK = threading.Lock()
TELL_LOCK = threading.Lock()
_tell_state = {
    "loaded": False,
    "offset": 0,
    "seq": 0,
    "alert": 0,
    "open": False,
    "talker": False,
    "players": set(),
    "records": [],
    "seen": set(),
    "hidden": set(),
}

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
  html, body { height: 100%; overflow-x: hidden; }
  body { margin: 0; height: 100%; overflow: hidden; display: flex; flex-direction: column; background: #12140f; color: #d7d2c4; font: 15px/1.45 Consolas, monospace; }
  html, body, #log { scrollbar-width: thin; scrollbar-color: #3a4230 #12140f; }
  #log::-webkit-scrollbar { width: 10px; background: #12140f; }
  #log::-webkit-scrollbar-track { background: #12140f; }
  #log::-webkit-scrollbar-thumb { background: #3a4230; }
  h1, #status, #plan, #fight { display: none; }
  p { margin: 0; color: #8d927f; }
  .side { position: absolute; top: 6px; right: 12px; z-index: 9; display: flex; flex-direction: row; align-items: flex-start; gap: 6px; }
  #mapbox { position: absolute; top: 6px; right: 40.5px; width: 128px; height: 32px; z-index: 8; }
  #map { position: absolute; top: 0; left: 0; z-index: 8; width: 128px; height: auto; box-sizing: border-box; background: #12140f; border: 1px solid #5a4030; display: flex; flex-direction: column; align-items: center; justify-content: flex-start; overflow: hidden; }
  #daynight { position: absolute; top: 78px; right: 181px; left: auto; z-index: 9; width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; background: #2a3324; color: #e6d39a; border: 1px solid #5a6848; box-sizing: border-box; }
  #compass { position: absolute; top: 6px; right: 171px; left: auto; z-index: 9; width: 43px; height: 42px; box-sizing: border-box; background: #12140f; border: 1px solid #5a4030; }
  #compass::before { content: ''; position: absolute; left: 50%; top: 50%; width: 10px; height: 10px; margin: -5px 0 0 -5px; border: 1px solid #5a6848; border-radius: 50%; box-sizing: border-box; pointer-events: none; }
  #compass::after { content: ''; position: absolute; left: 50%; top: 50%; width: 5px; height: 5px; margin: -2.5px 0 0 -2.5px; background: #e6d39a; border-radius: 50%; pointer-events: none; }
  #bars { position: absolute; top: 129px; left: 0; width: 128px; z-index: 8; display: flex; flex-direction: column; gap: 3px; }
  .bar { position: relative; height: 11px; background: #12140f; border: 1px solid #5a4030; box-sizing: border-box; overflow: hidden; }
  .bar i { display: block; height: 100%; width: 0; }
  #hpbar i { background: #006600; }
  #gpbar i { background: #0000ff; }
  #xpbar i { background: #006600; }
  #burdenbar i { background: #006600; }
  #steprow { display: none; width: 128px; height: 11px; gap: 2px; align-items: stretch; }
  #steprow.on { display: flex; }
  #stepbar { display: none; flex: 1 1 auto; min-width: 0; }
  #stepbar i { background: #8a6a20; }
  #stepcancel { flex: 0 0 14px; width: 14px; height: 11px; padding: 0; border: 1px solid #5a4030; background: #2a3324; color: #e6d39a; font: 10px/9px Consolas, monospace; cursor: pointer; }
  .bar span { position: absolute; inset: 0; color: #e8e2d6; font: 8px/9px Consolas, monospace; text-align: center; }
  #citywrap { position: relative; width: 126px; height: 126px; }
  #citymap { width: 126px; height: 126px; display: block; object-fit: contain; image-rendering: crisp-edges; image-rendering: pixelated; background: #12140f; cursor: pointer; }
  #citymark { position: absolute; left: 0; top: 0; width: 126px; height: 126px; pointer-events: none; image-rendering: pixelated; }
  #fullmap { display: none; position: fixed; inset: 0; z-index: 30; background: #0c0e0a; color: #d7d2c4; flex-direction: column; }
  #fullmap.open { display: flex; }
  #fullmapbar { flex: 0 0 auto; display: flex; gap: 8px; align-items: center; padding: 10px 12px; background: #1c2118; border-bottom: 1px solid #3a4230; }
  #fullmapbar button, #fullmapfoot button { background: #2a3324; color: #e6d39a; border: 1px solid #5a6848; font: 15px Consolas, monospace; padding: 6px 12px; cursor: pointer; }
  #fullmapbar button.on { background: #3d4a30; color: #ffffff; border-color: #9be08a; }
  #fullmapbar button:disabled, #fullmapfoot button:disabled { opacity: 0.35; cursor: default; }
  #fullmapstatus { margin-left: auto; color: #e6d39a; }
  #fullmapview { flex: 1 1 auto; min-height: 0; overflow: auto; position: relative; background: #12140f; cursor: crosshair; touch-action: none; user-select: none; }
  #fullmapview.dragging { cursor: grabbing; }
  #fullmapstage { position: relative; display: inline-block; }
  #fullmapimg { display: block; width: auto; height: auto; max-width: none; max-height: none; object-fit: none; image-rendering: crisp-edges; image-rendering: pixelated; -webkit-user-drag: none; user-select: none; }
  #fullmapdraw { position: absolute; left: 0; top: 0; width: 100%; height: 100%; pointer-events: none; image-rendering: pixelated; }
  #fullmapfoot { flex: 0 0 auto; display: flex; gap: 8px; align-items: center; padding: 10px 12px; background: #1c2118; border-top: 1px solid #3a4230; }
  #fullmapnote { color: #e6d39a; }
  #fullmaphunts { display: none; gap: 6px; flex-wrap: wrap; padding: 8px 12px; background: #161910; border-bottom: 1px solid #3a4230; }
  #fullmaphunts.show { display: flex; }
  #fullmaphunts button { background: #2a3324; color: #e6d39a; border: 1px solid #5a6848; font: 13px Consolas, monospace; padding: 4px 8px; cursor: pointer; }
  #fullmaphunts button.on { border-color: #9be08a; color: #ffffff; }
  #fullmapitemsrow { display: none; padding: 8px 12px; background: #161910; border-bottom: 1px solid #3a4230; }
  #fullmapitemsrow.show { display: flex; }
  #fullmapitems { width: 420px; max-width: 100%; background: #12140f; color: #e6d39a; border: 1px solid #5a6848; font: 15px Consolas, monospace; padding: 6px 8px; }
  #map pre { display: none; }
  #street { margin-top: 0; width: 100%; box-sizing: border-box; padding: 2px 3px; background: #fffdd0; color: #800000; font: 9px/10px Consolas, monospace; text-align: center; white-space: normal; overflow: hidden; max-height: 24px; }
  #exits { position: absolute; inset: 0; pointer-events: none; z-index: 9; }
  .exit { position: absolute; color: #00ffff; background: transparent; font: 11px/11px Consolas, monospace; padding: 0; }
  .exit.invalid { color: #5c5a50; opacity: 0.55; }
  .exit-north { top: 4px; left: 50%; transform: translateX(-50%); }
  .exit-south { bottom: 4px; left: 50%; transform: translateX(-50%); }
  .exit-east { right: 9px; top: 50%; transform: translateY(-50%); }
  .exit-west { left: 9px; top: 50%; transform: translateY(-50%); }
  .exit-northeast { top: 5px; right: 9px; }
  .exit-northwest { top: 5px; left: 9px; }
  .exit-southeast { bottom: 5px; right: 9px; }
  .exit-southwest { bottom: 5px; left: 9px; }
  .exit-up { top: 0; left: 0; }
  .exit-down { bottom: 0; right: 0; }
  #rosewords { position: absolute; z-index: 9; color: #e6d39a; font: 9px/11px Consolas, monospace; text-align: left; pointer-events: none; white-space: pre; }
  .hovers { display: flex; flex-direction: column; gap: 6px; }
  .hover { position: relative; width: 24px; height: 24px; padding: 0; background: #2a3324; color: #e6d39a; border: 1px solid #5a6848; font-size: 11.25px; display: flex; align-items: center; justify-content: center; }
  @keyframes refreshspin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
  #btn-refresh.busy i { animation: refreshspin 0.8s linear infinite; }
  .tip { display: none; position: absolute; right: calc(100% + 4px); top: 0; width: min(720px, calc(100vw - 72px)); max-width: min(720px, calc(100vw - 72px)); min-width: 0; max-height: 320px; overflow-x: auto; overflow-y: auto; z-index: 12; padding: 4px 8px 8px; text-align: left; background: #1c2118; color: #d7d2c4; border: 1px solid #3a4230; font: 13px/1.4 Consolas, monospace; box-sizing: border-box; }
  .tipbar { position: sticky; top: 0; display: flex; justify-content: flex-end; gap: 4px; padding: 0 10px 4px 0; background: #1c2118; }
  .tipbar.hovertop { justify-content: space-between; align-items: center; gap: 8px; }
  .tiptext { display: block; white-space: pre; overflow-wrap: normal; word-break: normal; }
  .packcontents { color: #00e5ff; }
  .packitem { color: #00e5ff; cursor: grab; user-select: none; }
  .packitem:hover { text-decoration: underline; }
  .invitem { cursor: grab; user-select: none; }
  .invitem:hover { text-decoration: underline; }
  .dropok { outline: 1px solid #e6d39a; background: #2a3324; }
  .packcontents.listed { display: block; white-space: normal; padding-left: 2ch; }
  #tip-drawer, #tip-skills { max-height: min(70vh, 640px); }
  .hovers:has(#btn-pack.open):has(#btn-drawer.open) #tip-drawer,
  .hovers:has(#btn-pack.open):has(#btn-drawer.open) #tip-pack { right: calc(100% + 4px); }
  .skilltree, .containerbox, .vaultbox { display: none; margin-top: 8px; }
  .tip.detail .skilltree.shown, .tip.detail .containerbox.shown, .tip.detail .vaultbox.shown { display: block; margin-top: 0; }
  .vaultitem { color: #00e5ff; cursor: grab; user-select: none; }
  .vaultitem:hover { text-decoration: underline; }
  .vaultcontents { display: block; white-space: normal; color: #00e5ff; padding-left: 2ch; }
  .hoverlinks { display: flex; flex-wrap: nowrap; align-items: center; gap: 12px; margin-right: auto; overflow-x: auto; }
  .hoverlink { display: inline; color: #7ec8e3; text-decoration: underline; cursor: pointer; padding: 2px 0; white-space: nowrap; }
  .hoverlink.active { color: #e6d39a; text-decoration: none; }
  .tipbar + .skilltree, .tipbar + .containerbox, .tipbar + .vaultbox { margin-top: 0; }
  .treebar { position: sticky; top: 26px; justify-content: space-between; align-items: center; padding: 2px 0 4px; }
  .treelabel { color: #e6d39a; }
  .treelabel .fullness { color: #d7d2c4; }
  .copytip, .closetip { width: 22px; height: 22px; padding: 0; display: flex; align-items: center; justify-content: center; background: #2a3324; color: #ffffff; border: 1px solid #5a6848; cursor: pointer; }
  .copytip.copied { color: #9be08a; border-color: #9be08a; }
  .hover.open .tip { display: block; }
  #log { flex: 1 1 auto; min-height: 0; overflow-x: hidden; overflow-y: auto; overflow-anchor: none; padding: 212px 16px 28px 16px; white-space: pre-wrap; overflow-wrap: break-word; }
  .cmd { color: #f0d060; background: #2a2614; display: block; margin: 10px 0 4px; padding: 2px 6px; }
  .moveerr { color: #ff8080; margin-top: 8px; }
  #cmdbar { flex: 0 0 auto; z-index: 4; display: flex; gap: 8px; align-items: center; padding: 10px 16px; background: #1c2118; border-top: 1px solid #3a4230; }
  #cmd { flex: 1; background: #12140f; color: #e8e2d6; border: 1px solid #5a6848; font: 15px Consolas, monospace; padding: 6px 8px; }
  #cmdbar button { background: #2a3324; color: #e6d39a; border: 1px solid #5a6848; font: 15px Consolas, monospace; padding: 6px 12px; }
  #cmdbar button:disabled { opacity: 0.35; color: #8d927f; background: #1c2118; border-color: #3a4230; cursor: default; }
  #peoplebox { position: relative; width: auto; height: 32px; flex: 0 0 auto; }
  #people { position: absolute; left: 0; right: 0; bottom: 0; z-index: 5; min-height: 32px; max-height: 180px; overflow-x: hidden; overflow-y: auto; box-sizing: border-box; background: #12140f; border: 1px solid #5a6848; padding: 4px 8px; color: #d7d2c4; font: 13px/1.35 Consolas, monospace; }
  #people .empty { color: #8d927f; }
  #people div { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  #people .person { cursor: pointer; }
  #people .person.selected { background: #2a3324; color: #e6d39a; }
  #fightbtn, #considerbtn { width: 36px; min-width: 36px; height: 32px; padding: 0; display: flex; align-items: center; justify-content: center; color: #ffffff; }
  #fightbtn:disabled, #considerbtn:disabled { opacity: 0.55; color: #ffffff; background: #1c2118; border-color: #3a4230; cursor: default; }
  #fightbtn svg, #considerbtn svg { width: 30px; height: 30px; stroke: #ffffff; fill: none; }
  #showtell { white-space: nowrap; }
  #showtell .tellarrow { margin-left: 6px; }
  #tellwin { display: none; flex: 0 0 30vh; width: 100%; height: 30vh; box-sizing: border-box; flex-direction: column; background: #12140f; border-top: 1px solid #3a4230; }
  #tellwin.open { display: flex; }
  #telllog { flex: 1 1 auto; min-height: 0; overflow-x: hidden; overflow-y: auto; padding: 8px 16px 12px; white-space: pre-wrap; overflow-wrap: break-word; }
  .tellrow { display: block; }
  .tellname { cursor: pointer; text-decoration: underline; }
</style>
</head>
<body>
  <p id="fight" hidden>HP —  GP —  XP —</p>
  <p id="status" hidden>Waiting for the next command or screen.</p>
  <p id="plan" hidden>Keypad planning is idle. Keypad: 7 northwest, 8 north, 9 northeast, 4 west, 5 look, 6 east, 1 southwest, 2 south, 3 southeast.</p>
  <div id="daynight" aria-label="Night" title="Night"><i class="fa-solid fa-moon" aria-hidden="true"></i></div>
  <div id="compass" aria-label="Compass"><div id="exits"></div></div>
  <div id="rosewords"></div>
  <div id="mapbox"><div id="map" aria-label="Room map"><div id="street"></div><div id="citywrap"><img id="citymap" alt="City map"><canvas id="citymark"></canvas></div><pre hidden></pre></div><div id="bars"><div class="bar" id="hpbar" aria-label="Health"><i></i><span>HP —</span></div><div class="bar" id="gpbar" aria-label="Guild points"><i></i><span>GP —</span></div><div class="bar" id="xpbar" aria-label="Experience"><i></i><span>XP —</span></div><div class="bar" id="burdenbar" aria-label="Burden"><i></i><span>Burden —</span></div><div id="steprow"><div class="bar" id="stepbar" aria-label="Hunt steps"><i></i><span>Steps —</span></div><button type="button" id="stepcancel" aria-label="Cancel route" title="Cancel route">X</button></div></div></div>
  <aside class="side">
    <div class="hovers">
      <button type="button" class="hover" id="btn-refresh" aria-label="Refresh stats" title="Refresh stats"><i class="fa-solid fa-rotate" aria-hidden="true"></i></button>
      <button type="button" class="hover" id="btn-inv" aria-label="inv"><i class="fa-solid fa-shirt" aria-hidden="true"></i><span class="tip" id="tip-inv"><span class="tipbar"><span class="copytip" role="button" tabindex="-1" aria-label="Copy inventory" title="Copy"><i class="fa-solid fa-copy" aria-hidden="true"></i></span><span class="closetip" role="button" tabindex="-1" aria-label="Close inventory" title="Close"><i class="fa-solid fa-xmark" aria-hidden="true"></i></span></span><span class="tiptext">No inventory seen yet.</span></span></button>
      <button type="button" class="hover" id="btn-pack" aria-label="Containers"><i class="fa-solid fa-suitcase" aria-hidden="true"></i><span class="tip" id="tip-pack"><span class="tipbar hovertop"><span class="hoverlinks" id="pack-links"><a href="#" class="hoverlink" data-container="purse">Purse</a><a href="#" class="hoverlink" data-container="carried">Carried</a><a href="#" class="hoverlink" data-container="backpack">Backpack</a><a href="#" class="hoverlink" data-container="pouch">Pouch</a><a href="#" class="hoverlink" data-container="satchel">Satchel</a><a href="#" class="hoverlink" data-container="waterskin">Waterskin</a><a href="#" class="hoverlink" data-container="scabbards">Scabbards</a><a href="#" class="hoverlink" data-container="saddlebags">Saddlebags</a></span><span class="copytip copyall" role="button" tabindex="-1" aria-label="Copy all containers" title="Copy all"><i class="fa-solid fa-copy" aria-hidden="true"></i></span><span class="closetip" role="button" tabindex="-1" aria-label="Close containers" title="Close"><i class="fa-solid fa-xmark" aria-hidden="true"></i></span></span><span class="containerbox" data-container="purse"><span class="tipbar treebar"><span class="treelabel">Purse</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy purse" title="Copy purse"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No purse seen yet.</span></span><span class="containerbox" data-container="carried"><span class="tipbar treebar"><span class="treelabel">Carried</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy carried" title="Copy carried"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">Nothing carried.</span></span><span class="containerbox" data-container="backpack"><span class="tipbar treebar"><span class="treelabel">Backpack</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy backpack" title="Copy backpack"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No backpack seen yet.</span></span><span class="containerbox" data-container="pouch"><span class="tipbar treebar"><span class="treelabel">Pouch</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy pouch" title="Copy pouch"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No pouch seen yet.</span></span><span class="containerbox" data-container="satchel"><span class="tipbar treebar"><span class="treelabel">Satchel</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy satchel" title="Copy satchel"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No satchel seen yet.</span></span><span class="containerbox" data-container="waterskin"><span class="tipbar treebar"><span class="treelabel">Waterskin</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy waterskin" title="Copy waterskin"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No waterskin seen yet.</span></span><span class="containerbox" data-container="scabbards"><span class="tipbar treebar"><span class="treelabel">Scabbards</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy scabbards" title="Copy scabbards"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No scabbards seen yet.</span></span><span class="containerbox" data-container="saddlebags"><span class="tipbar treebar"><span class="treelabel">Saddlebags</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy saddlebags" title="Copy saddlebags"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No saddlebags seen yet.</span></span></span></button>
      <button type="button" class="hover" id="btn-skills" aria-label="skills"><i class="fa-solid fa-sitemap" aria-hidden="true"></i><span class="tip" id="tip-skills"><span class="tipbar hovertop"><span class="hoverlinks" id="skill-links"><a href="#" class="hoverlink" data-tree="adventuring">Adventuring</a><a href="#" class="hoverlink" data-tree="covert">Covert</a><a href="#" class="hoverlink" data-tree="crafts">Crafts</a><a href="#" class="hoverlink" data-tree="faith">Faith</a><a href="#" class="hoverlink" data-tree="fighting">Fighting</a><a href="#" class="hoverlink" data-tree="magic">Magic</a><a href="#" class="hoverlink" data-tree="people">People</a><a href="#" class="hoverlink" data-tree="languages">Languages</a></span><span class="copytip copyall" role="button" tabindex="-1" aria-label="Copy all skills" title="Copy all"><i class="fa-solid fa-copy" aria-hidden="true"></i></span><span class="closetip" role="button" tabindex="-1" aria-label="Close skills" title="Close"><i class="fa-solid fa-xmark" aria-hidden="true"></i></span></span><span class="skilltree" data-tree="adventuring"><span class="tipbar treebar"><span class="treelabel">Adventuring</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy adventuring" title="Copy adventuring"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No adventuring tree seen yet.</span></span><span class="skilltree" data-tree="covert"><span class="tipbar treebar"><span class="treelabel">Covert</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy covert" title="Copy covert"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No covert tree seen yet.</span></span><span class="skilltree" data-tree="crafts"><span class="tipbar treebar"><span class="treelabel">Crafts</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy crafts" title="Copy crafts"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No crafts tree seen yet.</span></span><span class="skilltree" data-tree="faith"><span class="tipbar treebar"><span class="treelabel">Faith</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy faith" title="Copy faith"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No faith tree seen yet.</span></span><span class="skilltree" data-tree="fighting"><span class="tipbar treebar"><span class="treelabel">Fighting</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy fighting" title="Copy fighting"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No fighting tree seen yet.</span></span><span class="skilltree" data-tree="magic"><span class="tipbar treebar"><span class="treelabel">Magic</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy magic" title="Copy magic"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No magic tree seen yet.</span></span><span class="skilltree" data-tree="people"><span class="tipbar treebar"><span class="treelabel">People</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy people" title="Copy people"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No people tree seen yet.</span></span><span class="skilltree" data-tree="languages"><span class="tipbar treebar"><span class="treelabel">Languages</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy languages" title="Copy languages"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No languages seen yet.</span></span></span></button>
      <button type="button" class="hover" id="btn-score" aria-label="score"><i class="fa-solid fa-star" aria-hidden="true"></i><span class="tip" id="tip-score"><span class="tipbar"><span class="copytip" role="button" tabindex="-1" aria-label="Copy score" title="Copy"><i class="fa-solid fa-copy" aria-hidden="true"></i></span><span class="closetip" role="button" tabindex="-1" aria-label="Close score" title="Close"><i class="fa-solid fa-xmark" aria-hidden="true"></i></span></span><span class="tiptext">No score seen yet.</span></span></button>
      <button type="button" class="hover" id="btn-drawer" aria-label="Vault"><i class="fa-solid fa-box-archive" aria-hidden="true"></i><span class="tip" id="tip-drawer"><span class="tipbar hovertop"><span class="hoverlinks" id="vault-links"><a href="#" class="hoverlink" data-vault="nella">Nella</a><a href="#" class="hoverlink" data-vault="jonas">Jonas</a><a href="#" class="hoverlink" data-vault="genua">Genua</a><a href="#" class="hoverlink" data-vault="ephebe">Ephebe</a><a href="#" class="hoverlink" data-vault="bp">Bes Pelargic</a><a href="#" class="hoverlink" data-vault="djb">Djelibeybi</a><a href="#" class="hoverlink" data-vault="oc">Ohulan</a></span><span class="copytip copyall" role="button" tabindex="-1" aria-label="Copy all vaults" title="Copy all"><i class="fa-solid fa-copy" aria-hidden="true"></i></span><span class="closetip" role="button" tabindex="-1" aria-label="Close vault" title="Close"><i class="fa-solid fa-xmark" aria-hidden="true"></i></span></span><span class="vaultbox" data-vault="nella"><span class="tipbar treebar"><span class="treelabel">Nella</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy Nella vault" title="Copy Nella"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No inventory seen yet.</span></span><span class="vaultbox" data-vault="jonas"><span class="tipbar treebar"><span class="treelabel">Jonas</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy Jonas vault" title="Copy Jonas"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No inventory seen yet.</span></span><span class="vaultbox" data-vault="genua"><span class="tipbar treebar"><span class="treelabel">Genua</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy Genua vault" title="Copy Genua"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No inventory seen yet.</span></span><span class="vaultbox" data-vault="ephebe"><span class="tipbar treebar"><span class="treelabel">Ephebe</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy Ephebe vault" title="Copy Ephebe"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No inventory seen yet.</span></span><span class="vaultbox" data-vault="bp"><span class="tipbar treebar"><span class="treelabel">Bes Pelargic</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy Bes Pelargic vault" title="Copy Bes Pelargic"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No inventory seen yet.</span></span><span class="vaultbox" data-vault="djb"><span class="tipbar treebar"><span class="treelabel">Djelibeybi</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy Djelibeybi vault" title="Copy Djelibeybi"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No inventory seen yet.</span></span><span class="vaultbox" data-vault="oc"><span class="tipbar treebar"><span class="treelabel">Ohulan</span><span class="copytip" role="button" tabindex="-1" aria-label="Copy Ohulan vault" title="Copy Ohulan"><i class="fa-solid fa-copy" aria-hidden="true"></i></span></span><span class="tiptext">No inventory seen yet.</span></span></span></button>
    </div>
  </aside>
<div id="fullmap" aria-label="Full map">
  <div id="fullmapbar">
    <button type="button" data-mode="speedwalk">Speedwalk</button>
    <button type="button" data-mode="hunt">Hunt</button>
    <button type="button" data-mode="route">Route Hunt</button>
    <button type="button" data-mode="survey">Survey</button>
    <button type="button" data-mode="itemhunt">Item hunt</button>
    <button type="button" id="fullmapswap" hidden>City map</button>
    <span id="fullmapstatus"></span>
  </div>
  <div id="fullmapitemsrow">
    <input id="fullmapitems" type="text" placeholder="Items, comma separated" aria-label="Item hunt items" autocomplete="off">
  </div>
  <div id="fullmaphunts"></div>
  <div id="fullmapview"><div id="fullmapstage"><img id="fullmapimg" alt="Full map" draggable="false"><canvas id="fullmapdraw"></canvas></div></div>
  <div id="fullmapfoot">
    <button type="button" id="fullmapgo" disabled>Go</button>
    <button type="button" id="fullmapcancel">Cancel</button>
    <span id="fullmapnote"></span>
  </div>
</div>
<div id="log">(waiting for the game)</div>
<form id="cmdbar" action="javascript:void(0)" method="post">
  <input id="cmd" autocomplete="off" spellcheck="false" placeholder="Enter command. Numpad moves." aria-label="Enter command">
  <button type="button" id="showtell" aria-label="Tells">Tells<span class="tellarrow" aria-hidden="true">▲</span></button>
  <div id="peoplebox"><div id="people" aria-label="People in this room"><div class="empty">Nobody here.</div></div></div>
  <button type="button" id="considerbtn" disabled aria-label="Consider selected" title="Consider selected"><svg viewBox="0 0 24 24" aria-hidden="true"><path stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M2.5 12s3.5-6.5 9.5-6.5S21.5 12 21.5 12s-3.5 6.5-9.5 6.5S2.5 12 2.5 12z"/><circle cx="12" cy="12" r="2.6" stroke-width="1.8"/></svg></button>
  <button type="button" id="fightbtn" disabled aria-label="Fight selected" title="Fight selected"><svg viewBox="0 0 24 24" aria-hidden="true"><path stroke-width="2.1" stroke-linecap="round" d="M5 19 15 9M16 4l4 4M6 18l-3 3M9 5 5 9"/><path stroke-width="2.1" stroke-linecap="round" d="M19 19 9 9M8 4 4 8M18 18l3 3M15 5l4 4"/></svg></button>
</form>
<div id="tellwin" aria-label="Tell window">
  <div id="telllog"></div>
</div>
<script>
const log = document.getElementById('log');
let followLog = true;
let logScrollLock = false;
const LOG_END_SLACK = 16;
function logNearEnd() {
  if (!log) return true;
  return log.scrollHeight - log.scrollTop - log.clientHeight <= LOG_END_SLACK;
}
function scrollTextEnd(force) {
  if (!log) return;
  if (force) followLog = true;
  if (!followLog) return;
  logScrollLock = true;
  log.scrollTop = log.scrollHeight;
  logScrollLock = false;
}
placeMapBars();
window.addEventListener('resize', () => { placeMapBars(); fitFullMap(); });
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
const EXIT_LABEL = {north: '\u2191', northeast: '\u2197', east: '\u2192', southeast: '\u2198', south: '\u2193', southwest: '\u2199', west: '\u2190', northwest: '\u2196', up: '\u21e7', down: '\u21e9', in: '\u2192', out: '\u2190', backward: '\u21a9'};
const ROSE_DIRS = ['north', 'northeast', 'east', 'southeast', 'south', 'southwest', 'west', 'northwest', 'up', 'down'];
function placeCompass() {
  const rose = document.getElementById('compass');
  const map = document.getElementById('map');
  const inv = document.getElementById('btn-inv');
  if (!rose || !map || !inv) return;
  const mapRect = map.getBoundingClientRect();
  const invRect = inv.getBoundingClientRect();
  const gap = invRect.left - mapRect.right;
  rose.style.top = mapRect.top + 'px';
  rose.style.left = (mapRect.left - gap - rose.getBoundingClientRect().width) + 'px';
  rose.style.right = 'auto';
}
function placeDayNight() {
  const sky = document.getElementById('daynight');
  const rose = document.getElementById('compass');
  if (!sky || !rose) return;
  const roseRect = rose.getBoundingClientRect();
  sky.style.top = (roseRect.bottom + 4) + 'px';
  sky.style.left = (roseRect.right - sky.getBoundingClientRect().width) + 'px';
  sky.style.right = 'auto';
}
function placeMapBars() {
  const map = document.getElementById('map');
  const bars = document.getElementById('bars');
  const box = document.getElementById('mapbox');
  if (!map || !bars || !box) return;
  bars.style.top = (map.offsetHeight + 3) + 'px';
  const bottom = box.offsetTop + bars.offsetTop + bars.offsetHeight;
  log.style.paddingTop = (bottom + 10) + 'px';
  placeCompass();
  placeDayNight();
  placeRoseWords();
  scrollTextEnd();
}
function placeRoseWords() {
  const words = document.getElementById('rosewords');
  const rose = document.getElementById('compass');
  const sky = document.getElementById('daynight');
  if (!words || !rose) return;
  const roseRect = rose.getBoundingClientRect();
  const below = sky ? sky.getBoundingClientRect().bottom : roseRect.bottom;
  words.style.top = (below + 2) + 'px';
  words.style.left = roseRect.left + 'px';
}
function showDayNight(day) {
  const sky = document.getElementById('daynight');
  if (!sky) return;
  const label = day ? 'Day' : 'Night';
  sky.title = label;
  sky.setAttribute('aria-label', label);
  sky.innerHTML = day
    ? '<i class="fa-solid fa-sun" aria-hidden="true"></i>'
    : '<i class="fa-solid fa-moon" aria-hidden="true"></i>';
}
let liveExits = [];
function showExits(exits) {
  const box = document.getElementById('exits');
  if (!box) return;
  liveExits = Array.isArray(exits) ? exits.slice() : [];
  const have = {};
  liveExits.forEach((dir) => { have[dir] = true; });
  box.textContent = '';
  ROSE_DIRS.forEach((dir) => {
    const mark = document.createElement('span');
    mark.className = 'exit exit-' + dir + (have[dir] ? '' : ' invalid');
    mark.textContent = EXIT_LABEL[dir] || dir;
    mark.title = dir;
    box.appendChild(mark);
  });
  const words = document.getElementById('rosewords');
  if (words) {
    words.textContent = ['backward', 'out', 'in'].filter((dir) => have[dir]).join('\\n');
  }
}
showExits([]);
let peopleMeasure = null;
function measurePeopleText(text) {
  if (!peopleMeasure) peopleMeasure = document.createElement('canvas').getContext('2d');
  peopleMeasure.font = '13px Consolas, monospace';
  return peopleMeasure.measureText(String(text || '')).width;
}
function fitPeopleWidth() {
  const box = document.getElementById('peoplebox');
  const people = document.getElementById('people');
  const bar = document.getElementById('cmdbar');
  if (!box || !people) return;
  let longest = 0;
  Array.from(people.children).forEach((row) => {
    longest = Math.max(longest, measurePeopleText(row.textContent));
  });
  const style = getComputedStyle(people);
  const extra = (parseFloat(style.paddingLeft) || 0) + (parseFloat(style.paddingRight) || 0)
    + (parseFloat(style.borderLeftWidth) || 0) + (parseFloat(style.borderRightWidth) || 0);
  let width = Math.ceil(longest + extra + 2);
  if (people.scrollHeight > 32) width += 16;
  if (bar) {
    let reserved = 32;
    Array.from(bar.children).forEach((el) => {
      if (el === box) return;
      reserved += (el.id === 'cmd' ? 160 : el.getBoundingClientRect().width) + 8;
    });
    const maxWidth = Math.max(80, Math.floor(bar.getBoundingClientRect().width - reserved));
    width = Math.min(width, maxWidth);
  }
  box.style.width = width + 'px';
  box.style.flexBasis = width + 'px';
}
function showPeople(names) {
  const people = document.getElementById('people');
  if (!people) return;
  const list = (Array.isArray(names) ? names : []).slice().sort((a, b) =>
    String(a).localeCompare(String(b), undefined, {sensitivity: 'base'})
  );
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
  fitPeopleWidth();
  syncFightButton();
}
window.addEventListener('resize', fitPeopleWidth);
fitPeopleWidth();
async function startFight(name) {
  if (!name || fightBusy) return;
  fightBusy = true;
  syncFightButton();
  cmdstatus.textContent = 'Fighting ' + barePerson(name) + '.';
  scrollTextEnd(true);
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
  scrollTextEnd(true);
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
function setBar(id, pct, label) {
  const bar = document.getElementById(id);
  if (!bar) return;
  const fill = bar.querySelector('i');
  const text = bar.querySelector('span');
  const known = typeof pct === 'number' && isFinite(pct);
  const n = known ? Math.max(0, Math.min(100, Math.round(pct))) : 0;
  if (fill) fill.style.width = n + '%';
  if (fill && id === 'hpbar') {
    fill.style.background = !known || n >= 50 ? '#006600' : (n < 30 ? '#8b1515' : '#9a8200');
  }
  if (text) text.textContent = known ? (label + ' ' + n + '%') : (label + ' —');
}
function setStepBar(step) {
  const bar = document.getElementById('stepbar');
  const row = document.getElementById('steprow');
  if (!bar) return;
  const fill = bar.querySelector('i');
  const text = bar.querySelector('span');
  const show = () => {
    bar.style.display = 'block';
    if (row) row.classList.add('on');
  };
  const hide = () => {
    bar.style.display = 'none';
    if (row) row.classList.remove('on');
  };
  const left = typeof step === 'string' ? step.match(/^(?:(.+?)\\s+)?(\\d+)\\s+left(?:\\s+(\\d+))?$/) : null;
  if (left) {
    const remain = Number(left[2]);
    const full = Number(left[3] || 0);
    const done = full > 0 ? Math.max(0, full - remain) : 0;
    const pct = full > 0 ? Math.max(0, Math.min(100, Math.round(100 * done / full))) : 0;
    show();
    if (fill) fill.style.width = pct + '%';
    if (text) text.textContent = (left[1] ? left[1] + ' ' : '') + remain + ' left';
    return;
  }
  const match = typeof step === 'string' ? step.match(/^(?:(.+?)\\s+)?(\\d+)\\s*\\/\\s*(\\d+)$/) : null;
  if (!match) {
    hide();
    if (fill) fill.style.width = '0';
    if (text) text.textContent = 'Steps —';
    return;
  }
  const cur = Number(match[2]);
  const full = Number(match[3]);
  const pct = full > 0 ? Math.max(0, Math.min(100, Math.round(100 * cur / full))) : 0;
  show();
  if (fill) fill.style.width = pct + '%';
  if (text) text.textContent = (match[1] ? match[1] + ' ' : '') + cur + '/' + full;
}
function setBurdenBar(pct) {
  const bar = document.getElementById('burdenbar');
  if (!bar) return;
  const fill = bar.querySelector('i');
  const text = bar.querySelector('span');
  const known = typeof pct === 'number' && isFinite(pct);
  const n = known ? Math.max(0, Math.min(100, Math.round(pct))) : 0;
  if (fill) {
    fill.style.width = n + '%';
    fill.style.background = !known || n < 50 ? '#006600' : (n < 75 ? '#9a8200' : '#8b1515');
  }
  if (text) text.textContent = known ? (n + '% burdened') : 'Burden —';
}
function setXpBar(xp) {
  const bar = document.getElementById('xpbar');
  if (!bar) return;
  const fill = bar.querySelector('i');
  const text = bar.querySelector('span');
  const known = typeof xp === 'number' && isFinite(xp);
  const n = known ? Math.max(0, xp) : 0;
  const t = known ? Math.max(0, Math.min(1, n / 500000)) : 0;
  const red = Math.round(255 * t);
  const green = Math.round(102 * (1 - t));
  if (fill) {
    fill.style.width = known ? '100%' : '0';
    fill.style.background = known ? ('rgb(' + red + ',' + green + ',0)') : '#006600';
  }
  if (text) text.textContent = known ? ('XP ' + n.toLocaleString('en-US')) : 'XP —';
}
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
function fillGetCommand(item) {
  const name = (item.dataset.get || '').trim();
  const store = (item.dataset.from || '').trim();
  if (!name || !cmd) return;
  if (!store || store === 'carried') {
    cmd.value = name;
    cmd.focus();
    cmd.setSelectionRange(cmd.value.length, cmd.value.length);
    rememberCmdCaret();
    return;
  }
  cmd.value = store === 'saddlebags' ? 'retrieve ' + name + ' from dobin' : 'get ' + name + ' from ' + store;
  cmd.focus();
  cmd.setSelectionRange(cmd.value.length, cmd.value.length);
  rememberCmdCaret();
}
function addItemText(item) {
  const name = ((item && (item.dataset.get || item.textContent)) || '').replace(/\\s+/g, ' ').trim();
  if (!name || !cmd) return;
  const value = cmd.value || '';
  if (!value) cmd.value = name;
  else if (/\\s$/.test(value)) cmd.value = value + name;
  else cmd.value = value + ' ' + name;
  cmd.focus();
  cmd.setSelectionRange(cmd.value.length, cmd.value.length);
  rememberCmdCaret();
}
let cmdCaret = {start: 0, end: 0};
function rememberCmdCaret() {
  if (!cmd) return;
  cmdCaret.start = cmd.selectionStart == null ? cmd.value.length : cmd.selectionStart;
  cmdCaret.end = cmd.selectionEnd == null ? cmd.value.length : cmd.selectionEnd;
}
function commandDropTarget(node) {
  return !!(node && node.closest && node.closest('#cmd'));
}
function insertItemAtCaret(item) {
  const name = ((item && item.dataset.get) || '').trim();
  if (!name || !cmd) return;
  const value = cmd.value || '';
  let start = cmdCaret.start;
  let end = cmdCaret.end;
  if (start == null || start > value.length) start = value.length;
  if (end == null || end > value.length) end = value.length;
  if (end < start) end = start;
  let insert = name;
  const before = value.slice(0, start);
  const after = value.slice(end);
  if (before && !/\\s$/.test(before)) insert = ' ' + insert;
  if (after && !/^\\s/.test(after)) insert = insert + ' ';
  cmd.value = before + insert + after;
  const caret = before.length + insert.length;
  cmd.focus();
  cmd.setSelectionRange(caret, caret);
  rememberCmdCaret();
}
function storeNoun(name) {
  const text = (name || '').trim();
  if (text === 'scabbards') return 'scabbard';
  return text;
}
function carriedStore(name) {
  const noun = storeNoun(name);
  if (noun === 'purse' || noun === 'carried' || noun === 'scabbard' || noun === 'belt loop') return true;
  return packOrderNow.indexOf(noun) >= 0 || packOrderNow.indexOf(name) >= 0;
}
function dropDestination(node) {
  if (!node || !node.closest) return '';
  if (node.closest('#tip-inv')) return 'carried';
  const link = node.closest('.hoverlink');
  if (link && link.dataset.container) return storeNoun(link.dataset.container);
  if (link && link.dataset.vault) {
    const active = document.querySelector('#vault-links .hoverlink.active');
    if (!active || active.dataset.vault !== link.dataset.vault) return '';
    const box = document.querySelector('.vaultbox[data-vault="' + link.dataset.vault + '"]');
    return box ? storeNoun(box.dataset.store || '') : '';
  }
  const container = node.closest('.containerbox');
  if (container && container.classList.contains('shown')) return storeNoun(container.dataset.container || '');
  const vault = node.closest('.vaultbox');
  if (vault && vault.classList.contains('shown')) return storeNoun(vault.dataset.store || '');
  return '';
}
function dropTargetNode(node) {
  if (!node || !node.closest) return null;
  return node.closest('.hoverlink, .containerbox, .vaultbox, #tip-inv');
}
function lookCommands(store) {
  const name = storeNoun(store);
  if (name === 'purse' || name === 'carried') return ['inv'];
  if (name === 'backpack' || name === 'large backpack') return ['open bp', 'look bp'];
  if (name === 'pouch') return ['open pouch', 'look in pouch'];
  if (name === 'satchel' || name === 'black silk backpack') return ['open sa', 'look sa'];
  if (name === 'waterskin') return ['open waterskin', 'look waterskin'];
  if (name === 'scabbard' || name === 'belt loop') return ['look scabbards'];
  if (name === 'saddlebags') return ['check dobin saddlebags'];
  if (name) return ['look in ' + name];
  return [];
}
function takeCommand(item, source) {
  return source === 'saddlebags' ? 'retrieve ' + item + ' from dobin' : 'get ' + item + ' from ' + source;
}
function placeCommand(item, dest) {
  return dest === 'saddlebags' ? 'stash ' + item + ' in dobin' : 'put ' + item + ' in ' + dest;
}
function moveCommands(name, source, dest) {
  const item = (name || '').trim();
  const from = storeNoun(source);
  const into = storeNoun(dest);
  if (!item || !into || from === into) return [];
  if (from === 'wearing' || from === 'under') {
    if (into === 'carried') return ['remove ' + item];
    return ['remove ' + item, placeCommand(item, into)];
  }
  if (from === 'carried' || !from) {
    if (into === 'carried') return [];
    return [placeCommand(item, into)];
  }
  if (from === 'purse') {
    if (into === 'carried' || into === 'purse') return [];
    return [placeCommand(item, into)];
  }
  if (into === 'carried' || into === 'purse') {
    if (!from) return [];
    return [takeCommand(item, from)];
  }
  if (!from) return [];
  return [takeCommand(item, from), placeCommand(item, into)];
}
async function queueMoveCommands(lines) {
  for (const text of lines) {
    const res = await fetch('/cmd', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({cmd: text})
    });
    const msg = await res.json();
    if (!msg.ok) return false;
  }
  return true;
}
let dragItem = null;
let dragActive = false;
let moveBusy = false;
let lastMoveError = '';
let moveErrorEcho = '';
let suppressItemClick = false;
function clearDropHighlight() {
  document.querySelectorAll('.dropok').forEach((node) => node.classList.remove('dropok'));
}
function forgetMovedItem(item) {
  if (!item || !item.parentNode) return;
  const next = item.nextSibling;
  const prev = item.previousSibling;
  item.remove();
  if (next && next.nodeType === 3 && /^, | and $/.test(next.textContent || '')) next.remove();
  else if (prev && prev.nodeType === 3 && /^, | and $/.test(prev.textContent || '')) prev.remove();
}
document.addEventListener('dragstart', (event) => {
  const item = event.target.closest ? event.target.closest('.packitem, .vaultitem, .invitem') : null;
  if (!item) return;
  dragItem = item;
  dragActive = true;
  suppressItemClick = true;
  if (!event.dataTransfer) return;
  event.dataTransfer.effectAllowed = 'copyMove';
  event.dataTransfer.setData('text/plain', (item.dataset.get || '') + ' from ' + (item.dataset.from || ''));
});
document.addEventListener('dragend', () => {
  setTimeout(() => {
    dragItem = null;
    if (!moveBusy) dragActive = false;
    clearDropHighlight();
    suppressItemClick = false;
  }, 50);
});
document.addEventListener('dragover', (event) => {
  if (!dragItem) return;
  if (commandDropTarget(event.target)) {
    event.preventDefault();
    if (event.dataTransfer) event.dataTransfer.dropEffect = 'copy';
    clearDropHighlight();
    cmd.classList.add('dropok');
    return;
  }
  const dest = dropDestination(event.target);
  const source = storeNoun(dragItem.dataset.from || '');
  if (!dest || dest === source) return;
  event.preventDefault();
  if (event.dataTransfer) event.dataTransfer.dropEffect = 'move';
  const target = dropTargetNode(event.target);
  clearDropHighlight();
  if (target) target.classList.add('dropok');
});
document.addEventListener('drop', async (event) => {
  const item = dragItem;
  if (!item) return;
  if (commandDropTarget(event.target)) {
    event.preventDefault();
    event.stopPropagation();
    dragItem = null;
    clearDropHighlight();
    insertItemAtCaret(item);
    return;
  }
  const dest = dropDestination(event.target);
  const name = (item.dataset.get || '').trim();
  const source = (item.dataset.from || '').trim();
  dragItem = null;
  clearDropHighlight();
  const lines = moveCommands(name, source, dest);
  if (!lines.length) return;
  event.preventDefault();
  event.stopPropagation();
  dragActive = true;
  moveBusy = true;
  try {
    const res = await fetch('/move', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({name: name, source: source, dest: dest})
    });
    const msg = await res.json();
    if (msg && msg.ok) {
      lastMoveError = '';
      moveErrorEcho = '';
      applyMovedPanels(msg);
    } else {
      showMoveError((msg && msg.message) || 'The move failed.');
    }
  } catch (err) {
    showMoveError('The move failed.');
  } finally {
    moveBusy = false;
    dragActive = false;
    clearDropHighlight();
  }
});
let packOrderNow = ['purse', 'carried', 'backpack', 'satchel', 'pouch', 'waterskin', 'scabbards', 'saddlebags'];
function packTitle(name) {
  return name ? name.charAt(0).toUpperCase() + name.slice(1) : '';
}
function bindCopyButton(copybtn) {
  if (!copybtn || copybtn.dataset.bound) return;
  copybtn.dataset.bound = '1';
  copybtn.addEventListener('mousedown', (event) => {
    event.preventDefault();
    event.stopPropagation();
  });
  copybtn.addEventListener('click', (event) => {
    event.preventDefault();
    event.stopPropagation();
    copyTipText(copybtn);
  });
}
function bindPackLink(tip, link) {
  if (!tip || !link || link.dataset.bound) return;
  link.dataset.bound = '1';
  link.addEventListener('click', (event) => {
    event.preventDefault();
    event.stopPropagation();
    const section = tip.querySelector('.containerbox[data-container="' + link.dataset.container + '"]');
    showHoverDetail(tip, section);
    layoutVaultPack();
  });
}
function syncPackContainers(order) {
  const tip = document.getElementById('tip-pack');
  const links = document.getElementById('pack-links');
  if (!tip || !links || !order || !order.length) return;
  packOrderNow = order.slice();
  const want = {};
  packOrderNow.forEach((name) => { want[name] = true; });
  links.querySelectorAll('.hoverlink[data-container]').forEach((link) => {
    if (!want[link.dataset.container]) link.remove();
  });
  tip.querySelectorAll('.containerbox[data-container]').forEach((box) => {
    if (!want[box.dataset.container]) box.remove();
  });
  packOrderNow.forEach((name) => {
    let link = links.querySelector('.hoverlink[data-container="' + name + '"]');
    if (!link) {
      link = document.createElement('a');
      link.href = '#';
      link.className = 'hoverlink';
      link.dataset.container = name;
      link.textContent = packTitle(name);
      links.appendChild(link);
    } else {
      links.appendChild(link);
    }
    bindPackLink(tip, link);
    let box = tip.querySelector('.containerbox[data-container="' + name + '"]');
    if (!box) {
      box = document.createElement('span');
      box.className = 'containerbox';
      box.dataset.container = name;
      const bar = document.createElement('span');
      bar.className = 'tipbar treebar';
      const label = document.createElement('span');
      label.className = 'treelabel';
      label.textContent = packTitle(name);
      const copy = document.createElement('span');
      copy.className = 'copytip';
      copy.setAttribute('role', 'button');
      copy.title = 'Copy ' + name;
      copy.innerHTML = '<i class="fa-solid fa-copy" aria-hidden="true"></i>';
      const text = document.createElement('span');
      text.className = 'tiptext';
      text.textContent = 'No ' + name + ' seen yet.';
      bar.appendChild(label);
      bar.appendChild(copy);
      box.appendChild(bar);
      box.appendChild(text);
      tip.appendChild(box);
      bindCopyButton(copy);
    } else {
      tip.appendChild(box);
    }
  });
}
function applyMovedPanels(msg) {
  const packtip = document.getElementById('tip-pack');
  const packhtml = msg && msg.packHtml;
  const packparts = msg && msg.packParts;
  if (msg && msg.packOrder) syncPackContainers(msg.packOrder);
  if (packtip && packparts && typeof packparts === 'object') {
    packOrderNow.forEach((name) => {
      const box = packtip.querySelector('.containerbox[data-container="' + name + '"]');
      const node = box ? box.querySelector('.tiptext') : null;
      if (!node) return;
      if (packhtml && packhtml[name]) node.innerHTML = packhtml[name];
      else if (packparts[name]) node.textContent = packparts[name];
    });
  }
  const invtip = document.getElementById('tip-inv');
  const invtext = invtip ? invtip.querySelector('.tiptext') : null;
  if (invtext && msg && msg.invHtml) invtext.innerHTML = msg.invHtml;
  const drawertip = document.getElementById('tip-drawer');
  const vaulthtml = msg && msg.vaultHtml;
  const vaultparts = msg && msg.vaultParts;
  if (drawertip && vaultparts && typeof vaultparts === 'object') {
    Object.keys(vaultparts).forEach((name) => {
      const box = drawertip.querySelector('.vaultbox[data-vault="' + name + '"]');
      const node = box ? box.querySelector('.tiptext') : null;
      if (!node) return;
      if (vaulthtml && vaulthtml[name]) node.innerHTML = vaulthtml[name];
      else if (vaultparts[name]) node.textContent = vaultparts[name];
    });
  }
}
function refreshCarriedPanel(msg) {
  const packtip = document.getElementById('tip-pack');
  if (!packtip || !msg || !msg.panels) return;
  const packhtml = msg.panels.packHtml || {};
  const packparts = msg.panels.packParts || {};
  const inv = String(msg.panels.inv || '');
  ['purse', 'carried'].forEach((name) => {
    const box = packtip.querySelector('.containerbox[data-container="' + name + '"]');
    const node = box ? box.querySelector('.tiptext') : null;
    if (!node) return;
    if (packhtml[name]) node.innerHTML = packhtml[name];
    else if (packparts[name]) node.textContent = packparts[name];
    else if (name === 'carried') node.textContent = 'Nothing carried.';
  });
}
function flatLogText(text) {
  return String(text || '').replace(/\\s+/g, ' ');
}
function logHasMoveError(text, error) {
  const needle = flatLogText(error).trim();
  return !!needle && flatLogText(text).indexOf(needle) >= 0;
}
function latestCommandEcho(text) {
  const found = String(text || '').match(/>> [^\\n]*/g);
  return found ? found[found.length - 1] : '';
}
function appendMoveError(line) {
  if (!log || !line || log.querySelector('.moveerr')) return;
  const note = document.createElement('div');
  note.className = 'moveerr';
  note.textContent = line;
  log.appendChild(note);
}
function clearMoveError() {
  lastMoveError = '';
  moveErrorEcho = '';
}
function showMoveError(text) {
  const line = String(text || '').trim();
  if (!line || !log) return;
  lastMoveError = line;
  moveErrorEcho = latestCommandEcho(serverLogText || log.textContent || '');
  if (logHasMoveError(log.textContent, line)) clearMoveError();
  else appendMoveError(line);
  scrollTextEnd(true);
}
function placeMovedItem(name, dest) {
  const into = storeNoun(dest);
  const container = (into === 'scabbard' || into === 'belt loop') ? 'scabbards' : into;
  const tip = (into === 'drawer' || into === 'locker')
    ? document.getElementById('tip-drawer')
    : document.getElementById('tip-pack');
  if (!tip) return;
  const box = tip.querySelector('.containerbox[data-container="' + container + '"], .vaultbox.shown');
  const node = box ? box.querySelector('.tiptext') : null;
  if (!node) return;
  const listed = node.querySelector('.packcontents.listed, .vaultcontents');
  const item = document.createElement('span');
  item.className = tip.id === 'tip-drawer' ? 'vaultitem' : 'packitem';
  item.draggable = true;
  item.dataset.get = name;
  item.dataset.from = into;
  item.textContent = name;
  if (listed) {
    const ending = listed.lastChild && listed.lastChild.nodeType === 3 && /\\.$/.test(listed.lastChild.textContent || '')
      ? listed.lastChild
      : null;
    if (ending) listed.insertBefore(document.createTextNode(', '), ending);
    else if (listed.textContent) listed.appendChild(document.createTextNode(', '));
    listed.insertBefore(item, ending);
  } else {
    const wrap = document.createElement('span');
    wrap.className = 'packcontents listed';
    wrap.appendChild(item);
    node.appendChild(wrap);
  }
}
if (cmd) {
  ['keyup', 'click', 'select', 'input', 'blur'].forEach((name) => {
    cmd.addEventListener(name, rememberCmdCaret);
  });
}
const cmdstatus = { set textContent(_) {}, get textContent() { return ''; } };
let sendBusy = false;
function setSendEnabled(on) {
  sendBusy = !on;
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
let queuedListed = false;
let serverLogText = '';
let pendingCmds = [];
let lastLogHtml = '';
function logTextOffset(node, offset) {
  const range = document.createRange();
  range.selectNodeContents(log);
  try {
    range.setEnd(node, offset);
  } catch (err) {
    return 0;
  }
  return range.toString().length;
}
function logRangeFromOffsets(start, end) {
  const walker = document.createTreeWalker(log, NodeFilter.SHOW_TEXT);
  let total = 0;
  let startNode = null;
  let startOff = 0;
  let endNode = null;
  let endOff = 0;
  while (walker.nextNode()) {
    const len = walker.currentNode.textContent.length;
    if (!startNode && total + len >= start) {
      startNode = walker.currentNode;
      startOff = Math.max(0, start - total);
    }
    if (!endNode && total + len >= end) {
      endNode = walker.currentNode;
      endOff = Math.max(0, end - total);
      break;
    }
    total += len;
  }
  if (!startNode || !endNode) return null;
  const range = document.createRange();
  range.setStart(startNode, Math.min(startOff, startNode.textContent.length));
  range.setEnd(endNode, Math.min(endOff, endNode.textContent.length));
  return range;
}
function captureLogSelection() {
  const sel = window.getSelection();
  if (!sel || sel.rangeCount === 0 || sel.isCollapsed) return null;
  const range = sel.getRangeAt(0);
  if (!log.contains(range.startContainer) || !log.contains(range.endContainer)) return null;
  return {
    start: logTextOffset(range.startContainer, range.startOffset),
    end: logTextOffset(range.endContainer, range.endOffset),
    text: sel.toString()
  };
}
function restoreLogSelection(saved) {
  if (!saved || !saved.text) return;
  const range = logRangeFromOffsets(saved.start, saved.end);
  if (!range || range.toString() !== saved.text) return;
  const sel = window.getSelection();
  if (!sel) return;
  sel.removeAllRanges();
  sel.addRange(range);
}
function captureLogView() {
  const box = log.getBoundingClientRect();
  const style = getComputedStyle(log);
  const padTop = parseFloat(style.paddingTop) || 0;
  const padLeft = parseFloat(style.paddingLeft) || 0;
  const x = box.left + padLeft + 8;
  const y = box.top + padTop + 8;
  let snippet = '';
  let viewY = padTop + 8;
  if (document.caretRangeFromPoint) {
    const range = document.caretRangeFromPoint(x, y);
    if (range && log.contains(range.startContainer)) {
      const node = range.startContainer;
      const text = node.nodeType === 3 ? (node.textContent || '') : (node.textContent || '');
      const at = node.nodeType === 3 ? range.startOffset : 0;
      snippet = text.slice(Math.max(0, at - 12), Math.max(0, at - 12) + 72).trim();
      const mark = document.createRange();
      if (node.nodeType === 3) {
        mark.setStart(node, Math.min(at, text.length));
        mark.collapse(true);
        viewY = mark.getBoundingClientRect().top - box.top;
      }
    }
  }
  return {top: log.scrollTop, snippet: snippet, viewY: viewY};
}
function restoreLogView(saved) {
  if (!saved) return;
  if (!saved.snippet) {
    log.scrollTop = saved.top;
    return;
  }
  const walker = document.createTreeWalker(log, NodeFilter.SHOW_TEXT);
  const hits = [];
  while (walker.nextNode()) {
    const text = walker.currentNode.textContent || '';
    let at = 0;
    while (true) {
      const idx = text.indexOf(saved.snippet, at);
      if (idx < 0) break;
      hits.push({node: walker.currentNode, idx: idx});
      at = idx + 1;
    }
  }
  if (!hits.length) {
    log.scrollTop = saved.top;
    return;
  }
  log.scrollTop = saved.top;
  const box = log.getBoundingClientRect();
  const targetY = box.top + (saved.viewY || 10);
  let best = hits[0];
  let bestDist = Infinity;
  hits.forEach((hit) => {
    const range = document.createRange();
    range.setStart(hit.node, hit.idx);
    range.collapse(true);
    const dist = Math.abs(range.getBoundingClientRect().top - targetY);
    if (dist < bestDist) {
      bestDist = dist;
      best = hit;
    }
  });
  const range = document.createRange();
  range.setStart(best.node, best.idx);
  range.collapse(true);
  log.scrollTop += range.getBoundingClientRect().top - targetY;
}
if (log) {
  log.addEventListener('scroll', () => {
    if (logScrollLock) return;
    followLog = logNearEnd();
  }, {passive: true});
}
function echoMarkers(command) {
  if (command === '[[BLANK]]') return [">> ''", '>> ""'];
  if (String(command).indexOf("'") >= 0) return ['>> "' + command + '"', ">> '" + command + "'"];
  return [">> '" + command + "'"];
}
function echoCount(text, command) {
  const markers = echoMarkers(command);
  let count = 0;
  markers.forEach((marker) => {
    let at = 0;
    while (true) {
      const hit = text.indexOf(marker, at);
      if (hit < 0) break;
      count += 1;
      at = hit + marker.length;
    }
  });
  return count;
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
  if (command === '[[BLANK]]') return ">> ''";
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
    if (item.command === 'stats') return;
    const span = document.createElement('span');
    span.className = 'cmd pending-cmd';
    span.textContent = commandLine(item.command);
    log.appendChild(document.createTextNode('\\n'));
    log.appendChild(span);
  });
}
function showSentCommand(command, snap) {
  if (!command || command === 'stats') return;
  const base = snap || '';
  const already = pendingCmds.filter((item) => item.command === command).length;
  pendingCmds.push({command: command, before: echoCount(base, command) + already, snap: base, local: !snap || snap === queuedSnap});
  appendPendingCommands();
  scrollTextEnd();
}
function showQueuedCommands(commands) {
  const list = Array.isArray(commands) ? commands : [];
  pendingCmds = pendingCmds.filter((item) => {
    if (echoArrived(item.command, item.before, item.snap)) return false;
    if (list.includes(item.command)) {
      item.listed = true;
      return true;
    }
    // Keep a local command until the server has listed it. After that, the
    // full-console pending check has already seen the echo, even if combat
    // text pushed that echo out of the 500-line log.
    if (item.local && !item.listed) return true;
    return false;
  });
  list.forEach((command) => {
    if (!command || command === '[[BLANK]]' || command === 'stats') return;
    const already = pendingCmds.some((item) => item.command === command && !echoArrived(command, item.before, item.snap));
    if (already) return;
    showSentCommand(command, serverLogText);
  });
  appendPendingCommands();
}
function showServerLog(html) {
  const next = html || '';
  if (next === lastLogHtml) return;
  const keepFollow = followLog;
  const savedView = keepFollow ? null : captureLogView();
  const savedSel = keepFollow ? null : captureLogSelection();
  const grewAtEnd = !!(lastLogHtml && next.indexOf(lastLogHtml) === 0);
  logScrollLock = true;
  log.innerHTML = next;
  lastLogHtml = next;
  serverLogText = log.textContent;
  appendPendingCommands();
  if (keepFollow) {
    followLog = true;
    log.scrollTop = log.scrollHeight;
    requestAnimationFrame(() => {
      if (followLog && log) log.scrollTop = log.scrollHeight;
    });
  } else if (grewAtEnd && savedView) {
    log.scrollTop = savedView.top;
    restoreLogSelection(savedSel);
    followLog = logNearEnd();
  } else {
    restoreLogView(savedView);
    restoreLogSelection(savedSel);
    followLog = logNearEnd();
  }
  if (lastMoveError) {
    const shown = log.textContent || '';
    if (logHasMoveError(shown, lastMoveError)) clearMoveError();
    else if (moveErrorEcho && latestCommandEcho(shown) !== moveErrorEcho) clearMoveError();
    else appendMoveError(lastMoveError);
  }
  logScrollLock = false;
}
async function sendExit(dir) {
  const direction = String(dir || '').trim().toLowerCase();
  if (!direction || liveExits.indexOf(direction) < 0 || sendBusy) return;
  const sentSnap = serverLogText;
  try {
    const res = await fetch('/cmd', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({cmd: direction})
    });
    const msg = await res.json();
    if (msg.ok) noteQueued(direction, sentSnap);
  } catch (err) {}
}
function noteQueued(command, snap) {
  queuedCmd = command;
  queuedSnap = snap || '';
  queuedEchoes = echoCount(queuedSnap, command);
  queuedLast = lastCommandIn(queuedSnap);
  cmdstatus.textContent = 'Queued: ' + command;
  queuedListed = false;
  setSendEnabled(true);
  showSentCommand(command, queuedSnap);
}
function clearQueuedIfSent(pending) {
  if (!queuedCmd) return;
  const list = Array.isArray(pending) ? pending : [];
  if (list.includes(queuedCmd)) queuedListed = true;
  const text = serverLogText;
  const marker = commandLine(queuedCmd);
  const echoed = text !== queuedSnap && (echoArrived(queuedCmd, queuedEchoes, queuedSnap) || (lastCommandLine() === marker && queuedLast !== marker));
  const sent = echoed || (queuedListed && !list.includes(queuedCmd));
  if (!sent) return;
  cmdstatus.textContent = '';
  queuedCmd = '';
  queuedEchoes = 0;
  queuedSnap = '';
  queuedLast = '';
  queuedListed = false;
  setSendEnabled(true);
  scrollTextEnd();
}
cmdbar.addEventListener('submit', async (event) => {
  event.preventDefault();
  if (sendBusy) return;
  const typed = cmd.value.trim();
  const text = typed || '[[BLANK]]';
  cmdstatus.textContent = 'Sending.';
  setSendEnabled(false);
  scrollTextEnd(true);
  const sentSnap = serverLogText;
  if (typed) noteQueued(text, sentSnap);
  cmd.value = '';
  try {
    const res = await fetch('/cmd', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({cmd: text})
    });
    const msg = await res.json();
    if (msg.ok) {
      rememberCommand(typed);
      setSendEnabled(true);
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
if (cmd) cmd.addEventListener('keydown', (event) => {
  if (event.key !== 'Enter') return;
  event.preventDefault();
  if (cmdbar) cmdbar.requestSubmit();
});
let cmdKeyBusy = false;
document.addEventListener('keydown', async (event) => {
  if (!KEYS[event.code]) return;
  event.preventDefault();
  event.stopPropagation();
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
    return;
  }
  cmdKeyBusy = true;
  cmdstatus.textContent = 'Sending ' + KEYS[event.code] + '.';
  scrollTextEnd(true);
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
}, true);
loadPlan();
const refreshbtn = document.getElementById('btn-refresh');
let refreshBusy = false;
let refreshSawPending = false;
let refreshTimer = 0;
function setRefreshBusy(on) {
  refreshBusy = !!on;
  if (!refreshBusy) refreshSawPending = false;
  if (refreshTimer) {
    clearTimeout(refreshTimer);
    refreshTimer = 0;
  }
  if (refreshBusy) {
    refreshTimer = setTimeout(() => { setRefreshBusy(false); }, 180000);
  }
  if (!refreshbtn) return;
  refreshbtn.classList.toggle('busy', refreshBusy);
  refreshbtn.disabled = refreshBusy;
}
if (refreshbtn) refreshbtn.addEventListener('click', async () => {
  if (refreshBusy) return;
  setRefreshBusy(true);
  try {
    await fetch('/cmd', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({cmd: 'stats'})
    });
  } catch (err) {
    setRefreshBusy(false);
  }
});
const HOVER_CMD = {inv: ['inv'], skills: ['skills ad', 'skills co', 'skills cr', 'skills fa', 'skills fi', 'skills ma', 'skills pe', 'languages'], pack: ['l containers'], score: ['score']};
const SKILL_TREES = ['adventuring', 'covert', 'crafts', 'faith', 'fighting', 'magic', 'people', 'languages'];
const HOVER_BTN = {inv: 'btn-inv', skills: 'btn-skills', pack: 'btn-pack', score: 'btn-score'};
const HOVER_TIP = {inv: 'tip-inv', skills: 'tip-skills', pack: 'tip-pack', score: 'tip-score'};
function hoverButton(key) {
  return document.getElementById(HOVER_BTN[key]);
}
const GEAR_PANELS = ['inv', 'pack', 'drawer'];
function gearKeep(key) {
  return GEAR_PANELS.indexOf(key) >= 0 ? GEAR_PANELS : [];
}
function clearHoverOpen(keep) {
  const kept = keep || [];
  Object.keys(HOVER_BTN).forEach((key) => {
    if (kept.indexOf(key) >= 0) return;
    const btn = hoverButton(key);
    if (btn) btn.classList.remove('open');
  });
  if (kept.indexOf('drawer') >= 0) return;
  const drawer = document.getElementById('btn-drawer');
  if (drawer) drawer.classList.remove('open');
}
let vaultPackLayoutBusy = false;
function layoutVaultPack() {
  if (vaultPackLayoutBusy) return;
  const panels = [
    {btn: document.getElementById('btn-inv'), tip: document.getElementById('tip-inv')},
    {btn: document.getElementById('btn-drawer'), tip: document.getElementById('tip-drawer')},
    {btn: document.getElementById('btn-pack'), tip: document.getElementById('tip-pack')}
  ];
  if (panels.some((panel) => !panel.btn || !panel.tip)) return;
  vaultPackLayoutBusy = true;
  try {
    const open = panels.filter((panel) => panel.btn.classList.contains('open'));
    panels.forEach((panel) => {
      if (open.length < 2 || !panel.btn.classList.contains('open')) {
        panel.tip.style.top = '';
        panel.tip.style.maxHeight = '';
      }
    });
    if (open.length < 2) return;
    const anchorTop = open[0].btn.getBoundingClientRect().top;
    const cmdbar = document.getElementById('cmdbar');
    const bottom = cmdbar ? cmdbar.getBoundingClientRect().top : window.innerHeight;
    const available = Math.max(180, Math.floor(bottom - anchorTop - 8));
    const gap = 8;
    const each = Math.max(90, Math.floor((available - gap * (open.length - 1)) / open.length));
    let offset = 0;
    open.forEach((panel) => {
      const top = Math.round(anchorTop - panel.btn.getBoundingClientRect().top + offset) + 'px';
      if (panel.tip.style.maxHeight !== each + 'px') panel.tip.style.maxHeight = each + 'px';
      if (panel.tip.style.top !== top) panel.tip.style.top = top;
      offset += panel.tip.getBoundingClientRect().height + gap;
    });
  } finally {
    vaultPackLayoutBusy = false;
  }
}
function showHoverIndex(tip) {
  if (!tip) return;
  tip.classList.remove('detail');
  tip.querySelectorAll('.skilltree, .containerbox, .vaultbox').forEach((section) => {
    section.classList.remove('shown');
  });
  tip.querySelectorAll('.hoverlink').forEach((link) => {
    link.classList.remove('active');
  });
}
function showHoverDetail(tip, section) {
  if (!tip || !section) return;
  tip.classList.add('detail');
  tip.querySelectorAll('.skilltree, .containerbox, .vaultbox').forEach((node) => {
    node.classList.toggle('shown', node === section);
  });
  const key = section.dataset.container || section.dataset.tree || section.dataset.vault || '';
  tip.querySelectorAll('.hoverlink').forEach((link) => {
    link.classList.toggle('active', (link.dataset.container || link.dataset.tree || link.dataset.vault || '') === key);
  });
}
let vaultHereNow = '';
function showVaultHere(tip) {
  if (!tip) return;
  const id = vaultHereNow;
  const section = id ? tip.querySelector('.vaultbox[data-vault="' + id + '"]') : null;
  if (section) {
    showHoverDetail(tip, section);
    return;
  }
  showHoverFirst(tip);
}
function showHoverFirst(tip) {
  if (!tip) return;
  const link = tip.querySelector('.hoverlink');
  if (!link) {
    showHoverIndex(tip);
    return;
  }
  const section = link.dataset.container
    ? tip.querySelector('.containerbox[data-container="' + link.dataset.container + '"]')
    : link.dataset.vault
      ? tip.querySelector('.vaultbox[data-vault="' + link.dataset.vault + '"]')
      : tip.querySelector('.skilltree[data-tree="' + link.dataset.tree + '"]');
  showHoverDetail(tip, section);
}
function beginHover(key) {
  const btn = hoverButton(key);
  const tip = document.getElementById(HOVER_TIP[key]);
  if (!btn || !tip) return;
  const open = btn.classList.contains('open');
  clearHoverOpen(gearKeep(key));
  if (open) {
    btn.classList.remove('open');
    showHoverIndex(tip);
    layoutVaultPack();
    return;
  }
  btn.classList.add('open');
  if (key === 'pack' || key === 'skills') showHoverFirst(tip);
  else showHoverIndex(tip);
  layoutVaultPack();
}
async function copyTipText(copybtn) {
  const tree = copybtn ? (copybtn.closest('.skilltree') || copybtn.closest('.containerbox') || copybtn.closest('.vaultbox')) : null;
  const tip = copybtn ? copybtn.closest('.tip') : null;
  let text = '';
  if (copybtn && copybtn.classList.contains('copyall') && tip) {
    const sections = [];
    tip.querySelectorAll('.skilltree, .containerbox, .vaultbox').forEach((section) => {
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
      showHoverIndex(tip);
      layoutVaultPack();
    });
  }
  if (tip) {
    tip.querySelectorAll('.hoverlink').forEach((link) => {
      link.addEventListener('click', (event) => {
        event.preventDefault();
        event.stopPropagation();
        const section = link.dataset.container
          ? tip.querySelector('.containerbox[data-container="' + link.dataset.container + '"]')
          : link.dataset.vault
            ? tip.querySelector('.vaultbox[data-vault="' + link.dataset.vault + '"]')
            : tip.querySelector('.skilltree[data-tree="' + link.dataset.tree + '"]');
        showHoverDetail(tip, section);
        layoutVaultPack();
      });
    });
    if (key === 'pack') {
      tip.addEventListener('click', (event) => {
        const item = event.target.closest('.packitem');
        if (!item || !tip.contains(item)) return;
        if (suppressItemClick) {
          event.preventDefault();
          event.stopPropagation();
          return;
        }
        event.preventDefault();
        event.stopPropagation();
        fillGetCommand(item);
      });
    }
    if (key === 'inv') {
      tip.addEventListener('click', (event) => {
        const item = event.target.closest('.invitem');
        if (!item || !tip.contains(item)) return;
        event.preventDefault();
        event.stopPropagation();
        if (suppressItemClick) return;
        addItemText(item);
      });
    }
  }
  btn.addEventListener('click', (event) => {
    if (event.target.closest('.tip')) return;
    beginHover(key);
  });
});
(function bindDrawerButton() {
  const btn = document.getElementById('btn-drawer');
  const tip = document.getElementById('tip-drawer');
  if (!btn || !tip) return;
  const copybtns = tip.querySelectorAll('.copytip');
  const closebtn = tip.querySelector('.closetip');
  tip.addEventListener('mousedown', (event) => { event.stopPropagation(); });
  tip.addEventListener('click', (event) => { event.stopPropagation(); });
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
      showHoverIndex(tip);
      layoutVaultPack();
    });
  }
  tip.querySelectorAll('.hoverlink').forEach((link) => {
    link.addEventListener('click', (event) => {
      event.preventDefault();
      event.stopPropagation();
      const section = tip.querySelector('.vaultbox[data-vault="' + link.dataset.vault + '"]');
      showHoverDetail(tip, section);
      layoutVaultPack();
    });
  });
  tip.addEventListener('click', (event) => {
    const item = event.target.closest('.vaultitem');
    if (!item || !tip.contains(item)) return;
    if (suppressItemClick) {
      event.preventDefault();
      event.stopPropagation();
      return;
    }
    event.preventDefault();
    event.stopPropagation();
    fillGetCommand(item);
  });
  btn.addEventListener('click', (event) => {
    if (event.target.closest('.tip')) return;
    const open = btn.classList.contains('open');
    clearHoverOpen(['inv', 'pack', 'drawer']);
    if (open) {
      btn.classList.remove('open');
      showHoverIndex(tip);
      layoutVaultPack();
      return;
    }
    btn.classList.add('open');
    showVaultHere(tip);
    layoutVaultPack();
  });
})();
window.addEventListener('resize', layoutVaultPack);
['tip-inv', 'tip-pack', 'tip-drawer'].forEach((id) => {
  const tip = document.getElementById(id);
  if (tip && window.ResizeObserver) new ResizeObserver(layoutVaultPack).observe(tip);
});
const tellwin = document.getElementById('tellwin');
const telllog = document.getElementById('telllog');
const showtell = document.getElementById('showtell');
let tellSeq = 0;
let tellAlertSeq = 0;
let tellReady = false;
let tellLoading = false;
let tellReload = false;
let tellOpenAfter = false;
function scrollTellsNewest() {
  if (!telllog) return;
  telllog.scrollTop = telllog.scrollHeight;
}
function setTellOpen(open) {
  if (!tellwin || !showtell) return;
  tellwin.classList.toggle('open', !!open);
  tellwin.hidden = !open;
  showtell.hidden = false;
  showtell.setAttribute('aria-label', open ? 'Close tells' : 'Tells');
  showtell.innerHTML = open
    ? 'Close<span class="tellarrow" aria-hidden="true">▼</span>'
    : 'Tells<span class="tellarrow" aria-hidden="true">▲</span>';
  if (open) {
    scrollTellsNewest();
    requestAnimationFrame(scrollTellsNewest);
  }
  if (followLog) {
    scrollTextEnd();
    requestAnimationFrame(() => scrollTextEnd());
  }
}
function escapeTellAttr(text) {
  return String(text || '').replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
}
function findTellName(text, name) {
  const needle = String(name || '');
  if (!needle) return -1;
  let at = 0;
  while (at <= text.length - needle.length) {
    const hit = text.indexOf(needle, at);
    if (hit < 0) return -1;
    const before = hit === 0 ? '' : text.charAt(hit - 1);
    const after = hit + needle.length >= text.length ? '' : text.charAt(hit + needle.length);
    const bound = (ch) => !ch || !/[A-Za-z0-9]/.test(ch);
    const possessive = after === "'" && (hit + needle.length + 1 >= text.length || text.charAt(hit + needle.length + 1).toLowerCase() === 's');
    if (bound(before) && (bound(after) || possessive)) return hit;
    at = hit + 1;
  }
  return -1;
}
function wrapTellName(row) {
  const name = (row.dataset.name || '').trim();
  if (!name) return;
  const walker = document.createTreeWalker(row, NodeFilter.SHOW_TEXT);
  const nodes = [];
  let full = '';
  while (walker.nextNode()) {
    nodes.push({node: walker.currentNode, start: full.length});
    full += walker.currentNode.textContent || '';
  }
  const at = findTellName(full, name);
  if (at < 0) return;
  const end = at + name.length;
  for (let i = nodes.length - 1; i >= 0; i--) {
    const node = nodes[i].node;
    const start = nodes[i].start;
    const stop = start + (node.textContent || '').length;
    const from = Math.max(at, start);
    const to = Math.min(end, stop);
    if (from >= to || !node.parentNode) continue;
    const text = node.textContent || '';
    const localFrom = from - start;
    const localTo = to - start;
    const span = document.createElement('span');
    span.className = 'tellname';
    span.dataset.name = name;
    span.textContent = text.slice(localFrom, localTo);
    const parent = node.parentNode;
    if (localTo < text.length) parent.insertBefore(document.createTextNode(text.slice(localTo)), node.nextSibling);
    parent.insertBefore(span, node.nextSibling);
    if (localFrom > 0) node.textContent = text.slice(0, localFrom);
    else parent.removeChild(node);
  }
}
function appendSendName(name) {
  const text = String(name || '').trim();
  if (!text || !cmd) return;
  const cur = cmd.value || '';
  if (!cur) cmd.value = text;
  else if (/\\s$/.test(cur)) cmd.value = cur + text;
  else cmd.value = cur + ' ' + text;
  cmd.focus();
  cmd.setSelectionRange(cmd.value.length, cmd.value.length);
  rememberCmdCaret();
}
function renderTells(records) {
  if (!telllog) return;
  const rows = Array.isArray(records) ? records.slice() : [];
  rows.sort((a, b) => {
    const offset = (Number(a && a.offset) || 0) - (Number(b && b.offset) || 0);
    if (offset) return offset;
    return (Number(a && a.seq) || 0) - (Number(b && b.seq) || 0);
  });
  telllog.innerHTML = rows.map((row) => {
    const html = row && row.html ? row.html : '';
    const name = row && row.name ? String(row.name) : '';
    return '<div class="tellrow" data-name="' + escapeTellAttr(name) + '">' + html + '</div>';
  }).join('');
  telllog.querySelectorAll('.tellrow').forEach((row) => wrapTellName(row));
  scrollTellsNewest();
  requestAnimationFrame(scrollTellsNewest);
}
function appendTells(records) {
  if (!telllog) return;
  const rows = Array.isArray(records) ? records.slice() : [];
  if (!rows.length) return;
  rows.sort((a, b) => {
    const offset = (Number(a && a.offset) || 0) - (Number(b && b.offset) || 0);
    if (offset) return offset;
    return (Number(a && a.seq) || 0) - (Number(b && b.seq) || 0);
  });
  rows.forEach((row) => {
    const html = row && row.html ? row.html : '';
    const name = row && row.name ? String(row.name) : '';
    const node = document.createElement('div');
    node.className = 'tellrow';
    node.dataset.name = name;
    node.innerHTML = html;
    telllog.appendChild(node);
    wrapTellName(node);
  });
  scrollTellsNewest();
}
if (telllog) telllog.addEventListener('click', (event) => {
  const hit = event.target.closest ? event.target.closest('.tellname') : null;
  if (!hit || !telllog.contains(hit)) return;
  event.preventDefault();
  appendSendName(hit.dataset.name || hit.textContent);
});
async function loadTells(openOnNew) {
  if (tellLoading) {
    tellReload = true;
    tellOpenAfter = tellOpenAfter || !!openOnNew;
    return;
  }
  tellLoading = true;
  try {
    const since = tellReady ? tellSeq : 0;
    const res = await fetch('/tells?since=' + since, {cache: 'no-store'});
    const data = await res.json();
    const seq = Number(data && data.seq) || 0;
    const alertSeq = Number(data && data.alertSeq) || 0;
    const alertGrew = tellReady && alertSeq > tellAlertSeq;
    if (tellReady && openOnNew && alertGrew) {
      const wasClosed = !tellwin.classList.contains('open');
      setTellOpen(true);
      if (wasClosed) tellDing();
    }
    if (tellReady && since > 0) appendTells(data && data.records);
    else renderTells(data && data.records);
    tellSeq = seq;
    tellAlertSeq = alertSeq;
    if (!tellReady) tellReady = true;
  } catch (err) {
  } finally {
    tellLoading = false;
    if (tellReload) {
      const openAgain = tellOpenAfter;
      tellReload = false;
      tellOpenAfter = false;
      loadTells(openAgain);
    }
  }
}
let tellAudio = null;
function tellDing() {
  try {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return;
    if (!tellAudio) tellAudio = new Ctx();
    if (tellAudio.state === 'suspended') tellAudio.resume();
    const now = tellAudio.currentTime;
    const osc = tellAudio.createOscillator();
    const gain = tellAudio.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(784, now);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(0.06, now + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.32);
    osc.connect(gain);
    gain.connect(tellAudio.destination);
    osc.start(now);
    osc.stop(now + 0.34);
  } catch (err) {}
}
function armTellAudio() {
  try {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return;
    if (!tellAudio) tellAudio = new Ctx();
    if (tellAudio.state === 'suspended') tellAudio.resume();
  } catch (err) {}
}
document.addEventListener('pointerdown', armTellAudio);
document.addEventListener('keydown', armTellAudio);
function noteTellSeq(seq, alertSeq) {
  const next = Number(seq) || 0;
  const alertNext = Number(alertSeq) || 0;
  if (!tellReady || next !== tellSeq || alertNext !== tellAlertSeq) {
    loadTells(tellReady && alertNext > tellAlertSeq);
  }
}
if (showtell) showtell.addEventListener('click', () => {
  const open = !(tellwin && tellwin.classList.contains('open'));
  setTellOpen(open);
  if (open) loadTells(false);
});
setTellOpen(false);
loadTells(false);
const source = new EventSource('/events');
source.onopen = () => {
  status.textContent = 'Live. Updates when a command is sent or the screen changes.';
  loadTells(tellReady);
};
source.onerror = () => { status.textContent = 'Reconnecting…'; };
let mapQueue = [];
let mapTimer = 0;
let lastMapPathKey = '';
function noteMinimap(ok) {
  fetch('/minimap/missing', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({missing: !ok})
  }).catch(() => {});
  if (ok) return;
  const citymap = document.getElementById('citymap');
  if (!citymap || !citymap.dataset.stamp || citymap.dataset.retry === citymap.dataset.stamp) return;
  citymap.dataset.retry = citymap.dataset.stamp;
  setTimeout(() => {
    citymap.src = '/minimap.png?v=' + encodeURIComponent(citymap.dataset.stamp) + '&r=' + Date.now();
  }, 800);
}
function showMapStep(step) {
  const citymap = document.getElementById('citymap');
  if (citymap && step.stamp && citymap.dataset.stamp !== step.stamp) {
    citymap.dataset.stamp = step.stamp;
    citymap.onload = () => { noteMinimap(true); placeMapBars(); };
    citymap.onerror = () => { noteMinimap(false); };
    citymap.src = '/minimap.png?v=' + encodeURIComponent(step.stamp);
  }
  if (step.mark) miniMark = step.mark;
  if (step.x != null && step.y != null) {
    mapStepHere = {x: step.x, y: step.y, name: step.street || '', map: step.map || ''};
  }
  startMapFlash();
  paintMiniMark();
  if (fullmap && fullmap.classList.contains('open')) paintMapMarks();
  if (step.street) {
    const street = document.getElementById('street');
    if (street) street.textContent = step.street;
  }
  placeMapBars();
}
function queueMapPath(path) {
  if (!path || !path.length) return;
  path.forEach((step) => mapQueue.push(step));
  if (mapTimer) return;
  const tick = () => {
    const step = mapQueue.shift();
    if (step) showMapStep(step);
    mapTimer = mapQueue.length ? setTimeout(tick, 40) : 0;
    if (!mapQueue.length) {
      mapStepHere = null;
      if (fullmap && fullmap.classList.contains('open')) refreshOpenFullMap('');
    }
  };
  tick();
}
source.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  if (refreshBusy && msg.statsPending === true) refreshSawPending = true;
  if (refreshBusy && refreshSawPending && msg.statsPending === false) setRefreshBusy(false);
  setBar('hpbar', msg.hp_pct, msg.hp == null ? 'HP' : ('HP ' + msg.hp + '/' + msg.hp_max));
  setBar('gpbar', msg.gp_pct, msg.gp == null ? 'GP' : ('GP ' + msg.gp + '/' + msg.gp_max));
  setXpBar(msg.xp);
  setBurdenBar(msg.burden_pct);
  if (typeof msg.log === 'string') showServerLog(msg.log);
  if (msg.pending) showQueuedCommands(msg.pending);
  noteTellSeq(msg.tellSeq, msg.tellAlertSeq);
  const mapPathKey = (msg.map_path || []).map((step) => (step.stamp || '') + '#' + (step.room_id || step.street || '')).join('|');
  if (msg.map_path && msg.map_path.length && mapPathKey !== lastMapPathKey) {
    lastMapPathKey = mapPathKey;
    queueMapPath(msg.map_path);
  } else {
    const citymap = document.getElementById('citymap');
    if (citymap && msg.map_stamp && citymap.dataset.stamp !== msg.map_stamp) {
      citymap.dataset.stamp = msg.map_stamp;
      citymap.onload = () => { noteMinimap(true); placeMapBars(); };
      citymap.onerror = () => { noteMinimap(false); };
      citymap.src = '/minimap.png?v=' + encodeURIComponent(msg.map_stamp);
      mapStepHere = null;
      refreshOpenFullMap(msg.map_stamp);
    }
    if (msg.map_mark) miniMark = msg.map_mark;
    startMapFlash();
    paintMiniMark();
  }
  if (typeof msg.day === 'boolean') showDayNight(msg.day);
  if (Array.isArray(msg.exits)) showExits(msg.exits);
  const street = document.getElementById('street');
  if (street && msg.street) street.textContent = msg.street;
  if (typeof msg.vaultHere === 'string') {
    const vaultChanged = msg.vaultHere !== vaultHereNow;
    vaultHereNow = msg.vaultHere;
    const vaultbtn = document.getElementById('btn-drawer');
    const vaulttip = document.getElementById('tip-drawer');
    if (vaultChanged && vaultHereNow && vaultbtn && vaulttip && vaultbtn.classList.contains('open')) {
      showVaultHere(vaulttip);
      layoutVaultPack();
    }
  }
  placeMapBars();
  const huntEnded = !msg.huntstep && !!lastHuntStep;
  lastHuntStep = msg.huntstep || '';
  setStepBar(msg.huntstep);
  if (huntEnded) {
    mapBusy = false;
    refreshMapGo();
  }
  if (fullmap && fullmap.classList.contains('open') && !msg.huntstep) syncMapBusy();
  const tips = {inv: 'tip-inv', score: 'tip-score'};
  Object.keys(tips).forEach((key) => {
    const node = document.getElementById(tips[key]);
    const tiptext = node ? node.querySelector('.tiptext') : null;
    if (tiptext && msg.panels && msg.panels[key]) {
      if (key === 'inv' && msg.panels.invHtml) tiptext.innerHTML = msg.panels.invHtml;
      else if (key !== 'inv') tiptext.textContent = msg.panels[key];
    }
  });
  refreshCarriedPanel(msg);
  const packtip = dragActive ? null : document.getElementById('tip-pack');
  const packparts = msg.panels && msg.panels.packParts;
  const packmeta = msg.panels && msg.panels.packMeta;
  const packorder = (msg.panels && msg.panels.packOrder) || packOrderNow;
  syncPackContainers(packorder);
  const packnames = {};
  packorder.forEach((name) => { packnames[name] = name.charAt(0).toUpperCase() + name.slice(1); });
  if (packtip && packparts && typeof packparts === 'object') {
    packorder.forEach((name) => {
      const box = packtip.querySelector('.containerbox[data-container="' + name + '"]');
      const node = box ? box.querySelector('.tiptext') : null;
      const label = box ? box.querySelector('.treelabel') : null;
      const link = packtip.querySelector('.hoverlink[data-container="' + name + '"]');
      const packhtml = msg.panels && msg.panels.packHtml;
      if (node && packhtml && packhtml[name]) node.innerHTML = packhtml[name];
      else if (node && packparts[name]) node.textContent = packparts[name];
      const meta = packmeta && packmeta[name] ? packmeta[name] : {};
      if (link) {
        link.textContent = '';
        const linkTitle = document.createElement('span');
        linkTitle.className = 'condname';
        linkTitle.textContent = packnames[name];
        if (meta.colour) linkTitle.style.color = meta.colour;
        link.appendChild(linkTitle);
      }
      if (label) {
        label.textContent = '';
        const title = document.createElement('span');
        title.className = 'condname';
        title.textContent = packnames[name];
        if (meta.colour) title.style.color = meta.colour;
        label.appendChild(title);
        if (meta.fullness) {
          const full = document.createElement('span');
          full.className = 'fullness';
          full.textContent = ' (' + meta.fullness + ')';
          label.appendChild(full);
        }
      }
    });
  }
  const drawertip = dragActive ? null : document.getElementById('tip-drawer');
  const vaultparts = msg.panels && msg.panels.vaultParts;
  const vaultmeta = msg.panels && msg.panels.vaultMeta;
  const vaultnames = {nella: 'Nella', jonas: 'Jonas', genua: 'Genua', ephebe: 'Ephebe', bp: 'Bes Pelargic', djb: 'Djelibeybi', oc: 'Ohulan'};
  if (drawertip && vaultparts && typeof vaultparts === 'object') {
    Object.keys(vaultnames).forEach((name) => {
      const box = drawertip.querySelector('.vaultbox[data-vault="' + name + '"]');
      const node = box ? box.querySelector('.tiptext') : null;
      const label = box ? box.querySelector('.treelabel') : null;
      const vaulthtml = msg.panels && msg.panels.vaultHtml;
      if (node && vaulthtml && vaulthtml[name]) node.innerHTML = vaulthtml[name];
      else if (node && vaultparts[name]) node.textContent = vaultparts[name];
      const meta = vaultmeta && vaultmeta[name] ? vaultmeta[name] : {};
      if (box) box.dataset.store = meta.store || '';
      if (label) {
        label.textContent = '';
        const title = document.createElement('span');
        title.className = 'condname';
        title.textContent = vaultnames[name];
        label.appendChild(title);
        if (meta.fullness) {
          const full = document.createElement('span');
          full.className = 'fullness';
          full.textContent = ' (' + meta.fullness + ')';
          label.appendChild(full);
        }
      }
    });
  }
  const skilltip = document.getElementById('tip-skills');
  const skilltrees = msg.panels && msg.panels.skills;
  if (skilltip && skilltrees && typeof skilltrees === 'object') {
    SKILL_TREES.forEach((name) => {
      const node = skilltip.querySelector('.skilltree[data-tree="' + name + '"] .tiptext');
      if (node && skilltrees[name]) node.textContent = skilltrees[name];
    });
  }
  fight.textContent = msg.fight;
  fight.className = msg.tone;
  refreshCarriedPanel(msg);
  fightingNow = !!msg.fighting;
  if (msg.fightjob) {
    fightBusy = !!msg.fightjob.busy;
    if (msg.fightjob.message) cmdstatus.textContent = msg.fightjob.message;
    else if (!fightBusy && cmdstatus.textContent.indexOf('Fighting ') === 0) cmdstatus.textContent = '';
  }
  showPeople(msg.people);
  if (msg.plan) showPlan(msg.plan);
  clearQueuedIfSent(msg.pending);
  layoutVaultPack();
  scrollTextEnd();
  requestAnimationFrame(scrollTextEnd);
};
const fullmap = document.getElementById('fullmap');
const fullmapimg = document.getElementById('fullmapimg');
const fullmapdraw = document.getElementById('fullmapdraw');
const fullmapgo = document.getElementById('fullmapgo');
const fullmapcancel = document.getElementById('fullmapcancel');
const fullmapnote = document.getElementById('fullmapnote');
const fullmapstatus = document.getElementById('fullmapstatus');
const fullmaphunts = document.getElementById('fullmaphunts');
const fullmapitems = document.getElementById('fullmapitems');
const fullmapitemsrow = document.getElementById('fullmapitemsrow');
const fullmapswap = document.getElementById('fullmapswap');
const citymapOpen = document.getElementById('citymap');
let mapState = null;
let mapView = 'building';
let mapMode = 'speedwalk';
let mapPick = null;
let mapHunt = '';
let mapPathOk = false;
let mapBusy = false;
let lastHuntStep = '';
let mapFlashOn = true;
let mapFlashTimer = null;
function mapNote(text) {
  if (fullmapnote) fullmapnote.textContent = text || '';
}
function syncMapSwap() {
  if (!fullmapswap) return;
  const can = !!(mapState && mapState.can_swap);
  fullmapswap.hidden = !can;
  fullmapswap.textContent = mapView === 'city' ? 'Building map' : 'City map';
}
function showFullMapImage() {
  if (!fullmapimg) return;
  fullmapimg.onload = () => { fitFullMap(); drawMapMarks(); centerFullMap(); };
  fullmapimg.onerror = () => { mapNote('Map image failed to load.'); };
  fullmapimg.src = '/fullmap.png?view=' + encodeURIComponent(mapView) + '&v=' + Date.now();
}
function setMapMode(mode) {
  mapMode = mode;
  document.querySelectorAll('#fullmapbar button[data-mode]').forEach((btn) => {
    btn.classList.toggle('on', btn.dataset.mode === mode);
  });
  if (fullmaphunts) fullmaphunts.classList.toggle('show', mode === 'route');
  if (fullmapitemsrow) fullmapitemsrow.classList.toggle('show', mode === 'itemhunt');
  if (mapPick && (mode === 'speedwalk' || mode === 'hunt')) loadMapPath();
  else refreshMapGo();
}
function fitFullMap() {
  if (!fullmap || !fullmap.classList.contains('open') || !fullmapimg) return;
  const nw = fullmapimg.naturalWidth || (mapState && mapState.width) || 0;
  const nh = fullmapimg.naturalHeight || (mapState && mapState.height) || 0;
  const view = document.getElementById('fullmapview');
  if (!nw || !nh || !view) return;
  fullmapimg.style.width = nw + 'px';
  fullmapimg.style.height = nh + 'px';
  if (fullmapdraw) {
    fullmapdraw.style.width = nw + 'px';
    fullmapdraw.style.height = nh + 'px';
  }
}
function centerFullMap() {
  const view = document.getElementById('fullmapview');
  const here = mapState && mapState.here;
  if (!view || !here || here.x == null || here.y == null) return;
  view.scrollLeft = Math.max(0, Math.round(here.x - view.clientWidth / 2));
  view.scrollTop = Math.max(0, Math.round(here.y - view.clientHeight / 2));
}
function stopMapFlash() {
  if (mapFlashTimer) {
    clearInterval(mapFlashTimer);
    mapFlashTimer = null;
  }
  mapFlashOn = true;
}
function startMapFlash() {
  if (mapFlashTimer) return;
  mapFlashOn = true;
  mapFlashTimer = setInterval(() => {
    mapFlashOn = !mapFlashOn;
    paintMiniMark();
    if (fullmap && fullmap.classList.contains('open')) paintMapMarks();
  }, 500);
}
let miniMark = null;
let mapStepHere = null;
function paintMiniMark() {
  const canvas = document.getElementById('citymark');
  if (!canvas) return;
  if (canvas.width !== 126 || canvas.height !== 126) {
    canvas.width = 126;
    canvas.height = 126;
  }
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, 126, 126);
  if (!miniMark || miniMark.x == null || miniMark.y == null) return;
  ctx.strokeStyle = mapFlashOn ? '#ff2020' : '#22e022';
  ctx.lineWidth = 3;
  ctx.globalAlpha = 1;
  ctx.beginPath();
  ctx.arc(miniMark.x + 0.5, miniMark.y + 0.5, 5, 0, Math.PI * 2);
  ctx.stroke();
}
function paintMapMarks() {
  if (!fullmapimg || !fullmapdraw || !mapState) return;
  const w = fullmapdraw.width || fullmapimg.naturalWidth || mapState.width || 0;
  const h = fullmapdraw.height || fullmapimg.naturalHeight || mapState.height || 0;
  const ctx = fullmapdraw.getContext('2d');
  ctx.clearRect(0, 0, w, h);
  function square(room, colour) {
    if (!room || room.x == null || room.y == null) return;
    ctx.strokeStyle = colour;
    ctx.lineWidth = mapFlashOn ? 3 : 2;
    ctx.globalAlpha = mapFlashOn ? 1 : 0.45;
    const size = mapFlashOn ? 14 : 10;
    ctx.strokeRect(room.x - size / 2, room.y - size / 2, size, size);
    ctx.globalAlpha = 1;
  }
  const playHere = mapStepHere && mapStepHere.x != null ? mapStepHere : null;
  const here = playHere && (!mapState.map || !playHere.map || playHere.map === mapState.map) ? playHere : mapState.here;
  square(here, '#22c322');
  square(mapPick, '#dc1414');
}
function drawMapMarks() {
  if (!fullmapimg || !fullmapdraw || !mapState) return;
  const w = fullmapimg.naturalWidth || mapState.width || 0;
  const h = fullmapimg.naturalHeight || mapState.height || 0;
  if (fullmapdraw.width !== w || fullmapdraw.height !== h) {
    fullmapdraw.width = w;
    fullmapdraw.height = h;
  }
  fitFullMap();
  paintMapMarks();
  if (fullmap && fullmap.classList.contains('open')) startMapFlash();
}
function refreshMapGo() {
  if (!fullmapgo) return;
  let ready = false;
  if (mapBusy) ready = false;
  else if (mapMode === 'survey') ready = true;
  else if (mapMode === 'route') ready = !!mapHunt;
  else if (mapMode === 'itemhunt') ready = !!(fullmapitems && fullmapitems.value.trim());
  else ready = !!(mapPick && mapPathOk);
  fullmapgo.disabled = !ready;
}
async function syncMapBusy() {
  try {
    const res = await fetch('/fullmap/running');
    const msg = await res.json();
    mapBusy = !!msg.running;
  } catch (err) {}
  refreshMapGo();
}
let mapPathTicket = 0;
async function loadMapPath() {
  mapPathOk = false;
  const pick = mapPick;
  if (!pick || !pick.room_id) {
    refreshMapGo();
    return;
  }
  const ticket = ++mapPathTicket;
  const roomId = pick.room_id;
  const roomName = pick.name || 'Selected room';
  try {
    let res = null;
    try {
      res = await fetch('/fullmap/path?room_id=' + encodeURIComponent(roomId));
    } catch (err) {
      res = await fetch('/fullmap/path?room_id=' + encodeURIComponent(roomId));
    }
    const msg = await res.json();
    if (ticket !== mapPathTicket || !mapPick || mapPick.room_id !== roomId) return;
    mapPathOk = !!msg.ok;
    if (!msg.ok) mapNote(msg.message || 'No path from here to that room.');
    else if (mapMode === 'speedwalk' || mapMode === 'hunt') {
      const steps = Array.isArray(msg.steps) ? msg.steps : [];
      mapNote(roomName + (steps.length ? (': ' + steps.join(', ')) : ': already here'));
    }
  } catch (err) {
    if (ticket !== mapPathTicket || !mapPick || mapPick.room_id !== roomId) return;
    mapPathOk = false;
    mapNote('Path check failed.');
  }
  if (ticket === mapPathTicket) refreshMapGo();
}
function clearMapPick() {
  mapPick = null;
  mapPathOk = false;
  drawMapMarks();
  refreshMapGo();
}
function pickRoom(room) {
  if (mapPick) {
    const same = !!(room && mapPick.room_id && room.room_id === mapPick.room_id);
    clearMapPick();
    if (same || !room) {
      mapNote(mapState && mapState.here && mapState.here.name ? ('Here: ' + mapState.here.name) : 'Target cleared.');
      return;
    }
  }
  mapPick = room;
  drawMapMarks();
  if (room) mapNote(room.name || 'Selected room');
  if (mapMode === 'speedwalk' || mapMode === 'hunt') loadMapPath();
  else refreshMapGo();
}
function nearestMapRoom(x, y) {
  if (!mapState || !mapState.rooms) return null;
  let best = null;
  let bestD = null;
  const tied = [];
  mapState.rooms.forEach((room) => {
    const dist = (room.x - x) * (room.x - x) + (room.y - y) * (room.y - y);
    if (bestD == null || dist < bestD) {
      bestD = dist;
      best = room;
      tied.length = 0;
      tied.push(room);
    } else if (dist === bestD) tied.push(room);
  });
  if (mapState.here && mapState.here.room_id) {
    const prefer = tied.find((room) => room.room_id === mapState.here.room_id);
    if (prefer) return prefer;
  }
  return best;
}
async function openFullMap() {
  if (!fullmap) return;
  fullmap.classList.add('open');
  mapPick = null;
  mapHunt = '';
  mapPathOk = false;
  mapBusy = false;
  mapView = 'building';
  mapNote('Loading map.');
  setMapMode(mapMode || 'speedwalk');
  syncMapBusy();
  showFullMapImage();
  try {
    const res = await fetch('/fullmap?view=' + encodeURIComponent(mapView));
    mapState = await res.json();
    fullmapStamp = mapState.stamp || '';
    mapBusy = !!mapState.running;
    if (mapState.can_swap) mapView = mapState.view || 'building';
    else mapView = 'building';
    syncMapSwap();
    if (fullmapstatus) fullmapstatus.textContent = mapState.map || '';
    fillMapHunts(mapState.hunts || []);
    mapNote(mapState.here && mapState.here.name ? ('Here: ' + mapState.here.name) : 'Map loaded.');
    drawMapMarks();
    centerFullMap();
    refreshMapGo();
  } catch (err) {
    mapNote('Full map failed to load.');
  }
}
async function swapFullMap() {
  if (!mapState || !mapState.can_swap) return;
  mapView = mapView === 'city' ? 'building' : 'city';
  mapPick = null;
  mapPathOk = false;
  mapNote('Loading map.');
  showFullMapImage();
  try {
    const res = await fetch('/fullmap?view=' + encodeURIComponent(mapView));
    mapState = await res.json();
    mapBusy = !!mapState.running;
    if (!mapState.can_swap) mapView = 'building';
    syncMapSwap();
    if (fullmapstatus) fullmapstatus.textContent = mapState.map || '';
    fillMapHunts(mapState.hunts || []);
    mapNote(mapState.here && mapState.here.name ? ('Here: ' + mapState.here.name) : 'Map loaded.');
    drawMapMarks();
    centerFullMap();
    refreshMapGo();
  } catch (err) {
    mapNote('Full map failed to load.');
  }
}
let fullmapStamp = '';
let fullmapRefresh = 0;
function fillMapHunts(hunts) {
  if (!fullmaphunts) return;
  fullmaphunts.innerHTML = '';
  if (!hunts.length) {
    const empty = document.createElement('span');
    empty.textContent = 'No saved hunt starts in this room.';
    fullmaphunts.appendChild(empty);
    return;
  }
  hunts.forEach((name) => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.textContent = name;
    btn.classList.toggle('on', name === mapHunt);
    btn.addEventListener('click', () => {
      mapHunt = name;
      fullmaphunts.querySelectorAll('button').forEach((node) => node.classList.toggle('on', node === btn));
      mapNote('Route hunt: ' + name);
      refreshMapGo();
    });
    fullmaphunts.appendChild(btn);
  });
}
function nextCanStay(view) {
  return view !== 'city' || !!(mapState && mapState.can_swap);
}
async function refreshOpenFullMap(stamp) {
  if (!fullmap || !fullmap.classList.contains('open')) return;
  if (stamp && stamp === fullmapStamp) {
    syncMapBusy();
    return;
  }
  const ticket = ++fullmapRefresh;
  try {
    if (!nextCanStay(mapView)) mapView = 'building';
    const res = await fetch('/fullmap?view=' + encodeURIComponent(mapView));
    const next = await res.json();
    if (ticket !== fullmapRefresh || !fullmap.classList.contains('open')) return;
    if (!next.can_swap) mapView = 'building';
    const mapChanged = !mapState || next.map_id !== mapState.map_id || next.map !== mapState.map || next.view !== mapState.view;
    const roomChanged = !mapState || !mapState.here || !next.here || mapState.here.room_id !== next.here.room_id;
    mapState = next;
    fullmapStamp = next.stamp || stamp || '';
    mapBusy = !!next.running;
    syncMapSwap();
    if (fullmapstatus) fullmapstatus.textContent = mapState.map || '';
    if (mapChanged && fullmapimg) {
      showFullMapImage();
    } else {
      drawMapMarks();
    }
    if (roomChanged) {
      fillMapHunts(mapState.hunts || []);
      if (mapHunt && !(mapState.hunts || []).includes(mapHunt)) mapHunt = '';
      if (mapPick && !(mapState.rooms || []).some((room) => room.room_id === mapPick.room_id)) {
        mapPick = null;
        mapPathOk = false;
      }
      if (mapPick && (mapMode === 'speedwalk' || mapMode === 'hunt')) loadMapPath();
      else if (!mapPick) mapNote(mapState.here && mapState.here.name ? ('Here: ' + mapState.here.name) : 'Map loaded.');
    }
    refreshMapGo();
  } catch (err) {}
}
function closeFullMap() {
  if (fullmap) fullmap.classList.remove('open');
  mapPick = null;
  mapHunt = '';
  mapPathOk = false;
  mapBusy = false;
  mapView = 'building';
  fullmapStamp = '';
  syncMapSwap();
}
if (citymapOpen) {
  citymapOpen.addEventListener('click', (event) => {
    event.preventDefault();
    openFullMap();
  });
}
document.querySelectorAll('#fullmapbar button[data-mode]').forEach((btn) => {
  btn.addEventListener('click', () => setMapMode(btn.dataset.mode));
});
if (fullmapswap) {
  fullmapswap.addEventListener('click', () => { swapFullMap(); });
}
const fullmapview = document.getElementById('fullmapview');
const MAP_DRAG_PX = 10;
let mapPan = null;
let mapDragged = false;
let mapIgnoreClick = false;
function pickMapPoint(clientX, clientY) {
  if (!fullmapimg) return;
  const rect = fullmapimg.getBoundingClientRect();
  if (clientX < rect.left || clientX > rect.right || clientY < rect.top || clientY > rect.bottom) return;
  const scaleX = (fullmapimg.naturalWidth || rect.width) / rect.width;
  const scaleY = (fullmapimg.naturalHeight || rect.height) / rect.height;
  const x = Math.round((clientX - rect.left) * scaleX);
  const y = Math.round((clientY - rect.top) * scaleY);
  pickRoom(nearestMapRoom(x, y));
}
function onMapPanMove(event) {
  if (!mapPan || event.pointerId !== mapPan.id) return;
  const dx = event.clientX - mapPan.x;
  const dy = event.clientY - mapPan.y;
  if (!mapDragged) {
    if (Math.abs(dx) <= MAP_DRAG_PX && Math.abs(dy) <= MAP_DRAG_PX) return;
    mapDragged = true;
    fullmapview.classList.add('dragging');
    try { fullmapview.setPointerCapture(mapPan.id); } catch (err) {}
  }
  fullmapview.scrollLeft = mapPan.left - dx;
  fullmapview.scrollTop = mapPan.top - dy;
}
function endMapPan(event) {
  if (!mapPan || (event && event.pointerId !== mapPan.id)) return;
  const dragged = mapDragged;
  mapPan = null;
  fullmapview.classList.remove('dragging');
  if (event) {
    try { fullmapview.releasePointerCapture(event.pointerId); } catch (err) {}
  }
  window.removeEventListener('pointermove', onMapPanMove);
  window.removeEventListener('pointerup', endMapPan);
  window.removeEventListener('pointercancel', endMapPan);
  mapIgnoreClick = true;
  if (!dragged && event && event.type === 'pointerup') pickMapPoint(event.clientX, event.clientY);
  setTimeout(() => { mapDragged = false; mapIgnoreClick = false; }, 0);
}
if (fullmapview) {
  fullmapview.addEventListener('pointerdown', (event) => {
    if (event.button !== 0) return;
    mapDragged = false;
    mapIgnoreClick = false;
    mapPan = {id: event.pointerId, x: event.clientX, y: event.clientY, left: fullmapview.scrollLeft, top: fullmapview.scrollTop};
    window.addEventListener('pointermove', onMapPanMove);
    window.addEventListener('pointerup', endMapPan);
    window.addEventListener('pointercancel', endMapPan);
  });
  fullmapview.addEventListener('click', (event) => {
    if (mapIgnoreClick || mapDragged) {
      mapDragged = false;
      mapIgnoreClick = false;
      return;
    }
    pickMapPoint(event.clientX, event.clientY);
  });
}
if (fullmapgo) {
  fullmapgo.addEventListener('click', async () => {
    if (fullmapgo.disabled) return;
    mapBusy = true;
    refreshMapGo();
    mapNote('Starting ' + mapMode + '.');
    try {
      const res = await fetch('/fullmap/go', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          mode: mapMode,
          room_id: mapPick ? mapPick.room_id : '',
          hunt: mapHunt,
          items: fullmapitems ? fullmapitems.value : ''
        })
      });
      const msg = await res.json();
      mapNote(msg.message || 'Started.');
      mapBusy = !!msg.running;
      if (msg.ok) {
        closeFullMap();
        return;
      }
    } catch (err) {
      mapBusy = false;
      mapNote('Go failed.');
    }
    refreshMapGo();
  });
}
if (fullmapitems) {
  fullmapitems.addEventListener('input', () => { refreshMapGo(); });
}
if (fullmapcancel) {
  fullmapcancel.addEventListener('click', async () => {
    try {
      await fetch('/fullmap/cancel', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: '{}'});
    } catch (err) {}
    mapBusy = false;
    closeFullMap();
    syncMapBusy();
  });
}
const stepcancel = document.getElementById('stepcancel');
if (stepcancel) {
  stepcancel.addEventListener('click', async () => {
    try {
      await fetch('/fullmap/cancel', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: '{}'});
    } catch (err) {}
    mapBusy = false;
    setStepBar('');
    placeMapBars();
    refreshMapGo();
    syncMapBusy();
  });
}
startMapFlash();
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


SCORE_HP = re.compile(
    r"You have (\d+) \((\d+)\) hit points,\s*(\d+) \((\d+)\) guild points"
)
SCORE_XP = re.compile(r"Your current experience is (\d+)")
BURDEN = re.compile(r"You are [^\n()]{0,40}burdened \((\d+)%\)", re.I)


def _vitals_source(text: str) -> str:
    """Suffix that still contains the latest HP prompt or score line."""
    if len(text) <= 40000:
        return text
    pos = len(text)
    span = 40000
    while pos > 0:
        start = max(0, pos - span)
        chunk = text[start:]
        low = chunk.lower()
        if "hp:" in low or "hit points" in low:
            return chunk
        if start == 0:
            return text
        pos = start
        span = min(span * 2, 320000)
    return text


def burden_percent(text: str) -> int | None:
    """Latest burden percentage from inventory, score, or a burden line."""
    if not text:
        return None
    pos = len(text)
    span = 40000
    while pos > 0:
        start = max(0, pos - span)
        chunk = ANSI.sub("", text[start:].replace("\r", ""))
        found = None
        for match in BURDEN.finditer(chunk):
            found = match
        if found:
            return int(found.group(1))
        inv = latest_inventory_reply(text[start:] if start else text)
        inv_found = BURDEN.search(inv or "")
        if inv_found:
            return int(inv_found.group(1))
        if start == 0:
            return None
        pos = start
        span = min(span * 2, 320000)
    return None


def fight_summary(text: str) -> dict:
    """Latest HP, GP, and XP from a prompt line or score, including outside combat."""
    plain = ANSI.sub("", _vitals_source(text).replace("\r", ""))
    best = None
    hp = None
    for match in HP.finditer(plain):
        hp = match
    if hp:
        best = (
            hp.start(),
            int(hp.group(1)),
            int(hp.group(2)),
            int(hp.group(3)),
            int(hp.group(4)),
            int(hp.group(5)),
        )
    score = None
    for match in SCORE_HP.finditer(plain):
        score = match
    if score and (best is None or score.start() > best[0]):
        xp_match = SCORE_XP.search(plain, score.end())
        xp_value = int(xp_match.group(1)) if xp_match else (best[5] if best else 0)
        best = (
            score.start(),
            int(score.group(1)),
            int(score.group(2)),
            int(score.group(3)),
            int(score.group(4)),
            xp_value,
        )
    if best is None:
        return {
            "fight": "HP —  GP —  XP —",
            "tone": "ok",
            "hp_pct": None,
            "gp_pct": None,
            "xp": None,
            "hp": None,
            "hp_max": None,
            "gp": None,
            "gp_max": None,
        }
    _at, cur, full, gp, gpfull, xp = best
    line = f"HP {cur}/{full}  GP {gp}/{gpfull}  XP {xp}"
    pct = round(100 * cur / full) if full else 0
    gp_pct = round(100 * gp / gpfull) if gpfull else 0
    vitals = {
        "fight": line,
        "hp_pct": pct,
        "gp_pct": gp_pct,
        "xp": xp,
        "hp": cur,
        "hp_max": full,
        "gp": gp,
        "gp_max": gpfull,
    }
    if "You are dead" in plain[-1500:] or (full and pct <= 20):
        vitals["tone"] = "bad"
        return vitals
    vitals["tone"] = "ok"
    return vitals


MAP_GLYPHS = set("*$@&+#%|^-=/\\xX")
MAP_COLS = 12
VIEW_W = 13
VIEW_H = 11


ORPHAN_SGR = re.compile(r"(?<![A-Za-z0-9])(?:\d{1,3};)+\d{1,3}m")


def plain_text(line: str) -> str:
    # Strip colour escapes first. A lost escape can leave 39;49m behind, and
    # matching that tail before the escape is gone leaves 39; in the item name.
    text = ANSI.sub("", str(line or "")).replace("\r", "")
    return ORPHAN_SGR.sub("", text)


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
    if len(text) > 40000:
        text = text[-40000:]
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
    """Latest reply for these commands, scanning back only until the echo is found."""
    source = text or ""
    span = 80000
    while True:
        chunk = source[-span:] if len(source) > span else source
        if len(source) > len(chunk):
            cut = chunk.find("\n")
            if cut >= 0:
                chunk = chunk[cut + 1 :]
        lines = chunk.splitlines()
        for i in range(len(lines) - 1, -1, -1):
            plain = plain_text(lines[i]).strip()
            if not (plain.startswith(">> '") and plain.endswith("'")):
                continue
            if command_matches(plain[4:-1], commands, exact):
                return reply_body(lines, i, missing)
        if span >= len(source) or span >= 2000000:
            return missing
        span = min(len(source), span * 2)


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
        low = stripped.lower()
        nxt_low = nxt.lower()
        if "arriv" not in low and "leave" not in low and "arriv" not in nxt_low and "leave" not in nxt_low:
            if stripped:
                joined.append(stripped)
            i += 1
            continue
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


_last_street = ""


EXIT_WORDS = (
    "northeast", "northwest", "southeast", "southwest",
    "north", "south", "east", "west", "up", "down",
    "backward", "in", "out",
)


_recent_plain = {"key": None, "plain": ""}


def recent_plain(text: str) -> str:
    """Plain text from the latest room onward, reused while the console is unchanged."""
    key = (len(text), text[-80:] if text else "")
    if _recent_plain["key"] != key:
        _recent_plain["plain"] = hunt_loop.plain(recent_text(text))
        _recent_plain["key"] = key
    return _recent_plain["plain"]


def current_exits(text: str) -> list[str]:
    """Printed exits of the latest room, in compass order."""
    plain = recent_plain(text)
    at = plain.lower().rfind("obvious exit")
    if at < 0:
        return []
    tail = plain[at:]
    sentence_end = tail.find(".")
    if sentence_end >= 0:
        line = " ".join(tail[:sentence_end].split()).lower()
    else:
        line = " ".join(tail.splitlines()[:3]).lower()
        line = line.split(">")[0]
    found = []
    for word in EXIT_WORDS:
        if re.search(rf"\b{word}\b", line):
            found.append(word)
    return found


def cheap_street(text: str) -> str:
    """Street name from the latest room text, without a map locate."""
    global _last_street
    import room_map

    block = daftjunk_minimap.room_block(text)
    if not block:
        return _last_street
    room = room_map.room_from_block(block)
    if room and room.get("street_name"):
        _last_street = room["street_name"]
    return _last_street


def current_street(text: str) -> str:
    """Street name for the latest room. Keep the last name if this tail has no room."""
    global _last_street
    import room_map

    # An alias prints several rooms after one echo. The first exit in that
    # span is an earlier room, so the street must come from the latest block.
    block = daftjunk_minimap.room_block(text)
    if not block:
        return _last_street
    room = room_map.room_from_block(block)
    if room and room.get("street_name"):
        _last_street = room["street_name"]
        return _last_street
    name = (daftjunk_minimap.locate(text).get("name") or "").strip()
    if name:
        _last_street = name
    return _last_street


def recent_text(text: str, window: int = 40000) -> str:
    """Prefer the live tail. If combat hid the room, return the slice from that room."""
    if len(text) <= window:
        return text
    tail = text[-window:]
    if "obvious exit" in tail or "obvious exit" in hunt_loop.plain(tail).lower():
        return tail
    at = quow_map._exit_at(text)
    if at >= 0:
        return text[max(0, at - 6000) :]
    # A colour code can split the phrase. Search back only far enough to find the room.
    span = window
    limit = min(len(text), 2000000)
    while span < limit:
        span = min(limit, span * 2)
        chunk = text[-span:]
        if "obvious exit" in hunt_loop.plain(chunk).lower():
            return chunk
    return text[-limit:]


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


def fight_target_from(text: str) -> str:
    """Last fight target named after the current room, if the game named one."""
    target = ""
    for line in text.splitlines():
        match = re.search(
            r">> '(?:consider|clubiai|iai|kill|fight)\s+([^']+?)(?:\s+with\s+[^']*)?'",
            line,
            re.I,
        )
        if match:
            words = match.group(1).strip().split()
            if words:
                target = words[-1]
    return target


def room_people(text: str) -> list[str]:
    """Living people in the latest room, updated by later arrivals, leaves, and kills."""
    plain = recent_plain(text)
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
        # A leave can shorten the listed name, as in "The blood bay horse
        # leaves south" after "LostHorse the blood bay horse" arrived.
        for shown in order:
            key = shown.lower()
            if not counts.get(key):
                continue
            if key.endswith(" " + low) or low.endswith(" " + key):
                counts[key] -= 1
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

    def remove_named(name: str) -> None:
        """Remove a listed person by full name or by the fight id word."""
        cleaned = keep_person(name) or name.strip()
        if not cleaned:
            return
        remove(cleaned)
        want = cleaned.lower()
        for shown in list(order):
            if counts.get(shown.lower(), 0) <= 0:
                continue
            words = shown.lower().split()
            if want == shown.lower() or (words and words[-1] == want):
                remove(shown)
                return

    for name in hunt_loop.beings(room):
        add(name)
    for stripped in event_lines(plain[at:].splitlines()[1:]):
        low = stripped.lower()
        if not any(
            token in low
            for token in (
                "arriv",
                "appears",
                "rushes in",
                "heads in",
                "gallops in",
                "rides in",
                "walks in",
                "wanders in",
                "hobbles in",
                "trots in",
                "runs in",
                "you kill",
                " is dead",
                "death blow",
                "corpse of",
                "cannot find",
                "leave",
            )
        ):
            continue
        # A called horse enters as "gallops in from", not "arrives from".
        # A door can also print "slams open as <name> gallops in".
        arrived = re.search(
            r"\bas\s+(.+?)\s+gallops in\b",
            stripped,
            re.I,
        ) or re.match(
            r"^(.+?)\s+(?:arrives? from|appears from|rushes in(?!to)|heads in|"
            r"gallops in|rides in|walks in|wanders in|hobbles in|trots in|runs in)\b",
            stripped,
            re.I,
        )
        if arrived:
            for name in person_names(arrived.group(1)):
                add(name)
            continue
        killed = re.match(r"^You kill (?:the |a |an )?(.+?)\.?$", stripped, re.I)
        if killed:
            remove(killed.group(1))
            continue
        blow = re.search(
            r"\bdeals the death blow to (?:the |a |an )?(.+?)\.?$",
            stripped,
            re.I,
        )
        if blow:
            remove_named(blow.group(1))
            continue
        dead = re.match(r"^(?:The |A |An )?(.+?) is dead\.?$", stripped, re.I)
        if dead:
            remove(dead.group(1))
            continue
        corpse = re.search(r"\bcorpse of (?:a |an |the )?(.+?)(?:\.|$)", stripped, re.I)
        if corpse:
            remove(corpse.group(1))
            continue
        missing = re.search(
            r'cannot find any living thing matching "([^"]+)"',
            stripped,
            re.I,
        )
        if missing:
            remove_named(missing.group(1))
            continue
        if re.match(rf"^Someone leaves?\s+{_LEAVE_DIR}\b", stripped, re.I):
            living = [name for name in order if counts.get(name.lower(), 0) > 0]
            if len(living) == 1:
                remove(living[0])
            else:
                target = fight_target_from(plain[at:])
                if target:
                    remove_named(target)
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
    shown.sort(key=str.lower)
    return shown


CONTAINERS = (
    ("Purse", ("look purse", "l purse", "look in purse"), "Your purse contains"),
    ("Backpack", ("look bp", "l bp", "lbp", "look large backpack", "look in large backpack"), "This is a large canvas backpack"),
    ("Pouch", ("look pouch", "look in pouch", "l po", "lpo"), "It is a durable simple brown leather shoulder pouch"),
    ("Satchel", ("l sa", "lsa", "look sa", "look black silk backpack", "look in black silk backpack"), "This backpack is made of hard silk"),
    ("Waterskin", ("look waterskin", "look waterbottle"), "Camel skin has been scraped clean"),
    ("Scabbards", ("look scabbards", "l scabbards"), "A long, curved scabbard"),
    ("Saddlebags", ("check dobin saddlebags", "mnt", "ldo"), "This simple but appealing pair of saddlebags"),
)


def output_line(line: str) -> str:
    plain = plain_text(line).rstrip()
    if plain.startswith(">") and not plain.startswith(">>"):
        plain = plain[1:]
        if plain.startswith(" "):
            plain = plain[1:]
    return plain.rstrip()


def container_result(
    lines: list[str],
    start: int,
    signature: str,
    signatures: tuple[str, ...] | None = None,
) -> tuple[str, bool]:
    """Return the result of one container look and whether that look has finished.

    A command that the game queues prints "Queued command: ..." and its
    description can arrive after a later command echo and prompt.
    """
    signatures = signatures or tuple(item[2] for item in CONTAINERS if item[2])
    body = []
    found_signature = False
    failure = ""
    ended = False
    skipping_action = False
    if not signature:
        for line in lines[start + 1 :]:
            raw = plain_text(line).strip()
            plain = output_line(line)
            stripped = plain.strip()
            if raw in (">> ''", '>> ""'):
                continue
            if raw.startswith(">> "):
                if found_signature:
                    break
                continue
            if raw.startswith(">") and not raw.startswith(">>"):
                rest = raw[1:].strip()
                if not rest:
                    if found_signature:
                        break
                    continue
                plain = rest
                stripped = rest
            if not stripped or stripped.startswith("Queued command:"):
                continue
            if stripped.lower().startswith("look from ") or "return to continue" in stripped.lower():
                continue
            if stripped.startswith("Cannot find") or "no match" in stripped.lower():
                return stripped, True
            found_signature = True
            body.append(plain)
        text = "\n".join(body).strip()
        return text, bool(text)
    for line in lines[start + 1:]:
        raw = plain_text(line).strip()
        plain = output_line(line)
        stripped = plain.strip()
        if raw in (">> ''", '>> ""'):
            continue
        if raw.startswith(">> "):
            if found_signature:
                ended = True
                break
            continue
        if raw.startswith(">") and not raw.startswith(">>"):
            rest = raw[1:].strip()
            if not rest:
                if found_signature:
                    ended = True
                    break
                continue
            # A queued look often prints on the prompt line.
            plain = rest
            stripped = rest
        if not stripped:
            continue
        if stripped.startswith("Queued command:"):
            continue
        if stripped.lower().startswith("look from ") or "return to continue" in stripped.lower():
            continue
        if stripped.lower() == "what?":
            continue
        low = stripped.lower()
        if skipping_action:
            if stripped.endswith("."):
                skipping_action = False
            continue
        if low.startswith("you open ") or low.startswith("you close "):
            skipping_action = not stripped.endswith(".")
            continue
        if not found_signature:
            if stripped.startswith(signature):
                found_signature = True
                body.append(plain)
                continue
            if signature.startswith("A long, curved") and (
                stripped.startswith("This loop") or body
            ):
                if stripped.startswith("This loop") or body:
                    body.append(plain)
                    continue
            if stripped.startswith("Cannot find") or "no match" in stripped.lower():
                failure = stripped
                break
            continue
        if any(stripped.startswith(other) for other in signatures if other != signature):
            ended = True
            break
        if signature.startswith("Camel skin") and stripped.startswith("This loop"):
            ended = True
            break
        if stripped.startswith("LPmud version") or stripped.startswith("Your choice:"):
            ended = True
            break
        if stripped.startswith("(One)") or stripped.startswith("(one)"):
            ended = True
            break
        if stripped.startswith("You cannot see"):
            body.append(plain)
            continue
        if stripped.startswith("You ") and "condition" not in stripped:
            ended = True
            break
        body.append(plain)
        if signature.startswith("This simple but appealing") and re.search(r"^It is in .+ condition\.$", stripped):
            ended = True
            break
    if found_signature:
        text = "\n".join(body).strip()
        last = body[-1].strip() if body else ""
        finished_line = last in (
            "It is open.",
            "It is closed.",
        ) or bool(re.search(r"^It is in .+ condition\.$", last))
        has_condition = "condition" in text
        if signature.startswith("Your purse contains"):
            return text, bool(text) and (ended or text.rstrip().endswith("."))
        return text, has_condition and (ended or finished_line)
    if failure:
        return failure, True
    return "", False


COMBINED_LOOKS = ("l containers", "look containers", "lc", "lcnt", "l cnt", "look cnt")


def container_listing(lines: list[str], specs: tuple | None = None) -> tuple[str, bool]:
    """Latest listing of every carried container, and whether all looks finished."""
    specs = specs or CONTAINERS
    signatures = tuple(item[2] for item in specs if item[2])
    latest = {}
    combined_at = None
    for i in range(len(lines) - 1, -1, -1):
        if combined_at is not None and len(latest) == len(specs):
            break
        if ">>" not in lines[i]:
            continue
        plain = plain_text(lines[i]).strip()
        if plain.startswith(">> '") and plain.endswith("'"):
            cmd = plain[4:-1]
        elif plain.startswith('>> "') and plain.endswith('"'):
            cmd = plain[4:-1]
        else:
            continue
        if combined_at is None and command_matches(cmd, COMBINED_LOOKS):
            combined_at = i
            # Scanning backward, every newer container look is already recorded.
            break
        for label, commands, signature in specs:
            if label not in latest and command_matches(cmd, commands):
                latest[label] = i
        if len(latest) == len(specs):
            break
    sections = []
    ready = True
    for label, commands, signature in specs:
        start = latest.get(label)
        if combined_at is not None and (start is None or combined_at > start):
            start = combined_at
        if start is None:
            if label not in ("Purse", "Saddlebags") and known_container(label):
                ready = False
            continue
        body, done = container_result(lines, start, signature, signatures)
        if label == "Purse" and not str(body).lower().startswith("your purse contains"):
            continue
        if not done:
            ready = False
        if body:
            sections.append(label + ":\n" + body)
    return ("\n\n".join(sections) if sections else "No containers seen yet."), ready


def label_container_text(text: str, specs: tuple | None = None) -> str:
    """Put each container name above its look."""
    specs = specs or CONTAINERS
    if not text or text.startswith("No containers"):
        return text
    if text.startswith("Purse:") or text.startswith("Backpack:") or "\nBackpack:" in text or "\nPurse:" in text:
        return text
    sections = []
    label = ""
    body = []
    for line in text.splitlines():
        found = ""
        stripped = line.strip()
        for name, _commands, signature in specs:
            if signature and stripped.startswith(signature):
                found = name
                break
        if found:
            if label:
                sections.append(label + ":\n" + "\n".join(body).strip())
            label = found
            body = [line]
            continue
        if label:
            body.append(line)
    if label:
        sections.append(label + ":\n" + "\n".join(body).strip())
    return "\n\n".join(sections) if sections else text


def container_listing_text(text: str) -> tuple[str, bool]:
    """Latest container looks, scanning back only to those looks."""
    specs = container_specs(text)
    starts = []
    for _label, commands, _signature in specs:
        at = latest_echo_at(text, commands)
        if at >= 0:
            starts.append(at)
    for command in COMBINED_LOOKS:
        at = latest_echo_at(text, (command,))
        if at >= 0:
            starts.append(at)
    if not starts:
        return "No containers seen yet.", False
    # A look older than the last stats is already stored. Starting there keeps
    # the scan off the rest of a 60 MB console.
    stats_at = latest_echo_at(text, ("stats",))
    start = stats_at if stats_at >= 0 else min(starts)
    cut = text.rfind("\n", 0, start)
    chunk = text[cut + 1 :] if cut >= 0 else text[start:]
    listing, ready = container_listing(chunk.splitlines(), specs)
    return attach_saddlebags(listing, text), ready


def latest_saddlebag_body(text: str) -> str:
    """Latest dressed-saddlebag look, even when it is older than stats."""
    signature = "This simple but appealing pair of saddlebags"
    markers = (
        ">> 'check dobin saddlebags'",
        '>> "check dobin saddlebags"',
        ">> 'mnt'",
        '>> "mnt"',
        ">> 'ldo'",
        '>> "ldo"',
        "Queued command: check dobin saddlebags",
        signature,
    )
    at = -1
    source = text or ""
    window = source[-250000:] if len(source) > 250000 else source
    base = len(source) - len(window)
    for marker in markers:
        found = window.rfind(marker)
        if found >= 0 and base + found > at:
            at = base + found
    if at < 0:
        return ""
    line_at = source.rfind("\n", 0, at)
    # container_result reads the look from the command line, so keep that echo.
    prev = source.rfind("\n", 0, line_at) if line_at >= 0 else -1
    start_at = 0 if prev < 0 else prev + 1
    # The look itself is short. A bounded window avoids splitting the whole console.
    chunk = source[start_at : start_at + 8000]
    lines = chunk.splitlines()
    if not lines:
        return ""
    body, _done = container_result(lines, 0, signature)
    return body


def attach_saddlebags(listing: str, text: str) -> str:
    """Keep the latest saddlebag look on the container listing."""
    if "saddlebags" not in pack_order(text):
        return listing
    if "Saddlebags:" in (listing or ""):
        return listing
    body = latest_saddlebag_body(text)
    if not body:
        return listing
    if not listing or listing.startswith("No containers"):
        return "Saddlebags:\n" + body
    return listing.rstrip() + "\n\nSaddlebags:\n" + body


def container_texts(text: str) -> str:
    """Show the latest look at each carried container."""
    return container_listing_text(text)[0]


def _nickname_expansion(text: str, nick: str) -> str:
    """Latest expansion text for one nickname, including a wrapped change line."""
    source = text or ""
    expands = "nickname " + nick + " expands to "
    changed = "changed nickname " + nick + " from "
    added = "added nickname " + nick + " for "
    # Search backward in tails. Lowercasing the whole console made every
    # container refresh wait on a multi-megabyte scan.
    span = 80000
    while True:
        region = source[-span:] if len(source) > span else source
        low = region.lower()
        hits = []
        for marker, kind in ((expands, "expands"), (changed, "changed"), (added, "added")):
            at = low.rfind(marker)
            if at >= 0:
                hits.append((at, kind, marker))
        if hits:
            at, kind, marker = max(hits, key=lambda item: item[0])
            line_at = region.rfind("\n", 0, at)
            chunk = region[0 if line_at < 0 else line_at + 1 :]
            plain = plain_text(chunk.splitlines()[0] if chunk else "").strip()
            joined = plain
            for nxt in chunk.splitlines()[1:]:
                piece = plain_text(nxt).strip()
                if not piece or piece.startswith(">>") or piece.startswith(">"):
                    break
                joined = joined + " " + piece
                if joined.rstrip().endswith("."):
                    break
            token = "expands to " if kind == "expands" else (" to " if kind == "changed" else " for ")
            cut = joined.lower().rfind(token)
            if cut < 0:
                cut = plain.lower().rfind(token)
                joined = plain
            if cut >= 0:
                return joined[cut + len(token):].strip().rstrip(".")
        if span >= len(source) or span >= 2000000:
            return ""
        span = min(len(source), span * 2)


_nickname_cache = {"size": -1, "names": None}


def containers_nickname(text: str) -> list[str]:
    """Latest containers nickname expansion, split on &."""
    size = len(text or "")
    cached = _nickname_cache["names"]
    if cached is not None and int(_nickname_cache["size"]) == size:
        return list(cached)
    found = _nickname_expansion(text, "containers") or _nickname_expansion(text, "cnt")
    if not found or found.lower() in ("containers", "cnt"):
        names = []
    else:
        names = []
        for part in found.split("&"):
            name = part.strip().lower()
            if name == "black silk backpack":
                name = "satchel"
            elif name == "large backpack":
                name = "backpack"
            if name:
                names.append(name)
    _nickname_cache["size"] = size
    _nickname_cache["names"] = names
    return list(names)


def pack_order(text: str) -> list[str]:
    """Purse and carried, then whatever the containers nickname currently lists."""
    names = containers_nickname(text)
    if not names:
        names = [label.lower() for label, _commands, _signature in CONTAINERS if label != "Purse"]
    order = ["purse", "carried"]
    for name in names:
        if name not in order:
            order.append(name)
    return order


def known_container(name: str) -> tuple | None:
    """Known look commands and signature for one container label."""
    key = (name or "").strip().lower()
    for item in CONTAINERS:
        if item[0].lower() == key:
            return item
    return None


def container_specs(text: str) -> tuple:
    """Purse plus each containers-nickname name, with look commands when known."""
    specs = []
    purse = known_container("purse")
    if purse:
        specs.append(purse)
    names = containers_nickname(text)
    if not names:
        names = [label.lower() for label, _commands, _signature in CONTAINERS if label != "Purse"]
    seen = {"purse"}
    for name in names:
        key = name.lower()
        if key in seen or key == "carried":
            continue
        seen.add(key)
        known = known_container(key)
        if known:
            specs.append(known)
            continue
        title = key[:1].upper() + key[1:]
        specs.append((title, ("look " + key, "look in " + key, "l " + key), ""))
    return tuple(specs)


def container_commands(text: str = "") -> tuple[str, ...]:
    """Combined looks plus the look commands for the current containers nickname."""
    commands = list(COMBINED_LOOKS)
    specs = container_specs(text) if text else CONTAINERS
    for _label, cmds, _signature in specs:
        for command in cmds:
            if command not in commands:
                commands.append(command)
    return tuple(commands)


CONTENTS_LINE = re.compile(
    r"^(It contains:|It is .+ full with|.+ contains:|.+ is .+ full with)",
    re.I,
)
CONTENTS_STOP = re.compile(
    r"^(It is open\.|It is closed\.|It is in .+ condition\.|You cannot see|It is about |It is completely full\.$|It is half full\.$|This is |It is a |Camel skin|A long, curved|This loop)",
    re.I,
)


CONDITION_SCALE = (
    "excellent",
    "very good",
    "good",
    "decent",
    "fairly good",
    "fairly poor",
    "poor",
    "really poor",
    "very poor",
    "atrocious",
    "complete wreck",
)
CONDITION_LINE = re.compile(r"^It is in (.+) condition\.$", re.I)
WRECK_LINE = re.compile(r"^It is a complete wreck\.$", re.I)
FULL_WITH = re.compile(
    r"^(?:It is|The .+ is) (.+?) with:?\s*(.*)$",
    re.I,
)
FULL_EXCEPT = re.compile(
    r"^(?:It is|The .+ is) (.+?) except for\s*(.*)$",
    re.I,
)
FULL_ONLY = re.compile(
    r"^It is ((?:almost completely |almost |completely |about |over )?(?:empty|full|.+ full))\.$",
    re.I,
)


def condition_rank(name: str) -> int:
    key = re.sub(r"^a\s+", "", (name or "").strip().lower())
    try:
        return CONDITION_SCALE.index(key)
    except ValueError:
        return -1


def condition_colour(name: str) -> str:
    rank = condition_rank(name)
    if rank < 0:
        return ""
    span = max(len(CONDITION_SCALE) - 1, 1)
    t = rank / span
    red = round(46 + (220 - 46) * t)
    green = round(204 + (40 - 204) * t)
    blue = round(64 + (40 - 64) * t)
    return f"#{red:02x}{green:02x}{blue:02x}"


COND_ITEM = re.compile(
    r"^(?:The|A|An)\s+(.+?)\s+\(\d+\)\s+is\s+(?:in\s+(.+?)\s+condition|a complete wreck)\.?$",
    re.I,
)
COND_ALL_COMMANDS = ("cond all", "condition all", "condition")


def parse_condition_listing(text: str) -> list[dict]:
    """Item conditions from a cond all listing, including wrapped lines."""
    found = []
    buf = ""
    for line in str(text or "").splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if buf:
            buf = buf + " " + stripped
            if re.search(r"(?:condition|wreck)\.?$", buf, re.I):
                stripped = buf
                buf = ""
            else:
                continue
        elif re.match(r"^(?:The|A|An)\s+", stripped, re.I) and not re.search(
            r"(?:condition|wreck)\.?$", stripped, re.I
        ):
            buf = stripped
            continue
        match = COND_ITEM.match(stripped)
        if not match:
            continue
        name = match.group(1).strip()
        state = "complete wreck" if match.group(2) is None else match.group(2).strip()
        colour = condition_colour(state)
        if not name or not colour:
            continue
        found.append({"name": name, "condition": state.lower(), "colour": colour})
    return found


def _inventory_name_key(name: str) -> str:
    return re.sub(r"^(?:a|an|the)\s+", "", (name or "").strip().lower())


def inventory_item_phrases(inv: str) -> list[str]:
    """Item phrases listed in the inventory wearing, holding, and purse lines."""
    phrases = []
    seen = set()
    for label, source in (("Holding", "carried"), ("Wearing", "wearing"), ("(under)", "under"), ("Carrying", "carried")):
        block = _inventory_section(inv, label)
        for item in split_vault_items(block):
            key = re.sub(r"\s+", " ", item).strip().lower()
            if not key or key in seen:
                continue
            seen.add(key)
            phrases.append((re.sub(r"\s+", " ", item).strip(), source))
    purse = purse_from_inventory(inv)
    body = re.sub(r"^Your purse contains\s*:?\s*", "", purse, flags=re.I).strip()
    if body and "only moths" not in body.lower():
        for item in split_vault_items(body):
            key = re.sub(r"\s+", " ", item).strip().lower()
            if not key or key in seen:
                continue
            seen.add(key)
            phrases.append((re.sub(r"\s+", " ", item).strip(), "purse"))
    phrases.sort(key=lambda row: len(row[0]), reverse=True)
    return phrases


def inventory_worn_text(inv: str) -> str:
    """Inventory panel text: worn gear only, without carried items or the purse."""
    text = str(inv or "")
    if not text or text.startswith("No "):
        return text
    kept = []
    mode = ""
    for line in text.splitlines():
        plain = line.strip()
        low = plain.lower()
        section = INV_SECTION.match(plain)
        if section:
            label = section.group(1).lower()
            mode = "carried" if label in ("holding", "carrying") else ""
            if mode:
                continue
            kept.append(line)
            continue
        if low.startswith("your purse"):
            mode = "purse"
            continue
        if mode == "carried":
            continue
        if mode == "purse":
            if plain.endswith("."):
                mode = ""
            continue
        kept.append(line)
    return "\n".join(kept).strip()


def format_inventory_html(inv: str, conditions: list | None) -> str:
    """Colour inventory items and make each listed item clickable."""
    text = inventory_worn_text(inv)
    if not text or text.startswith("No "):
        return escape(text)
    colours = {}
    for row in conditions or []:
        if not isinstance(row, dict):
            continue
        key = _inventory_name_key(str(row.get("name") or ""))
        colour = str(row.get("colour") or "")
        if key and colour and key not in colours:
            colours[key] = colour
    spans = []
    taken = [False] * len(text)
    for phrase, source in inventory_item_phrases(text):
        words = phrase.split()
        if not words:
            continue
        pattern = re.compile(r"\s+".join(re.escape(part) for part in words), re.I)
        for match in pattern.finditer(text):
            start, end = match.span()
            if any(taken[start:end]):
                continue
            for i in range(start, end):
                taken[i] = True
            colour = colours.get(_inventory_name_key(phrase), "")
            spans.append((start, end, phrase, colour, source))
            break
    spans.sort()
    out = []
    at = 0
    for start, end, phrase, colour, source in spans:
        out.append(escape(text[at:start]))
        style = f' style="color:{colour}"' if colour else ""
        get_name = escape(phrase).replace('"', "&quot;")
        out.append(
            f'<span class="invitem" draggable="true" data-get="{get_name}" data-from="{source}"{style}>{escape(text[start:end])}</span>'
        )
        at = end
    out.append(escape(text[at:]))
    return "".join(out)


def format_container_hover(text: str) -> tuple[str, dict]:
    """Colour-ready container text: drop condition lines and lift fullness to the name."""
    meta = {"condition": "", "colour": "", "fullness": ""}
    if not text or str(text).startswith("No "):
        return text, meta
    worst = -1
    fullness = ""
    out = []
    for line in str(text).splitlines():
        indent = line[: len(line) - len(line.lstrip())]
        stripped = line.strip()
        wreck = WRECK_LINE.match(stripped)
        cond = CONDITION_LINE.match(stripped)
        if wreck or cond:
            name = "complete wreck" if wreck else cond.group(1)
            rank = condition_rank(name)
            if rank > worst:
                worst = rank
                meta["condition"] = CONDITION_SCALE[rank]
                meta["colour"] = condition_colour(name)
            continue
        full_with = FULL_WITH.match(stripped)
        full_except = FULL_EXCEPT.match(stripped)
        full_only = FULL_ONLY.match(stripped)
        if full_with and "full" in full_with.group(1).lower():
            if not fullness:
                fullness = full_with.group(1).strip()
            rest = full_with.group(2).strip()
            if rest:
                out.append(indent + rest)
            continue
        if full_except and ("empty" in full_except.group(1).lower() or "full" in full_except.group(1).lower()):
            if not fullness:
                fullness = full_except.group(1).strip()
            rest = full_except.group(2).strip()
            if rest:
                out.append(indent + rest)
            continue
        if full_only:
            if not fullness:
                fullness = full_only.group(1).strip()
            continue
        if stripped.lower() == "it is open.":
            continue
        out.append(line.rstrip())
    meta["fullness"] = fullness
    return "\n".join(out).strip(), meta


VAULT_CONTENTS = re.compile(
    r"^(.*?\b(?:full with|held|contains:))\s*(.*)$",
    re.I,
)


def vault_fullness_from_line(stripped: str) -> tuple[str, str] | None:
    """Fullness phrase and leftover contents from one vault look line."""
    full_with = FULL_WITH.match(stripped)
    full_except = FULL_EXCEPT.match(stripped)
    full_only = FULL_ONLY.match(stripped)
    if full_with and "full" in full_with.group(1).lower():
        return full_with.group(1).strip(), full_with.group(2).strip()
    if full_except and ("empty" in full_except.group(1).lower() or "full" in full_except.group(1).lower()):
        return full_except.group(1).strip(), full_except.group(2).strip()
    if full_only:
        return full_only.group(1).strip(), ""
    return None


def format_vault_hover(text: str) -> str:
    """Indent vault contents under the storage description."""
    body, _meta = format_vault_look(text)
    return body


def format_vault_look(text: str) -> tuple[str, dict]:
    """Vault hover body with fullness lifted off the look line."""
    meta = {"fullness": "", "store": vault_store_name(text)}
    raw = str(text or "")
    if not raw or raw.startswith("No vault") or raw.startswith("No inventory"):
        return raw, meta
    titles = {title for _vault_id, title, _marks in VAULTS}
    out = []
    in_contents = False
    for line in raw.splitlines():
        stripped = line.strip()
        if stripped in titles or stripped.startswith("No inventory seen yet."):
            in_contents = False
            out.append(stripped)
            continue
        lifted = vault_fullness_from_line(stripped)
        if lifted:
            if not meta["fullness"]:
                meta["fullness"] = lifted[0]
            in_contents = True
            if lifted[1]:
                out.append("  " + lifted[1])
            continue
        match = VAULT_CONTENTS.match(stripped)
        if match:
            out.append(match.group(1))
            rest = match.group(2).strip()
            in_contents = True
            if rest:
                out.append("  " + rest)
            continue
        if in_contents and stripped:
            out.append("  " + stripped)
            continue
        in_contents = False
        out.append(line.rstrip())
    return wrap_vault_text(_reflow_vault_contents(out)), meta


def _reflow_vault_contents(lines: list[str]) -> str:
    """Join wrapped vault contents so they can be wrapped again to the hover width."""
    out = []
    buf = []

    def flush() -> None:
        if buf:
            out.append("  " + " ".join(part.strip() for part in buf))
            buf.clear()

    for line in lines:
        if line.startswith("  ") and line.strip():
            buf.append(line)
            continue
        flush()
        out.append(line)
    flush()
    return "\n".join(out).strip()


VAULT_STORE_NOUNS = (
    "strongbox",
    "drawer",
    "locker",
    "coffer",
    "chest",
    "niche",
    "cabinet",
    "crate",
    "safe",
    "hole",
)
VAULT_STORE_DEFAULT = {"nella": "drawer", "jonas": "hole", "genua": "locker"}


def vault_store_name(text: str) -> str:
    """Container noun named by a vault look, such as drawer or locker."""
    low = str(text or "").lower()
    for noun in VAULT_STORE_NOUNS:
        if re.search(r"\b" + noun + r"\b", low):
            return noun
    return ""


def split_vault_items(contents: str) -> list[str]:
    """Split a Discworld vault contents list into item phrases."""
    text = str(contents or "").strip().rstrip(".")
    if not text:
        return []
    text = re.sub(r"\s+and\s+", ", ", text)
    return [part.strip() for part in text.split(",") if part.strip()]


def vault_get_name(listed: str) -> str:
    """Item name for get, keeping quantities and dropping a leading article."""
    return re.sub(r"^(?:a|an|the)\s+", "", str(listed or "").strip(), flags=re.I)


def vault_contents_text(body: str) -> str:
    """Joined indented vault contents from a formatted look."""
    parts = []
    for line in str(body or "").splitlines():
        if line.startswith("  ") and line.strip():
            parts.append(line.strip())
    return " ".join(parts)


def format_vault_html(text: str, store: str = "") -> str:
    """Vault look with each contents item clickable."""
    raw = str(text or "")
    if not raw or raw.startswith("No "):
        return escape(raw)
    items = split_vault_items(vault_contents_text(raw))
    out = []
    for line in raw.splitlines():
        if line.startswith("  ") and line.strip():
            continue
        out.append(escape(line))
    if items:
        bits = []
        last = len(items) - 1
        for index, listed in enumerate(items):
            get_name = vault_get_name(listed)
            attrs = ' class="vaultitem" draggable="true" data-get="' + escape(get_name).replace('"', "&quot;") + '"'
            if store:
                attrs += ' data-from="' + escape(store).replace('"', "&quot;") + '"'
            bits.append("<span" + attrs + ">" + escape(listed) + "</span>")
            if index < last - 1:
                bits.append(", ")
            elif index == last - 1:
                bits.append(" and " if last else "")
        out.append('<span class="vaultcontents">' + "".join(bits) + ".</span>")
    return "\n".join(out)


CONTAINS_ITEM = re.compile(r"^(?:The\s+)?(.+?)\s+contains:\s*(.*)$", re.I)


def container_from_holder(holder: str, default: str) -> str:
    """Get-from name for a scabbard, belt loop, or the open container."""
    low = str(holder or "").lower()
    if "belt loop" in low:
        return "belt loop"
    if "scabbard" in low:
        return "scabbard"
    return default


def joined_contents(contents: str) -> str:
    """Keep one contents sentence, including a wrap that was closed too early."""
    text = " ".join(str(contents or "").split())
    text = re.sub(r"\.\s+(?=[A-Za-z0-9])", ", ", text)
    return text.strip().rstrip(".")


def container_item_html(contents: str, store: str) -> str:
    """Clickable container contents, one get target per listed item."""
    items = split_vault_items(joined_contents(contents))
    if not items:
        return escape(contents)
    bits = []
    last = len(items) - 1
    for index, listed in enumerate(items):
        get_name = vault_get_name(listed)
        attrs = ' class="packitem" draggable="true" data-get="' + escape(get_name).replace('"', "&quot;") + '"'
        if store:
            attrs += ' data-from="' + escape(store).replace('"', "&quot;") + '"'
        bits.append("<span" + attrs + ">" + escape(listed) + "</span>")
        if index < last - 1:
            bits.append(", ")
        elif index == last - 1:
            bits.append(" and " if last else "")
    ending = "." if str(contents).strip().endswith(".") else ""
    return '<span class="packcontents listed">' + "".join(bits) + ending + "</span>"


def format_container_html(text: str, store: str = "") -> str:
    """Colour container contents cyan and make each item clickable."""
    raw = str(text or "")
    if not raw or raw.startswith("No "):
        return escape(raw)
    lines = raw.splitlines()
    out = []
    index = 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        indented = line[:1] in (" ", "\t") and bool(stripped)
        contains = CONTAINS_ITEM.match(stripped)
        if not indented and not contains:
            out.append(escape(line))
            index += 1
            continue
        holder = store
        chunk = stripped
        if contains:
            holder = container_from_holder(contains.group(1), store)
            chunk = contains.group(2).strip()
        chunk = re.sub(r"^It contains:\s*", "", chunk, flags=re.I)
        index += 1
        while index < len(lines):
            nxt = lines[index]
            nxt_stripped = nxt.strip()
            if not nxt_stripped:
                break
            if CONTAINS_ITEM.match(nxt_stripped):
                break
            if nxt[:1] not in (" ", "\t") and not indented:
                break
            if nxt[:1] not in (" ", "\t"):
                break
            chunk = (chunk + " " + nxt_stripped).strip()
            index += 1
        if contains:
            out.append(escape(contains.group(0).split(":", 1)[0] + ":"))
        out.append(container_item_html(chunk, holder))
    return "\n".join(out)


def indent_container_body(text: str) -> str:
    """Indent container contents and their wrapped lines."""
    if not text or str(text).startswith("No "):
        return text
    out = []
    in_contents = False
    for line in str(text).splitlines():
        stripped = line.strip()
        if CONTENTS_LINE.match(stripped):
            in_contents = True
            out.append("  " + stripped)
            continue
        if in_contents and stripped and not CONTENTS_STOP.match(stripped):
            out.append("  " + stripped)
            continue
        in_contents = False
        out.append(line.rstrip())
    return "\n".join(out).strip()


def container_look_closed(body: str) -> bool:
    """True when a look could not see inside a closed container."""
    low = str(body or "").lower()
    return "cannot see inside" in low or bool(re.search(r"\bit is closed\.", low))


def keep_closed_container_contents(previous: str, incoming: str, specs: tuple | None = None) -> str:
    """Keep the last open contents when a later look finds that container closed."""
    specs = specs or CONTAINERS
    if not incoming or str(incoming).startswith("No containers"):
        return previous or incoming
    prev_parts = split_container_parts(previous or "", specs)
    new_parts = split_container_parts(incoming, specs)
    kept = []
    for name, _commands, _signature in specs:
        key = name.lower()
        new_body = str(new_parts.get(key, "") or "")
        old_body = str(prev_parts.get(key, "") or "")
        if (
            container_look_closed(new_body)
            and old_body
            and not old_body.startswith("No ")
            and not container_look_closed(old_body)
        ):
            body = old_body
        elif (
            key == "saddlebags"
            and old_body
            and not old_body.startswith("No ")
            and (not new_body or new_body.startswith("No "))
        ):
            body = old_body
        else:
            body = new_body or old_body
        kept.append(name + ":\n" + body)
    return "\n\n".join(kept)


INV_SECTION = re.compile(
    r"^(Holding|Wearing|\(under\)|Carrying)\s*:\s*(.*)$",
    re.I,
)
HAND_NOTE = re.compile(
    r"\s*(?:\((?:left|right) hand\)|in the (?:left|right) hand)\s*$",
    re.I,
)


def _inventory_section(inv: str, label: str) -> str:
    """One inventory section, including wrapped continuation lines."""
    lines = str(inv or "").splitlines()
    start = -1
    first = ""
    for index, line in enumerate(lines):
        plain = ANSI.sub("", line).strip()
        found = INV_SECTION.match(plain)
        if found and found.group(1).lower() == label.lower():
            start = index
            first = found.group(2).strip()
            break
    if start < 0:
        return ""
    chunk = [first] if first else []
    for line in lines[start + 1 :]:
        plain = ANSI.sub("", line).strip()
        if not plain or plain.startswith(">") or plain.startswith("You "):
            break
        if INV_SECTION.match(plain) or plain.lower().startswith("your purse"):
            break
        if not line.startswith(" ") and not line.startswith("\t") and chunk and chunk[-1].endswith("."):
            break
        chunk.append(plain)
    return " ".join(part for part in chunk if part).strip()


def carried_from_inventory(inv: str) -> str:
    """Holding and Carrying items from the latest inventory listing."""
    holding = _inventory_section(inv, "Holding")
    carrying = _inventory_section(inv, "Carrying")
    items = []
    for block in (holding, carrying):
        if not block:
            continue
        items.extend(split_vault_items(block))
    if not items:
        return "Nothing carried."
    return format_carried_items(items)


def format_carried_items(items: list[str]) -> str:
    """Carried panel text for the current hand items."""
    clean = [item for item in items if item and item.strip().rstrip(".").lower() != "nothing carried"]
    if not clean:
        return "Nothing carried."
    if len(clean) == 1:
        listed = clean[0]
    elif len(clean) == 2:
        listed = clean[0] + " and " + clean[1]
    else:
        listed = ", ".join(clean[:-1]) + " and " + clean[-1]
    if not listed.endswith("."):
        listed += "."
    return "  " + listed


def carried_item_list(body: str) -> list[str]:
    """Items currently in the carried panel, ignoring the empty label."""
    raw = " ".join(str(body or "").split()).strip()
    if not raw or raw.rstrip(".").lower() == "nothing carried":
        return []
    return [
        item for item in split_vault_items(raw)
        if item.strip().rstrip(".").lower() != "nothing carried"
    ]


def apply_carried_moves(text: str, carried: str) -> str:
    """Update carried from successful gets and puts after the latest inventory."""
    inv_at = latest_echo_at(text, INV_COMMANDS)
    lcnt_at = latest_echo_at(text, ("lcnt",))
    start = max(inv_at, lcnt_at)
    if start < 0:
        return carried
    items = carried_item_list(carried)
    tail = text[start:]
    matches = list(re.finditer(r"(?m)^>> '((?:get|put|retrieve|stash) [^']*)'\r?$|^>> \"((?:get|put|retrieve|stash) [^\"]*)\"\r?$", tail))
    for index, match in enumerate(matches):
        cmd = match.group(1) or match.group(2) or ""
        end = matches[index + 1].start() if index + 1 < len(matches) else len(tail)
        reply = tail[match.end():end].lower()
        if cmd.startswith("retrieve ") and "you retrieve" in reply and "cannot find" not in reply and "get kicked" not in reply:
            name = cmd[9:]
            if " from " in name:
                name = name.split(" from ", 1)[0]
            name = name.strip()
            if name and not hunt_loop.is_coin(name) and not any(item_matches(item, name) for item in items):
                items.append(name)
        elif cmd.startswith("stash ") and "you stash" in reply and "cannot find" not in reply and "get kicked" not in reply:
            name = cmd[6:]
            if " in " in name:
                name = name.split(" in ", 1)[0]
            name = name.strip()
            items = [item for item in items if not item_matches(item, name)]
        elif cmd.startswith("get ") and "you get" in reply and "cannot find" not in reply:
            name = cmd[4:]
            if " from " in name:
                name = name.split(" from ", 1)[0]
            name = name.strip()
            if name and not hunt_loop.is_coin(name) and not any(item_matches(item, name) for item in items):
                items.append(name)
        elif cmd.startswith("put ") and "you put" in reply and "cannot find" not in reply:
            name = cmd[4:]
            if " in " in name:
                name = name.split(" in ", 1)[0]
            name = name.strip()
            items = [item for item in items if not item_matches(item, name)]
    return format_carried_items(items)


def logged_item_moves(text: str, start: int) -> list[tuple[str, str, str]]:
    """Successful get/put moves after a console index, as (verb, name, store)."""
    # A missing look used to mean start 0, and the regex then scanned the whole
    # console. That held the map update for about twenty seconds, so the marker
    # stayed one room behind every move.
    if start < 0:
        return []
    if len(text) - start > 250000:
        start = len(text) - 250000
        cut = text.find("\n", start)
        if cut >= 0:
            start = cut + 1
    tail = text[start:]
    found = []
    matches = list(re.finditer(r"(?m)^>> '((?:get|put|retrieve|stash) [^']*)'\r?$|^>> \"((?:get|put|retrieve|stash) [^\"]*)\"\r?$", tail))
    next_echo = list(re.finditer(r"(?m)^>> ", tail))
    for index, match in enumerate(matches):
        cmd = match.group(1) or match.group(2) or ""
        end = len(tail)
        for echo in next_echo:
            if echo.start() > match.start():
                end = echo.start()
                break
        reply = tail[match.end():end].lower()
        if "cannot find" in reply or "no match" in reply or "get kicked" in reply:
            continue
        if cmd.startswith("retrieve ") and _reply_has_move(reply, "get") and " from " in cmd:
            name = cmd[9:].split(" from ", 1)[0]
            store = "saddlebags"
            verb = "get"
        elif cmd.startswith("stash ") and _reply_has_move(reply, "put") and " in " in cmd:
            name = cmd[6:].split(" in ", 1)[0]
            store = "saddlebags"
            verb = "put"
        elif cmd.startswith("get ") and _reply_has_move(reply, "get") and " from " in cmd:
            name, store = cmd[4:].rsplit(" from ", 1)
            verb = "get"
        elif cmd.startswith("put ") and _reply_has_move(reply, "put") and " in " in cmd:
            name, store = cmd[4:].rsplit(" in ", 1)
            verb = "put"
        else:
            continue
        name = name.strip()
        store = store.strip().lower()
        if not concrete_move_name(name) or " except " in store:
            continue
        found.append((verb, name, store))
    return found


_MOVE_SKIP_NAMES = {
    "money",
    "coins",
    "coin",
    "lcur",
    "casham",
    "fxmoney",
    "cashbp",
    "cashla",
    "cashep",
    "cashdj",
    "cashsl",
    "stg",
    "gtg",
    "cnt",
}


def concrete_move_name(name: str) -> bool:
    """False for coin filters and nicknames that are not one packed item."""
    low = " ".join(str(name or "").lower().split())
    if not low or low in _MOVE_SKIP_NAMES:
        return False
    if " except " in low or low.startswith("every ") or "&" in low:
        return False
    return True


def _reply_has_move(reply: str, verb: str) -> bool:
    """True when a reply line reports a successful get or put."""
    want = ("you get ", "you retrieve ") if verb == "get" else ("you put ", "you stash ")
    for line in str(reply or "").splitlines():
        low = plain_text(line).strip().lower()
        if low.startswith("> "):
            low = low[2:].strip()
        if low.startswith(want):
            return True
    return False


def move_store_key(store: str) -> str:
    """Panel key for a get/put container name."""
    low = (store or "").strip().lower()
    if low in ("scabbard", "scabbards", "belt loop"):
        return "scabbards"
    if low in ("bp", "backpack", "large backpack"):
        return "backpack"
    if low in ("sa", "satchel", "black silk backpack"):
        return "satchel"
    if low in ("po", "pouch"):
        return "pouch"
    return low


def apply_purse_moves(text: str, purse: str) -> str:
    """Update the purse from successful coin gets and puts after the latest inventory."""
    inv_at = latest_echo_at(text, INV_COMMANDS)
    lcnt_at = latest_echo_at(text, ("lcnt",))
    start = max(inv_at, lcnt_at)
    body = purse or "Your purse contains only moths."
    for verb, name, _store in logged_item_moves(text, start):
        if not name or not hunt_loop.is_coin(name):
            continue
        if verb == "get":
            body = edit_store_body(body, name, True)
        else:
            body = edit_store_body(body, name, False)
    flat = " ".join(str(body or "").split()).strip()
    if not flat or flat.lower() in ("your purse contains:", "your purse contains"):
        return "Your purse contains only moths."
    if "only moths" in flat.lower():
        return "Your purse contains only moths."
    coins = re.sub(r"^Your purse contains\s*:?\s*", "", flat, flags=re.I).strip()
    if not coins:
        return "Your purse contains only moths."
    if not coins.endswith("."):
        coins += "."
    return "Your purse contains:\n  " + coins


def apply_container_moves(text: str, parts: dict) -> dict:
    """Update container panels from successful gets and puts after the latest look."""
    start = max(
        latest_echo_at(text, container_commands(text)),
        latest_echo_at(text, ("stats",)),
    )
    updated = dict(parts)
    for verb, name, store in logged_item_moves(text, start):
        key = move_store_key(store)
        if key not in updated or not name:
            continue
        holder = "scabbard" if key == "scabbards" else key
        updated[key] = edit_store_body(str(updated.get(key) or ""), name, verb == "put", holder)
    return updated


def format_carried_html(text: str) -> str:
    """Draggable carried items, with hand notes kept in the label only."""
    raw = str(text or "").strip()
    if not raw or raw == "Nothing carried." or raw.startswith("No "):
        return escape(raw or "Nothing carried.")
    items = carried_item_list(raw)
    if not items:
        return escape("Nothing carried.")
    bits = []
    last = len(items) - 1
    for index, listed in enumerate(items):
        get_name = vault_get_name(HAND_NOTE.sub("", listed).strip())
        attrs = (
            ' class="packitem" draggable="true" data-get="'
            + escape(get_name).replace('"', "&quot;")
            + '" data-from="carried"'
        )
        bits.append("<span" + attrs + ">" + escape(listed) + "</span>")
        if index < last - 1:
            bits.append(", ")
        elif index == last - 1:
            bits.append(" and " if last else "")
    ending = "." if raw.endswith(".") else ""
    return '<span class="packcontents listed">' + "".join(bits) + ending + "</span>"


def purse_from_inventory(inv: str) -> str:
    """Purse contents from the inventory purse sentence, including wrapped lines."""
    lines = str(inv or "").splitlines()
    start = -1
    for index, line in enumerate(lines):
        if line.strip().lower().startswith("your purse contains"):
            start = index
            break
    if start < 0:
        return ""
    chunk = [lines[start].strip()]
    while not chunk[-1].endswith(".") and start + len(chunk) < len(lines):
        nxt = lines[start + len(chunk)].strip()
        if not nxt or nxt.startswith(">") or nxt.lower().startswith("you "):
            break
        chunk.append(nxt)
    text = " ".join(chunk).strip()
    if "only moths" in text.lower():
        return "Your purse contains only moths."
    body = re.sub(r"^Your purse contains\s*:?\s*", "", text, flags=re.I).strip()
    if not body:
        return text
    if not body.endswith("."):
        body += "."
    return "Your purse contains:\n  " + body


def split_container_parts(text: str, specs: tuple | None = None) -> dict:
    """Split a labelled container listing into one body per container."""
    specs = specs or CONTAINERS
    names = [label for label, _commands, _signature in specs]
    parts = {name.lower(): "No " + name.lower() + " seen yet." for name in names}
    if not text or str(text).startswith("No containers"):
        return parts
    labeled = label_container_text(str(text), specs)
    current = ""
    bodies = {name.lower(): [] for name in names}
    for line in labeled.splitlines():
        heading = line.strip()
        matched = ""
        for name in names:
            if heading == name + ":":
                matched = name.lower()
                break
        if matched:
            current = matched
            continue
        if current:
            bodies[current].append(line)
    for key, lines in bodies.items():
        body = "\n".join(lines).strip()
        if body:
            parts[key] = indent_container_body(body)
    return place_belt_loop(parts)


def extract_belt_loop(body: str) -> tuple[str, str]:
    """Split a container body into the kept text and any belt-loop look."""
    kept = []
    belt = []
    taking = False
    for line in str(body or "").splitlines():
        if line.strip().startswith("This loop"):
            taking = True
        if taking:
            belt.append(line)
        else:
            kept.append(line)
    return "\n".join(kept).strip(), "\n".join(belt).strip()


def place_belt_loop(parts: dict) -> dict:
    """Keep the belt loop with the scabbards, not the waterskin."""
    moved = ""
    for key, body in list(parts.items()):
        if key == "scabbards":
            continue
        kept, belt = extract_belt_loop(str(body or ""))
        if belt:
            parts[key] = kept or parts[key]
            if not moved:
                moved = belt
    scabbards = str(parts.get("scabbards") or "")
    if moved and "this loop" not in scabbards.lower():
        joined = (scabbards + "\n" + moved).strip()
        parts["scabbards"] = indent_container_body(joined)
    return parts


def empty_skill_trees() -> dict:
    trees = {}
    for name in SKILL_TREES:
        if name == "languages":
            trees[name] = "No languages seen yet."
        else:
            trees[name] = f"No {name} tree seen yet."
    return trees


def skill_block_start(line: str) -> bool:
    text = line.strip()
    return text.startswith("=======SKILLS=======") or text.startswith("========LANGUAGES")


def _skill_listing_line(line: str) -> bool:
    """True for a skills or languages listing row, including a paged continuation."""
    text = line.strip()
    if not text:
        return False
    if text.startswith("======="):
        return True
    return "...." in text or " spoken" in text.lower()


def skill_tree_key(tree: str) -> str:
    """Top-level name of one stored skills or languages block."""
    low_tree = tree.lower()
    if "========languages" in low_tree:
        return "languages"
    for line in tree.splitlines():
        low = line.strip().lower()
        if not low or low.startswith("======="):
            continue
        for name in SKILL_TREES:
            if name != "languages" and low.startswith(name):
                return name
        break
    return ""


def skill_trees(text: str) -> dict:
    """Show each top-level skill tree, and languages, separately."""
    trees = empty_skill_trees()
    source = text or ""
    tail = source[-250000:] if len(source) > 250000 else source
    if len(source) > len(tail):
        cut = tail.find("\n")
        if cut >= 0:
            tail = tail[cut + 1 :]
    trees["adventuring"] = last_reply(tail, ("skills ad", "skills adventuring"), trees["adventuring"], exact=True)
    trees["covert"] = last_reply(tail, ("skills co", "skills covert"), trees["covert"], exact=True)
    trees["crafts"] = last_reply(tail, ("skills cr", "skills crafts"), trees["crafts"], exact=True)
    trees["faith"] = last_reply(tail, ("skills fa", "skills faith"), trees["faith"], exact=True)
    trees["fighting"] = last_reply(tail, ("skills fi", "skills fighting"), trees["fighting"], exact=True)
    trees["magic"] = last_reply(tail, ("skills ma", "skills magic"), trees["magic"], exact=True)
    trees["people"] = last_reply(tail, ("skills pe", "skills people"), trees["people"], exact=True)
    trees["languages"] = last_reply(tail, ("languages", "language"), trees["languages"], exact=True)
    return trees


def echo_command(line: str) -> str:
    """Return the echoed command, or empty for a blank or a non-echo line."""
    plain = plain_text(line).strip()
    if plain.startswith(">> '") and plain.endswith("'") and len(plain) >= 5:
        return plain[4:-1]
    if plain.startswith('>> "') and plain.endswith('"') and len(plain) >= 5:
        return plain[4:-1]
    return ""


def command_echoes(lines: list[str]) -> list[tuple[int, str]]:
    found = []
    for i, line in enumerate(lines):
        cmd = echo_command(line)
        if cmd:
            found.append((i, cmd))
    return found


def reply_finished(lines: list[str], start: int) -> bool:
    for line in lines[start + 1 :]:
        plain = plain_text(line).strip()
        if not plain or plain in (">> ''", '>> ""'):
            continue
        if echo_command(line) or plain.startswith(">"):
            return True
    return False


def last_hover_sequence(lines: list[str]) -> tuple[int, int] | None:
    """Line span of the latest completed inv/containers/skills/score store."""
    recent: list[tuple[int, str]] = []
    need = len(HOVER_SEQ)
    for i in range(len(lines) - 1, -1, -1):
        cmd = echo_command(lines[i])
        if not cmd:
            continue
        recent.append((i, cmd))
        if len(recent) < need:
            continue
        window = tuple(item[1] for item in reversed(recent[:need]))
        if window == HOVER_SEQ:
            inv_at = recent[need - 1][0]
            score_at = recent[0][0]
            if reply_finished(lines, score_at):
                return inv_at, score_at
        recent.pop(0)
    return None


def stats_span(lines: list[str]) -> tuple[int, int] | None:
    """Line span of the latest completed stats alias, or None while it is still running."""
    start = -1
    for i in range(len(lines) - 1, -1, -1):
        if echo_command(lines[i]) == "stats":
            start = i
            break
    if start < 0:
        return None
    end = len(lines)
    score_at = -1
    for i in range(start + 1, len(lines)):
        cmd = echo_command(lines[i])
        if cmd:
            end = i
            break
        plain = output_line(lines[i]).strip().lower()
        if plain.startswith("you have ") and "hit points" in plain:
            score_at = i
    if score_at < 0:
        return None
    body = "\n".join(output_line(line) for line in lines[start + 1 : end]).lower()
    if "your current experience is" not in body:
        return None
    if "logged in" not in body:
        return None
    if "========languages" not in body:
        return None
    for marker in ("adventuring", "covert", "crafts", "faith", "fighting", "magic", "people"):
        if marker not in body:
            return None
    last_pager = max(body.rfind("return to continue"), body.rfind("skills from "))
    last_done = max(body.rfind("logged in"), body.rfind("========languages"))
    if last_pager > last_done:
        return None
    return start, end


def _stats_chunk(lines: list[str], start: int, end: int) -> list[str]:
    chunk = []
    for line in lines[start + 1 : end]:
        plain = output_line(line).rstrip()
        stripped = plain.strip()
        if not stripped or stripped.startswith("Queued command:") or stripped.startswith(">>"):
            continue
        if "return to continue" in stripped.lower() or stripped.lower().startswith("skills from "):
            continue
        if stripped.lower().startswith("look from "):
            continue
        if stripped.lower() == "what?":
            continue
        chunk.append(plain)
    return chunk


def stats_panel_break(line: str) -> bool:
    """True when a stats line starts inventory, a container look, score, or skills."""
    low = line.strip().lower()
    if skill_block_start(line):
        return True
    if low.startswith("you have ") and "hit points" in low:
        return True
    if low.startswith("you are ") and " by:" in low:
        return True
    return (
        low.startswith("this is a large canvas backpack")
        or low.startswith("it is a durable")
        or low.startswith("this backpack is made of hard silk")
        or low.startswith("camel skin has been scraped")
        or low.startswith("a long, curved scabbard")
        or low.startswith("this loop is made")
        or low.startswith("this simple but appealing pair of saddlebags")
    )


def _take_until(chunk: list[str], start: int, stop) -> tuple[str, int]:
    body = []
    i = start
    while i < len(chunk):
        if body and stop(chunk[i]):
            break
        body.append(chunk[i])
        i += 1
    return "\n".join(body).strip(), i


def panels_from_stats(lines: list[str], start: int, end: int) -> dict:
    """Hover panels taken only from one completed stats alias reply."""
    chunk = _stats_chunk(lines, start, end)
    inv = "No inventory seen yet."
    pack = "No containers seen yet."
    score = "No score seen yet."
    skills = empty_skill_trees()
    pack_ready = False
    inv_conditions = parse_condition_listing("\n".join(chunk))
    i = 0
    while i < len(chunk):
        low = chunk[i].strip().lower()
        if low.startswith("you are ") and " by:" in low and ("burdened" in low or "comfortable" in low):
            inv, i = _take_until(
                chunk,
                i,
                lambda line: stats_panel_break(line)
                or line.strip().lower().startswith("you open ")
                or bool(re.search(r"^the .+ \(\d+\) is in .+ condition\.$", line.strip(), re.I)),
            )
            continue
        if (
            low.startswith("this is a large canvas backpack")
            or low.startswith("it is a durable")
            or low.startswith("this backpack is made of hard silk")
            or low.startswith("camel skin has been scraped")
            or low.startswith("a long, curved scabbard")
        ):
            pack_lines = []
            skipping_action = False
            while i < len(chunk):
                here = chunk[i].strip()
                low_here = here.lower()
                if skill_block_start(here) or (
                    low_here.startswith("you have ") and "hit points" in low_here
                ):
                    break
                if skipping_action:
                    if here.endswith("."):
                        skipping_action = False
                    i += 1
                    continue
                # lcnt can close containers while a look pager is still open.
                if low_here.startswith("you close ") or low_here.startswith("you open "):
                    skipping_action = not here.endswith(".")
                    i += 1
                    continue
                if low_here == "what?":
                    i += 1
                    continue
                pack_lines.append(chunk[i])
                i += 1
            pack = label_container_text("\n".join(pack_lines).strip()) or pack
            pack_ready = "large canvas backpack" in pack.lower() and "belt loop" in pack.lower()
            continue
        if skill_block_start(chunk[i]):
            tree_lines = [chunk[i]]
            i += 1
            while i < len(chunk) and not skill_block_start(chunk[i]):
                here = chunk[i].strip().lower()
                if stats_panel_break(chunk[i]) and not (
                    here.startswith("you have ") and "hit points" in here
                ):
                    break
                if here.startswith("you have ") and "hit points" in here:
                    score_lines = []
                    while i < len(chunk) and not skill_block_start(chunk[i]):
                        score_here = chunk[i].strip().lower()
                        if score_here.startswith("=======") or _skill_listing_line(chunk[i]):
                            break
                        if stats_panel_break(chunk[i]) and not (
                            score_here.startswith("you have ") and "hit points" in score_here
                        ):
                            break
                        score_lines.append(chunk[i])
                        i += 1
                    if score == "No score seen yet.":
                        score = trim_score("\n".join(score_lines).strip()) or score
                    continue
                tree_lines.append(chunk[i])
                i += 1
            tree = "\n".join(tree_lines).strip()
            key = skill_tree_key(tree)
            if key:
                skills[key] = tree
            continue
        if low.startswith("you have ") and "hit points" in low:
            score_lines = []
            while i < len(chunk) and not skill_block_start(chunk[i]):
                if stats_panel_break(chunk[i]) and not (
                    chunk[i].strip().lower().startswith("you have ")
                    and "hit points" in chunk[i].strip().lower()
                ):
                    break
                score_lines.append(chunk[i])
                i += 1
            score = trim_score("\n".join(score_lines).strip()) or score
            continue
        i += 1
    return {
        "inv": inv or "No inventory seen yet.",
        "invConditions": inv_conditions,
        "skills": skills,
        "pack": pack or "No containers seen yet.",
        "packReady": pack_ready,
        "score": score or "No score seen yet.",
    }


def panels_from_sequence(lines: list[str], inv_at: int, score_at: int) -> dict:
    end = len(lines)
    for i in range(score_at + 1, len(lines)):
        if echo_command(lines[i]):
            end = i
            break
    echoes = {cmd: i for i, cmd in command_echoes(lines[inv_at:end])}
    pack, pack_ready = container_listing(lines[inv_at:end])
    return {
        "inv": reply_body(lines, inv_at, "No inventory seen yet."),
        "skills": {
            name: reply_body(
                lines,
                inv_at + echoes.get(command, 0),
                empty_skill_trees()[name],
            )
            for name, command in zip(SKILL_TREES, SKILL_COMMANDS)
        },
        "pack": pack,
        "packReady": pack_ready,
        "score": reply_body(lines, score_at, "No score seen yet."),
    }


def empty_hover_panels() -> dict:
    return {
        "inv": "No inventory seen yet.",
        "invConditions": [],
        "skills": empty_skill_trees(),
        "pack": "No containers seen yet.",
        "packReady": False,
        "score": "No score seen yet.",
    }


def load_hover_snap() -> dict | None:
    if not HOVER_SNAP.exists():
        return None
    try:
        data = json.loads(HOVER_SNAP.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict) or "inv" not in data or "skills" not in data:
        return None
    return data


def save_hover_snap(panels: dict, key: str) -> None:
    payload = dict(panels)
    payload["key"] = key
    HOVER_SNAP.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


INV_COMMANDS = ("inv", "inventory", "i")
SCORE_COMMANDS = ("score",)
CONTAINER_COMMANDS = COMBINED_LOOKS + tuple(
    command for _label, commands, _signature in CONTAINERS for command in commands
)


def added_has_command(added: str, commands: tuple[str, ...]) -> bool:
    for command in commands:
        if f">> '{command}'" in added or f'>> "{command}"' in added:
            return True
    return False


_ECHO_INDEX_LOCK = threading.Lock()
_ECHO_LINE = re.compile(r">> (?:'([^'\r\n]*)'|\"([^\"\r\n]*)\")")
_echo_index = {"size": 0, "at": {}}


def _refresh_echo_index(text: str) -> None:
    """Record command echoes, scanning only text added since the last call."""
    with _ECHO_INDEX_LOCK:
        size = int(_echo_index["size"])
        if len(text) < size:
            size = 0
            _echo_index["at"] = {}
        if len(text) == size:
            return
        # A command echo can be split across two reads. Rescan a short overlap.
        # The first pass only needs recent echoes. Scanning the whole console
        # held the hover store for most of a second.
        if size == 0 and len(text) > 400000:
            start = len(text) - 400000
            cut = text.find("\n", start)
            start = cut + 1 if cut >= 0 else start
        else:
            start = max(0, size - 120)
        chunk = text[start:]
        found = _echo_index["at"]
        for match in _ECHO_LINE.finditer(chunk):
            cmd = (match.group(1) if match.group(1) is not None else match.group(2) or "").strip()
            if cmd:
                found[cmd] = start + match.start()
                found[cmd.lower()] = start + match.start()
        _echo_index["size"] = len(text)


def latest_echo_at(text: str, commands: tuple[str, ...]) -> int:
    """Character index of the latest echo of one of these commands, or -1."""
    # One indexed scan replaces a full-log rfind for every container command.
    # Those rfinds took about five seconds when the last look was old.
    _refresh_echo_index(text)
    best = -1
    found = _echo_index["at"]
    for command in commands:
        at = found.get(command, -1)
        if at < 0:
            at = found.get(command.lower(), -1)
        if at > best:
            best = at
    return best


def finished_reply_after(text: str, echo_at: int) -> str:
    """Reply after one command echo, or empty while that reply is still open."""
    if echo_at < 0:
        return ""
    newline = text.find("\n", echo_at)
    if newline < 0:
        return ""
    rest = text[newline + 1 :]
    body = []
    finished = False
    for line in rest.splitlines():
        plain = plain_text(line).rstrip()
        stripped = plain.strip()
        if stripped in (">> ''", '>> ""'):
            continue
        # A pager blank is not the end of the reply. The next real command is.
        if echo_command(line) or stripped == ">":
            finished = True
            break
        # A queued reply often arrives on the prompt line: "> You are unburdened".
        if stripped.startswith("> "):
            plain = stripped[2:]
            stripped = plain.strip()
        if not stripped or stripped.startswith("Queued command:"):
            continue
        if stripped.lower().startswith("look from ") or "return to continue" in stripped.lower():
            continue
        body.append(plain)
    if not finished:
        return ""
    return "\n".join(body).strip()


def reply_is_open(text: str, echo_at: int) -> bool:
    """True while a command reply has not reached a prompt or a later command."""
    if echo_at < 0:
        return False
    newline = text.find("\n", echo_at)
    if newline < 0:
        return True
    rest = text[newline + 1 :]
    for line in rest.splitlines():
        stripped = plain_text(line).strip()
        if stripped in (">> ''", '>> ""'):
            continue
        if echo_command(line) or stripped == ">" or stripped.startswith("> "):
            return False
    return True


def inventory_after_echo(text: str, echo_at: int) -> str:
    """Inventory block that follows one command echo, including an alias step."""
    if echo_at < 0:
        return ""
    newline = text.find("\n", echo_at)
    if newline < 0:
        return ""
    chunk = []
    for line in text[newline + 1 :].splitlines():
        plain = plain_text(line).strip()
        if plain.startswith(">> ") and plain not in (">> ''", '>> ""'):
            break
        chunk.append(plain_text(line))
    return inventory_reply("\n".join(chunk))


def latest_inventory_reply(text: str) -> str:
    """Latest inventory from inv, i, inventory, or lcnt, once the purse line is in."""
    inv_at = latest_echo_at(text, INV_COMMANDS)
    lcnt_at = latest_echo_at(text, ("lcnt",))
    at = lcnt_at if lcnt_at > inv_at else inv_at
    if at < 0:
        return ""
    # Do not wait for a bare prompt. Room chatter often arrives as "> ...",
    # and an inventory with no Carrying line still has to refresh Carried.
    return inventory_after_echo(text, at)


def inventory_reply(reply: str) -> str:
    """Keep the inventory block and drop room chatter around it."""
    lines = reply.splitlines()
    start = -1
    for i, line in enumerate(lines):
        low = line.strip().lower()
        if low.startswith("you are ") and ("burdened" in low or "comfortable" in low or " by:" in low):
            start = i
            break
    if start < 0:
        return ""
    kept = []
    seen_purse = False
    for line in lines[start:]:
        low = line.strip().lower()
        if seen_purse:
            # Discworld wraps the purse sentence onto the next line, indented or not.
            if not low or low.startswith(">") or low.startswith("you "):
                break
            kept.append(line)
            if line.rstrip().endswith("."):
                break
            continue
        kept.append(line)
        if low.startswith("your purse"):
            seen_purse = True
            if line.rstrip().endswith(".") or "only moths" in low:
                break
    body = "\n".join(kept).strip()
    if "purse" not in body.lower():
        return ""
    return body


def trim_score(text: str) -> str:
    """Score ends on the line that says how many times the character has logged in."""
    if not text or str(text).startswith("No score"):
        return text
    lines = str(text).splitlines()
    start = 0
    for i, line in enumerate(lines):
        low = line.strip().lower()
        if low.startswith("you have ") and "hit points" in low:
            start = i
            break
    kept = []
    seen_logged = False
    for line in lines[start:]:
        kept.append(line.rstrip())
        low = line.lower()
        if seen_logged or "logged in" in low:
            seen_logged = True
            if "times" in low:
                break
    body = "\n".join(kept).strip()
    return body or text


def score_reply(reply: str) -> str:
    """Keep the score block and drop room chatter around it."""
    body = trim_score(reply)
    low = body.lower()
    if "you have " not in low or "hit points" not in low:
        return ""
    if "current experience" not in low or "logged in" not in low or "times" not in low:
        return ""
    return body


def overlay_seen_panels(text: str, panels: dict) -> dict:
    """Refresh saved inv, score, and container hovers from the latest finished replies."""
    updated = dict(panels)
    inv = latest_inventory_reply(text)
    if inv:
        updated["inv"] = inv
    stats_at = latest_echo_at(text, ("stats",))
    cond_at = latest_echo_at(text, COND_ALL_COMMANDS)
    if cond_at > stats_at:
        cond_reply = finished_reply_after(text, cond_at)
        parsed = parse_condition_listing(cond_reply)
        if parsed:
            updated["invConditions"] = parsed
    score_at = latest_echo_at(text, SCORE_COMMANDS)
    if score_at > stats_at:
        score = score_reply(finished_reply_after(text, score_at))
        if score:
            updated["score"] = score
    skills = dict(updated.get("skills") or empty_skill_trees())
    skill_changed = False
    for name, command in zip(SKILL_TREES, SKILL_COMMANDS):
        commands = ("languages", "language") if name == "languages" else (command,)
        skill_at = latest_echo_at(text, commands)
        if skill_at <= stats_at:
            continue
        reply = finished_reply_after(text, skill_at)
        if not reply:
            continue
        kept = []
        started = False
        for line in reply.splitlines():
            plain = line.strip()
            if not started:
                if skill_block_start(plain) or plain.lower().startswith("======="):
                    started = True
                else:
                    continue
            low = plain.lower()
            if "return to continue" in low or low.startswith("skills from "):
                continue
            kept.append(line)
        reply = "\n".join(kept).strip()
        if not reply:
            continue
        first = reply.splitlines()[0].strip() if reply.splitlines() else ""
        if not skill_block_start(first):
            continue
        if skill_tree_key(reply) != name:
            continue
        skills[name] = reply
        skill_changed = True
    if skill_changed:
        updated["skills"] = skills
    pack_at = latest_echo_at(text, container_commands(text))
    stats_pack_at = latest_echo_at(text, ("stats",))
    if pack_at > stats_pack_at and pack_at != _hover_snap.get("pack_at"):
        pack, ready = container_listing_text(text)
        if ready and pack and not pack.startswith("No containers"):
            updated["pack"] = keep_closed_container_contents(
                panels.get("pack", ""), pack, container_specs(text)
            )
            updated["packReady"] = ready
            _hover_snap["pack_at"] = pack_at
    if (
        updated.get("inv") != panels.get("inv")
        or updated.get("score") != panels.get("score")
        or updated.get("pack") != panels.get("pack")
        or bool(updated.get("packReady")) != bool(panels.get("packReady"))
        or updated.get("skills") != panels.get("skills")
        or updated.get("invConditions") != panels.get("invConditions")
    ):
        key = str(_hover_snap.get("key") or "seen")
        save_hover_snap(updated, key)
        with HOVER_LOCK:
            _hover_snap["panels"] = updated
    return updated


def stored_hover_panels(text: str) -> dict:
    """Saved hover panels. Score, inventory, and container looks refresh them."""
    size = len(text)
    with HOVER_LOCK:
        cached = _hover_snap["panels"]
        prev = int(_hover_snap["size"])
        pending = bool(_hover_snap.get("pending"))
        if cached is not None and prev == size:
            return dict(cached)
    added = text[prev:] if prev >= 0 and size >= prev else text
    new_stats = ">> 'stats'" in added or '>> "stats"' in added
    seen = (
        added_has_command(added, INV_COMMANDS)
        or added_has_command(added, SCORE_COMMANDS)
        or added_has_command(added, container_commands(text))
        or added_has_command(added, SKILL_COMMANDS)
        or added_has_command(added, ("language",))
        or added_has_command(added, COND_ALL_COMMANDS)
        or bool(_hover_snap.get("seen_pending"))
    )
    if cached is not None and not new_stats and not pending and not seen and prev >= 0:
        with HOVER_LOCK:
            _hover_snap["size"] = size
        return dict(cached)
    # Inventory, score, and container looks refresh from the latest reply.
    # They must not split the whole console just to look for an old stats block.
    if cached is not None and seen and not new_stats and not pending and prev >= 0:
        panels = overlay_seen_panels(text, dict(cached))
        with HOVER_LOCK:
            _hover_snap["size"] = size
            pack_at = latest_echo_at(text, container_commands(text))
            pack_pending = reply_is_open(text, pack_at)
            _hover_snap["seen_pending"] = pack_pending or any(
                reply_is_open(text, latest_echo_at(text, commands))
                for commands in (INV_COMMANDS, SCORE_COMMANDS, SKILL_COMMANDS)
            )
            _hover_snap["panels"] = panels
        return dict(panels)
    # A stats snapshot that is still open must not rescan the whole log on
    # every later fight or movement line. The map stamp waits on this view.
    if cached is not None and pending and not new_stats and not seen and prev >= 0:
        added_low = added.lower()
        if "your current experience" not in added_low and "========languages" not in added_low and ">> 'skills" not in added_low and '>> "skills' not in added_low:
            # Stats can finish on a later line than the score. Keep checking
            # until the alias span is complete.
            probe_at = max(text.rfind(">> 'stats'"), text.rfind('>> "stats"'))
            probe = text[probe_at:].splitlines() if probe_at >= 0 else []
            if stats_span(probe) is None:
                with HOVER_LOCK:
                    _hover_snap["size"] = size
                return dict(cached)
    stats_at = max(text.rfind(">> 'stats'"), text.rfind('>> "stats"'))
    lines = text[stats_at:].splitlines() if stats_at >= 0 else text[-250000:].splitlines()
    span = stats_span(lines)
    panels = None
    with HOVER_LOCK:
        _hover_snap["size"] = size
        if span is not None:
            start, end = span
            key = f"stats-all:{stats_at}:{start}:{lines[start][:40]}"
            if _hover_snap["key"] != key or _hover_snap["panels"] is None:
                previous = _hover_snap["panels"] or load_hover_snap() or {}
                panels = panels_from_stats(lines, start, end)
                panels["pack"] = keep_closed_container_contents(
                    previous.get("pack", ""),
                    panels.get("pack", ""),
                    container_specs(text),
                )
                _hover_snap["key"] = key
                _hover_snap["panels"] = panels
                save_hover_snap(panels, key)
            _hover_snap["complete"] = True
            _hover_snap["pending"] = False
            panels = dict(_hover_snap["panels"])
        else:
            latest_stats = any(echo_command(line) == "stats" for line in lines[-400:])
            _hover_snap["pending"] = latest_stats and span is None and new_stats or pending and span is None
            if new_stats:
                _hover_snap["pending"] = True
            if _hover_snap["panels"] is not None:
                _hover_snap["complete"] = True
                panels = dict(_hover_snap["panels"])
            else:
                loaded = load_hover_snap()
                if loaded is not None:
                    _hover_snap["key"] = loaded.get("key")
                    skills = empty_skill_trees()
                    loaded_skills = loaded.get("skills") or {}
                    if isinstance(loaded_skills, dict):
                        for name in SKILL_TREES:
                            if loaded_skills.get(name):
                                skills[name] = loaded_skills[name]
                    loaded_conditions = loaded.get("invConditions") or []
                    if not isinstance(loaded_conditions, list):
                        loaded_conditions = []
                    panels = {
                        "inv": loaded.get("inv", "No inventory seen yet."),
                        "invConditions": loaded_conditions,
                        "skills": skills,
                        "pack": loaded.get("pack", "No containers seen yet."),
                        "packReady": bool(loaded.get("packReady")),
                        "score": loaded.get("score", "No score seen yet."),
                    }
                    _hover_snap["panels"] = panels
                    _hover_snap["complete"] = True
                else:
                    panels = empty_hover_panels()
                    _hover_snap["panels"] = panels
    panels = overlay_seen_panels(text, panels or empty_hover_panels())
    with HOVER_LOCK:
        pack_at = latest_echo_at(text, container_commands(text))
        # An empty finished reply, or a container look older than stats, is not
        # still open. Treating those as pending rescanned the whole console on
        # every later chatter line.
        pack_pending = reply_is_open(text, pack_at)
        _hover_snap["seen_pending"] = pack_pending or any(
            reply_is_open(text, latest_echo_at(text, commands))
            for commands in (INV_COMMANDS, SCORE_COMMANDS, SKILL_COMMANDS)
        )
    return dict(panels)


def queue_hover_store() -> None:
    queue_command("stats")


def login_landed_after(text: str, start: int) -> int:
    at = text.find(">> 'Barleyfold'", start)
    if at < 0:
        return -1
    tail = text[at:]
    low = tail.lower()
    if "obvious exits" in low and "inventory regeneration complete" in low:
        return at
    return -1


def truncated_paged_skills(text: str, panels: dict) -> list[str]:
    """Skill commands whose stats listing paged and lost the last line."""
    at = max(text.rfind(">> 'stats'"), text.rfind('>> "stats"'))
    lines = (text[at:] if at >= 0 else text[-250000:]).splitlines()
    span = stats_span(lines)
    if span is None:
        return []
    start, end = span
    body = "\n".join(output_line(line) for line in lines[start + 1 : end]).lower()
    skills = panels.get("skills") or {}
    missing = []
    for name, command in zip(SKILL_TREES, SKILL_COMMANDS):
        tail = PAGE_TAIL.get(name)
        if not tail:
            continue
        if name not in body or "skills from " not in body:
            continue
        stored = str(skills.get(name) or "").lower()
        if tail not in stored:
            missing.append(command)
    return missing


_hover_watch_size = -1


def hover_watch_loop() -> None:
    """Keep the stored hover snapshot current, and store again after a new login."""
    global _hover_watch_size
    while True:
        time.sleep(0.4)
        try:
            raw = console_text()
        except Exception:
            continue
        size = len(raw)
        # Splitting the whole console every tick was the idle CPU cost.
        if size == _hover_watch_size and not _login_watch["busy"]:
            continue
        _hover_watch_size = size
        panels = stored_hover_panels(raw)
        vault_panel_text(raw)
        tail = raw[-250000:]
        if len(raw) > len(tail):
            cut = tail.find("\n")
            if cut >= 0:
                tail = tail[cut + 1 :]
        lines = tail.splitlines()
        span = stats_span(lines)
        stats_at = max(raw.rfind(">> 'stats'"), raw.rfind('>> "stats"'))
        if span is not None and _skill_repair["stats"] != stats_at:
            missing = truncated_paged_skills(raw, panels)
            _skill_repair["stats"] = stats_at
            for command in missing:
                queue_command(command)
        start = _login_watch["from"]
        if start is None or _login_watch["busy"]:
            continue
        landed = login_landed_after(raw, int(start))
        if landed < 0 or _login_watch["seen"] == landed:
            continue
        _login_watch["busy"] = True
        try:
            deadline = time.time() + 8
            while time.time() < deadline:
                raw = console_text()
                stats_at = max(raw.rfind(">> 'stats'"), raw.rfind('>> "stats"'))
                tail = raw[stats_at:] if stats_at >= 0 else raw[-250000:]
                span = stats_span(tail.splitlines())
                if span is not None and stats_at >= landed:
                    stored_hover_panels(raw)
                    _login_watch["seen"] = landed
                    break
                time.sleep(0.4)
            else:
                raw = console_text()
                stats_at = max(raw.rfind(">> 'stats'"), raw.rfind('>> "stats"'))
                tail = raw[stats_at:] if stats_at >= 0 else raw[-250000:]
                span = stats_span(tail.splitlines())
                if span is None or stats_at < landed:
                    queue_hover_store()
                    wait_until = time.time() + 150
                    while time.time() < wait_until:
                        raw = console_text()
                        stats_at = max(raw.rfind(">> 'stats'"), raw.rfind('>> "stats"'))
                        tail = raw[stats_at:] if stats_at >= 0 else raw[-250000:]
                        span = stats_span(tail.splitlines())
                        if span is not None and stats_at >= landed:
                            stored_hover_panels(raw)
                            break
                        time.sleep(0.4)
                _login_watch["seen"] = landed
        finally:
            _login_watch["busy"] = False
            _login_watch["from"] = max(int(_login_watch["from"] or 0), landed + 1)


def start_hover_watch() -> None:
    raw = ""
    try:
        raw = console_text()
    except Exception:
        raw = ""
    _login_watch["from"] = len(raw)
    stored_hover_panels(raw)
    vault_panel_text(raw)
    threading.Thread(target=hover_watch_loop, daemon=True).start()


def panel_texts(text: str) -> dict:
    """Latest inv, skills, containers, and score, found in one backward scan."""
    source = text or ""
    tail = source[-250000:] if len(source) > 250000 else source
    if len(source) > len(tail):
        cut = tail.find("\n")
        if cut >= 0:
            tail = tail[cut + 1 :]
    lines = tail.splitlines()
    wanted = (
        ("inv", ("inv",), False, "No inventory seen yet."),
        ("adventuring", ("skills ad", "skills adventuring"), True, "No adventuring tree seen yet."),
        ("covert", ("skills co", "skills covert"), True, "No covert tree seen yet."),
        ("crafts", ("skills cr", "skills crafts"), True, "No crafts tree seen yet."),
        ("faith", ("skills fa", "skills faith"), True, "No faith tree seen yet."),
        ("fighting", ("skills fi", "skills fighting"), True, "No fighting tree seen yet."),
        ("magic", ("skills ma", "skills magic"), True, "No magic tree seen yet."),
        ("people", ("skills pe", "skills people"), True, "No people tree seen yet."),
        ("languages", ("languages", "language"), True, "No languages seen yet."),
        ("score", ("score",), False, "No score seen yet."),
        ("drawer", ("look in drawer", "look drawer", "l drawer"), False, "No drawer seen yet."),
    )
    found = {}
    for i in range(len(lines) - 1, -1, -1):
        if len(found) == len(wanted):
            break
        if ">>" not in lines[i]:
            continue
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
            name: found.get(name, empty_skill_trees()[name])
            for name in SKILL_TREES
        },
        "pack": pack,
        "packReady": pack_ready,
        "score": found.get("score", "No score seen yet."),
        "drawer": found.get("drawer", "No drawer seen yet."),
    }


STORAGE_LOOKS = (
    "look in drawer",
    "look drawer",
    "l drawer",
    "look in locker",
    "look locker",
    "l locker",
    "look in hole",
    "look hole",
    "l hole",
    "look in wardrobe",
    "look wardrobe",
    "l wardrobe",
    "look in niche",
    "look niche",
    "look in coffer",
    "look coffer",
    "look in strongbox",
    "look strongbox",
)
VAULTS = (
    ("nella", "Nella, Barbican Plaza, Ankh-Morpork", ("iron-lined", "large wooden drawer", "nella")),
    ("jonas", "Jonas, The Ridings, Ankh-Morpork", ("jonas", "the ridings")),
    ("genua", "Philip LeGrande locker, Genua", ("philip legrande", "steel locker", "safety deposit", "square stone")),
    ("ephebe", "Nostos, Ephebe", ("nostos", "strongroom", "octiron-lined")),
    ("bp", "Free Sitting Birds, Bes Pelargic", ("free sitting", "way of the dragon")),
    ("djb", "Thella, Djelibeybi", ("thella", "scarab walk")),
    ("oc", "Will, Ohulan Cutash", ("dock street",)),
)
GENUA_SEED = (
    "Last look in locker, 2026-12-19:\n"
    "The steel locker held a cutlass scabbard, one Ankh-Morpork half-dollar, "
    "3 Ankh-Morpork ten-pence, 5 Ankh-Morpork pence, one Agatean Empire rhinu, "
    "one Agatean Empire half-rhinu, one Agatean Empire quarter-rhinu, and "
    "12 Agatean Empire saveloy-rhinus."
)


def wrap_vault_text(text: str, width: int = 68) -> str:
    """Keep a long vault line inside the hover tip, preserving contents indent."""
    wrapped = []
    for line in text.splitlines():
        if len(line) <= width:
            wrapped.append(line)
            continue
        indent = line[: len(line) - len(line.lstrip())]
        current = indent
        for word in line.split():
            trial = indent + word if current == indent else current + " " + word
            if len(trial) <= width:
                current = trial
            else:
                if current != indent:
                    wrapped.append(current)
                current = indent + word
        if current != indent:
            wrapped.append(current)
    return "\n".join(wrapped)


def storage_look(cmd: str) -> bool:
    return cmd.lower() in STORAGE_LOOKS


def recent_context(lines: list[str], at: int, span: int = 50) -> str:
    start = max(0, at - span)
    return "\n".join(plain_text(line) for line in lines[start:at]).lower()


VAULT_IDS = {item[0] for item in VAULTS}
PROPRIETORS = (
    ("nella", ("nella",)),
    ("jonas", ("jonas",)),
    ("genua", ("philip legrande",)),
    ("ephebe", ("nostos",)),
    ("bp", ("free sitting birds",)),
    ("djb", ("thella",)),
    ("oc", ("will is standing", "will intercepts", "will exclaims")),
)


def room_blocks_before(lines: list[str], at: int, count: int = 2) -> list[str]:
    """Room descriptions before a look, newest first."""
    blocks: list[str] = []
    i = at - 1
    while i >= 0 and len(blocks) < count:
        plain = plain_text(lines[i]).lower()
        if "obvious exit" not in plain:
            i -= 1
            continue
        end = i
        start = i
        while start > 0:
            prev = plain_text(lines[start - 1]).strip()
            if echo_command(lines[start - 1]) or prev.startswith(">"):
                break
            start -= 1
            if end - start > 40:
                break
        blocks.append("\n".join(plain_text(line) for line in lines[start : end + 6]).lower())
        i = start - 1
    return blocks


VAULT_HERE = (
    ("nella", ("iron-lined room", "wooden drawer")),
    ("jonas", ("cubby hole",)),
    ("genua", ("steel locker",)),
    ("ephebe", ("octiron-lined",)),
)


def current_vault(text: str) -> str:
    """Vault id for the room the character is standing in, or empty."""
    block = daftjunk_minimap.room_block(text)
    if not block:
        return ""
    low = " ".join(block.lower().split())
    for vault_id, marks in VAULT_HERE:
        if all(mark in low for mark in marks):
            return vault_id
    return ""


def vault_for_visit(lines: list[str], at: int, body: str) -> str:
    """Vault whose room produced this storage look, or empty if unknown."""
    rooms = room_blocks_before(lines, at)
    room = rooms[0] if rooms else ""
    prior = rooms[1] if len(rooms) > 1 else ""
    here = room + "\n" + body.lower()
    if "iron-lined" in room and "drawer" in room:
        return "nella"
    if "steel locker" in here or ("locker" in room and "square stone" in room):
        return "genua"
    if "octiron-lined" in room:
        return "ephebe"
    for vault_id, marks in PROPRIETORS:
        if any(mark in room or mark in prior for mark in marks):
            return vault_id
    return ""


def scan_vault_looks(lines: list[str]) -> dict[str, str]:
    found: dict[str, str] = {}
    for i, line in enumerate(lines):
        if ">>" not in line:
            continue
        cmd = echo_command(line)
        if not storage_look(cmd) or not reply_finished(lines, i):
            continue
        body = reply_body(lines, i, "")
        if not body or body.lower().startswith("cannot find") or body.lower().startswith("what?"):
            continue
        vault_id = vault_for_visit(lines, i, body)
        if vault_id in VAULT_IDS:
            found[vault_id] = body
    return found


def load_vault_looks() -> dict[str, str]:
    if not VAULT_SNAP.exists():
        return {}
    try:
        data = json.loads(VAULT_SNAP.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    looks = data.get("looks") if isinstance(data, dict) else None
    if not isinstance(looks, dict):
        return {}
    return {str(key): str(value) for key, value in looks.items() if key in VAULT_IDS and value}


def unfinished_storage_look(lines: list[str]) -> bool:
    for i in range(len(lines) - 1, -1, -1):
        if ">>" not in lines[i]:
            continue
        cmd = echo_command(lines[i])
        if storage_look(cmd):
            return not reply_finished(lines, i)
    return False


def vault_looks_from(text: str) -> dict[str, str]:
    """Last successful storage look for each vault, scanning only new console text."""
    size = len(text)
    with HOVER_LOCK:
        prev_chars = int(_vault_scan["chars"])
        looks = dict(_vault_scan["looks"])
    if prev_chars < 0 or size < prev_chars:
        if not looks:
            looks = load_vault_looks()
        # A saved vault snapshot already has the old looks. Rescanning the
        # whole console here held the spectator for seconds.
        source = text if not looks else text[-250000:]
        if source is not text:
            cut = source.find("\n")
            if cut >= 0:
                source = source[cut + 1 :]
        lines = source.splitlines()
        looks.update(scan_vault_looks(lines))
        scanned_to = size if not unfinished_storage_look(lines) else -1
    elif size == prev_chars:
        return looks
    else:
        start = max(0, prev_chars - 12000)
        chunk = text[start:]
        if start > 0:
            cut = chunk.find("\n")
            if cut >= 0:
                chunk = chunk[cut + 1 :]
        lines = chunk.splitlines()
        looks.update(scan_vault_looks(lines))
        scanned_to = size if not unfinished_storage_look(lines) else prev_chars
    with HOVER_LOCK:
        _vault_scan["chars"] = scanned_to
        _vault_scan["looks"] = dict(looks)
    return looks


def vault_panel_text(text: str) -> str:
    """Last stored inventory of every vault, locker, and similar store."""
    size = len(text)
    with HOVER_LOCK:
        if _vault_snap["text"] is not None and _vault_snap["size"] == size:
            return str(_vault_snap["text"])
        prev_looks = dict(_vault_scan["looks"])
    looks = vault_looks_from(text)
    if "genua" not in looks:
        looks["genua"] = GENUA_SEED
    if "genua" not in prev_looks:
        prev_looks["genua"] = GENUA_SEED
    sections = []
    for vault_id, title, _marks in VAULTS:
        body = looks.get(vault_id, "No inventory seen yet.")
        sections.append(title + "\n" + body)
    shown = "\n\n".join(sections) if sections else "No vault inventory seen yet."
    with HOVER_LOCK:
        _vault_snap["size"] = size
        _vault_snap["text"] = shown
    if looks != prev_looks or not VAULT_SNAP.exists():
        try:
            VAULT_SNAP.write_text(json.dumps({"text": shown, "looks": looks}, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
    return shown


_hover_view = {"size": -1, "panels": None}
_PANEL_HEADS = {
    "inv",
    "i",
    "inventory",
    "lcnt",
    "score",
    "stats",
    "skills",
    "skill",
    "get",
    "put",
    "drop",
    "wear",
    "remove",
    "language",
    "languages",
    "open",
    "close",
    "check",
    "mnt",
    "retrieve",
    "stash",
    "nickname",
}


def hover_command(cmd: str) -> bool:
    """True when this command can change a hover panel."""
    low = (cmd or "").strip().lower()
    if not low:
        return False
    if low in COMBINED_LOOKS or low in ("lbp", "lsa", "lpo", "stats"):
        return True
    if any(low == command for _label, commands, _signature in CONTAINERS for command in commands):
        return True
    head = low.split()[0]
    if head in ("look", "l"):
        return " in " in low or low.endswith(" in")
    return head in _PANEL_HEADS or low.startswith("skills ")


def hover_refresh_needed(added: str) -> bool:
    for line in added.splitlines():
        if hover_command(echo_command(line)):
            return True
    return False


def panel_reply_open(text: str) -> bool:
    last = text.rfind(">> ")
    if last < 0:
        return False
    line = text[last:].splitlines()[0]
    if not hover_command(echo_command(line)):
        return False
    return reply_is_open(text, last)


def hover_panels(text: str) -> dict:
    """Stored inv, skills, containers, and score, plus last vault inventories."""
    size = len(text)
    cached = _hover_view["panels"]
    prev = int(_hover_view["size"])
    if cached is not None and prev == size:
        return cached
    if cached is not None and 0 <= prev < size:
        added = text[prev:]
        if not hover_refresh_needed(added) and not panel_reply_open(text) and not _hover_snap.get("pending"):
            _hover_view["size"] = size
            return cached
    panels = stored_hover_panels(text)
    latest_inv = latest_inventory_reply(text)
    if latest_inv:
        panels["inv"] = latest_inv
    order = pack_order(text)
    specs = container_specs(text)
    pack = panels.get("pack", "No containers seen yet.")
    if isinstance(pack, dict):
        panels["packParts"] = pack
    else:
        panels["pack"] = label_container_text(pack or "No containers seen yet.", specs)
        panels["packParts"] = split_container_parts(panels["pack"], specs)
    bag = latest_saddlebag_body(text)
    if bag and "saddlebags" in order:
        panels["packParts"]["saddlebags"] = indent_container_body(bag)
    saddlebag_body = bag
    purse = purse_from_inventory(str(panels.get("inv") or ""))
    if purse:
        panels["packParts"]["purse"] = purse
    formatted = {}
    meta = {}
    for name in order:
        if name == "carried":
            continue
        body, info = format_container_hover(str(panels["packParts"].get(name, "No " + name + " seen yet.")))
        formatted[name] = body
        meta[name] = info
    panels["packParts"] = formatted
    panels["packHtml"] = {
        key: format_container_html(
            formatted.get(key, ""),
            "scabbard" if key == "scabbards" else key,
        )
        for key in formatted
    }
    carried = apply_carried_moves(text, carried_from_inventory(str(panels.get("inv") or "")))
    panels["packParts"]["carried"] = carried
    panels["packHtml"]["carried"] = format_carried_html(carried)
    meta["carried"] = {"condition": "", "colour": "", "fullness": ""}
    panels["packMeta"] = meta
    panels["pack"] = "\n\n".join(
        [
            ("Carried" if name == "carried" else name[:1].upper() + name[1:])
            + ":\n"
            + panels["packParts"].get(name, "")
            for name in order
        ]
    )
    looks = vault_looks_from(text)
    if "genua" not in looks:
        looks["genua"] = GENUA_SEED
    vault_parts = {}
    vault_meta = {}
    vault_html = {}
    for vault_id, _title, _marks in VAULTS:
        body, info = format_vault_look(looks.get(vault_id, "No inventory seen yet."))
        if not info.get("store"):
            info["store"] = VAULT_STORE_DEFAULT.get(vault_id, "")
        vault_parts[vault_id] = body
        vault_meta[vault_id] = info
        vault_html[vault_id] = format_vault_html(body, info.get("store") or "")
    panels["vaultParts"] = vault_parts
    panels["vaultMeta"] = vault_meta
    panels["vaultHtml"] = vault_html
    panels["drawer"] = format_vault_hover(vault_panel_text(text))
    panels["drawerHtml"] = format_container_html(panels["drawer"])
    panels["score"] = trim_score(panels.get("score", "No score seen yet."))
    panels["invHtml"] = format_inventory_html(
        panels.get("inv", "No inventory seen yet."),
        panels.get("invConditions") or [],
    )
    apply_move_overlay(text, panels)
    bag = saddlebag_body
    if bag and "saddlebags" in order:
        current = str((panels.get("packParts") or {}).get("saddlebags") or "")
        if not current or current.startswith("No "):
            panels.setdefault("packParts", {})["saddlebags"] = indent_container_body(bag)
    parts = apply_container_moves(text, dict(panels.get("packParts") or {}))
    purse = apply_purse_moves(text, str(parts.get("purse") or panels.get("packParts", {}).get("purse") or ""))
    parts["purse"] = purse
    carried = apply_carried_moves(text, carried_from_inventory(str(panels.get("inv") or "")))
    parts["carried"] = carried
    panels["packParts"] = parts
    panels["packHtml"] = dict(panels.get("packHtml") or {})
    for key, body in parts.items():
        if key == "carried":
            panels["packHtml"][key] = format_carried_html(body)
        elif key == "purse":
            panels["packHtml"][key] = format_container_html(body, "purse")
        else:
            panels["packHtml"][key] = format_container_html(body, "scabbard" if key == "scabbards" else key)
    panels["packOrder"] = order
    _hover_view["size"] = size
    _hover_view["panels"] = panels
    return panels


INCOMING_TELL = re.compile(
    r"^(?P<name>.+?) (?:tells you|asks you|exclaims to you):\s*(?P<body>.*)$"
)
OUTGOING_TELL = re.compile(
    r"^You (?:tell|ask) (?P<name>.+?):|^You exclaim to (?P<name2>.+?):"
)
GROUP_SAY = re.compile(
    r"^\[(?P<group>[^\]]+)\] (?P<name>[^:]{1,40}):\s*(?P<body>.*)$"
)
TALKER_LINE = re.compile(
    r"^\((?P<channel>[^)]+)\)\s+(?P<name>.+?)(?:'s|s')\s+wispy voice\b",
    re.I,
)
YOU_SOCIAL = re.compile(
    r"^You (?:nod|wave|smile|bow|hug|cheer|grin|wink|poke|pat|thank|apologise|"
    r"apologize|laugh|sigh|shrug|dance|kiss|tickle|cuddle|"
    r"comfort|greet|frown|glare|smirk|yawn|stretch|curtsey|curtsy|emote|soul)\b",
    re.I,
)
PLAYER_ACTION = re.compile(
    r"\b(?:says|asks|tells|exclaims|whispers|screams|shouts|yells|gets|puts|"
    r"gives|buys|drops|wears|removes|holds|wields|arrive|arrives|leaves|leave|"
    r"enters|draws|sheathes|kills|attacks|offers|shows|standing|sitting|lying|"
    r"punch|punches|kick|kicks|opens|closes|zaps|zap|reads|chops|deals|"
    r"moves|stops|stands|looks closely|casts|eats|drinks)\b",
    re.I,
)
BOLD_YELLOW = "\x1b[1;33m"


def tell_plain(line: str) -> str:
    text = plain_text(line).strip()
    if text.startswith(">"):
        text = text[1:].strip()
    return text


def tell_player_name(line: str, players: set[str] | None = None) -> str:
    plain = tell_plain(line)
    known = players if players is not None else _tell_state["players"]
    incoming = INCOMING_TELL.match(plain)
    if incoming and (BOLD_YELLOW in line or incoming.group("name").lower() in known):
        name = incoming.group("name").strip()
        if name and not name.lower().startswith(("the ", "a ", "an ")):
            return name
    outgoing = OUTGOING_TELL.match(plain)
    if outgoing:
        return (outgoing.group("name") or outgoing.group("name2") or "").strip()
    group = GROUP_SAY.match(plain)
    if group:
        name = group.group("name").strip()
        if name and not name.lower().startswith("you "):
            return name
    talker = TALKER_LINE.match(plain)
    if talker:
        return talker.group("name").strip()
    return ""


def known_player_line(plain: str, players: set[str]) -> bool:
    low = plain.lower()
    for name in players:
        if low == name or low.startswith(name + " "):
            return True
    match = re.match(r"^((?:[A-Z][\w'-]*\s+){0,3}[A-Z][\w'-]*)\b", plain)
    if not match:
        return False
    actor = match.group(1).lower()
    if actor in players:
        return True
    parts = actor.split()
    return bool(parts and parts[-1] in players)


def login_page_line(line: str) -> bool:
    """The Discworld login who-list is not a tell or an emote."""
    text = plain_text(line)
    plain = text.strip()
    if not plain:
        return False
    low = plain.lower()
    if low in {"discworld", "where all your dreams can't come true.", "auditors"}:
        return True
    lead = len(text) - len(text.lstrip(" "))
    if lead < 8:
        return False
    if low.startswith("avatar of "):
        return True
    return bool(re.fullmatch(r"[A-Za-z][\w'-]*(?:\s+[A-Za-z][\w'-]*)*", plain))


def classify_tell_line(line: str, players: set[str], open_tell: bool) -> str:
    plain = tell_plain(line)
    if not plain or plain.startswith(">>"):
        return ""
    if login_page_line(line):
        return ""
    if open_tell and plain_text(line)[:1] in (" ", "\t"):
        return "wrap"
    if TALKER_LINE.match(plain):
        return "talker"
    if tell_player_name(line, players):
        return "tell"
    group = GROUP_SAY.match(plain)
    if group and not group.group("name").strip().lower().startswith("you "):
        return "tell"
    if YOU_SOCIAL.match(plain):
        return "emote"
    if known_player_line(plain, players) and not re.match(r"^[^,]+,", plain) and not PLAYER_ACTION.search(plain):
        names = [re.escape(name) for name in sorted(players, key=len, reverse=True) if name]
        if names and re.search(r"\b(?:" + "|".join(names) + r")\s+the\b", plain, re.I):
            return ""
        return "emote"
    return ""


def tell_click_name(line: str, stored: str, kind: str = "") -> str:
    """Name to offer from one tell-window line."""
    if str(kind or "") == "wrap":
        return ""
    name = str(stored or "").strip()
    if name:
        return name
    if str(kind or "") not in ("", "tell", "emote", "talker"):
        return ""
    plain = tell_plain(line)
    talker = TALKER_LINE.match(plain)
    if talker:
        return talker.group("name").strip()
    aimed = re.search(
        r"\b(?:at|to)\s+([A-Z][\w'-]*(?:\s+[A-Z][\w'-]*)*)\s*[.!?']?\s*$",
        plain,
    )
    if aimed:
        return aimed.group(1).strip()
    lead = re.match(r"^([A-Z][\w'-]*(?:\s+[A-Z][\w'-]*)*)\b", plain)
    if lead and lead.group(1).lower() not in ("you", "the", "a", "an", "it"):
        return lead.group(1).strip()
    return ""


def tell_is_own(line: str) -> bool:
    """True for Barleyfold's own tells, group says, talker lines, and emotes."""
    plain = tell_plain(line)
    if not plain:
        return False
    low = plain.lower()
    if low.startswith("you "):
        return True
    group = GROUP_SAY.match(plain)
    if group and group.group("name").strip().lower() in {"barleyfold", "you"}:
        return True
    talker = TALKER_LINE.match(plain)
    if talker and talker.group("name").strip().lower() == "barleyfold":
        return True
    return low.startswith("barleyfold ")


def tell_should_alert(kind: str, line: str) -> bool:
    """Incoming tells and emotes alert. Own communications stay in the log only."""
    return str(kind or "") in ("tell", "emote") and not tell_is_own(line)


def _tell_alert_from_records_locked() -> int:
    alert = 0
    for item in _tell_state["records"]:
        line = str(item.get("raw") or item.get("text") or "")
        if tell_should_alert(str(item.get("kind") or ""), line):
            alert = max(alert, int(item.get("seq") or 0))
    return alert


def _tell_load_locked() -> None:
    if _tell_state["loaded"]:
        return
    records = []
    seen = set()
    hidden = set()
    players = set()
    seq = 0
    if TELL_LOG.exists():
        try:
            raw = TELL_LOG.read_text(encoding="utf-8", errors="replace")
        except OSError:
            raw = ""
        for row in raw.splitlines():
            if not row.strip():
                continue
            try:
                item = json.loads(row)
            except json.JSONDecodeError:
                continue
            if not isinstance(item, dict):
                continue
            if login_page_line(str(item.get("raw") or item.get("text") or "")):
                continue
            key = (int(item.get("offset") or 0), str(item.get("raw") or ""))
            seen.add(key)
            hidden.add(str(item.get("raw") or ""))
            records.append(item)
            seq = max(seq, int(item.get("seq") or 0))
            name = str(item.get("name") or "").strip()
            if name:
                players.add(name.lower())
    offset = 0
    open_tell = False
    if TELL_SCAN.exists():
        try:
            scan = json.loads(TELL_SCAN.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            scan = {}
        if isinstance(scan, dict):
            offset = int(scan.get("offset") or 0)
            open_tell = bool(scan.get("open"))
            _tell_state["alert"] = int(scan.get("alert") or 0)
            _tell_state["talker"] = bool(scan.get("talker"))
            for name in scan.get("players") or []:
                if name:
                    players.add(str(name).lower())
    _tell_state["records"] = records
    _tell_state["seen"] = seen
    _tell_state["hidden"] = hidden
    _tell_state["players"] = players
    _tell_state["seq"] = seq
    _tell_state["offset"] = offset
    _tell_state["open"] = open_tell
    _tell_state["loaded"] = True
    _tell_sort_locked()
    _tell_state["alert"] = _tell_alert_from_records_locked()
    _tell_backfill_talker_locked()
    _tell_state["alert"] = _tell_alert_from_records_locked()


def _tell_write_scan_locked() -> None:
    payload = {
        "offset": int(_tell_state["offset"]),
        "seq": int(_tell_state["seq"]),
        "alert": int(_tell_state["alert"]),
        "open": bool(_tell_state["open"]),
        "talker": bool(_tell_state["talker"]),
        "players": sorted(_tell_state["players"]),
    }
    tmp = TELL_SCAN.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle)
        handle.flush()
    tmp.replace(TELL_SCAN)


def _tell_append_locked(record: dict) -> None:
    line = json.dumps(record, ensure_ascii=False) + "\n"
    with TELL_LOG.open("a", encoding="utf-8") as handle:
        handle.write(line)
        handle.flush()
    _tell_state["records"].append(record)
    _tell_state["seen"].add((int(record["offset"]), str(record["raw"])))
    _tell_state["hidden"].add(str(record["raw"]))
    _tell_state["seq"] = int(record["seq"])


def _tell_sort_locked() -> None:
    """Keep tells, group says, and talker lines in console order."""
    records = list(_tell_state["records"])
    ordered = sorted(records, key=lambda item: (int(item.get("offset") or 0), int(item.get("seq") or 0)))
    if [id(item) for item in ordered] == [id(item) for item in records] and all(
        int(item.get("seq") or 0) == index for index, item in enumerate(ordered, 1)
    ):
        return
    for index, item in enumerate(ordered, 1):
        item["seq"] = index
    tmp = TELL_LOG.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        for item in ordered:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        handle.flush()
    tmp.replace(TELL_LOG)
    _tell_state["records"] = ordered
    _tell_state["seq"] = len(ordered)
    _tell_state["alert"] = _tell_alert_from_records_locked()


def _tell_backfill_talker_locked() -> None:
    """Add earlier talker lines to the tell log without treating them as alerts."""
    if _tell_state.get("talker"):
        return
    if not LOG.exists():
        _tell_state["talker"] = True
        return
    data = LOG.read_bytes()
    players = set(_tell_state["players"])
    talker_open = False
    cursor = 0
    added = []
    for raw_line in data.splitlines(keepends=True):
        decoded = raw_line.decode("utf-8", errors="replace").rstrip("\r\n")
        plain = tell_plain(decoded)
        kind = ""
        if talker_open and plain_text(decoded)[:1] in (" ", "\t"):
            kind = "wrap"
        elif TALKER_LINE.match(plain):
            kind = "talker"
        talker_open = kind in ("talker", "wrap")
        key = (cursor, decoded)
        if kind and key not in _tell_state["seen"]:
            added.append({
                "seq": 0,
                "offset": cursor,
                "raw": decoded,
                "text": tell_plain(decoded) if kind != "wrap" else plain_text(decoded).rstrip(),
                "kind": kind,
                "name": tell_player_name(decoded, players),
            })
        cursor += len(raw_line)
    if added:
        records = list(_tell_state["records"]) + added
        records.sort(key=lambda item: int(item.get("offset") or 0))
        for index, item in enumerate(records, 1):
            item["seq"] = index
        tmp = TELL_LOG.with_suffix(".jsonl.tmp")
        with tmp.open("w", encoding="utf-8") as handle:
            for item in records:
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")
            handle.flush()
        tmp.replace(TELL_LOG)
        _tell_state["records"] = records
        _tell_state["seen"] = {(int(item.get("offset") or 0), str(item.get("raw") or "")) for item in records}
        _tell_state["hidden"] = {str(item.get("raw") or "") for item in records}
        _tell_state["seq"] = len(records)
        _tell_state["alert"] = _tell_alert_from_records_locked()
    _tell_state["talker"] = True
    _tell_state["offset"] = len(data)
    _tell_state["open"] = False
    _tell_write_scan_locked()


def _scan_tells_locked() -> None:
    _tell_load_locked()
    size = byte_size(LOG)
    if size < 0:
        return
    offset = int(_tell_state["offset"])
    if size < offset:
        offset = 0
        _tell_state["open"] = False
    if size == offset:
        return
    with LOG.open("rb") as handle:
        handle.seek(offset)
        data = handle.read()
        read_to = handle.tell()
    if not data:
        return
    last_nl = data.rfind(b"\n")
    if last_nl < 0:
        return
    complete = data[: last_nl + 1]
    lines = []
    cursor = offset
    for raw_line in complete.splitlines(keepends=True):
        decoded = raw_line.decode("utf-8", errors="replace").rstrip("\r\n")
        lines.append((cursor, decoded))
        cursor += len(raw_line)
    players = set(_tell_state["players"])
    for _at, decoded in lines:
        name = tell_player_name(decoded, players)
        if name:
            players.add(name.lower())
    open_tell = bool(_tell_state["open"])
    pending = []
    next_seq = int(_tell_state["seq"])
    for at, decoded in lines:
        kind = classify_tell_line(decoded, players, open_tell)
        if not kind:
            open_tell = False
            continue
        name = tell_player_name(decoded, players)
        if name:
            players.add(name.lower())
        key = (at, decoded)
        if key not in _tell_state["seen"]:
            next_seq += 1
            pending.append({
                "seq": next_seq,
                "offset": at,
                "raw": decoded,
                "text": tell_plain(decoded) if kind != "wrap" else plain_text(decoded).rstrip(),
                "kind": kind,
                "name": name,
            })
        open_tell = kind in ("tell", "wrap", "group", "talker")
        if key not in _tell_state["seen"] and tell_should_alert(kind, decoded):
            _tell_state["alert"] = next_seq
    if pending:
        with TELL_LOG.open("a", encoding="utf-8") as handle:
            for record in pending:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            handle.flush()
        for record in pending:
            _tell_state["records"].append(record)
            _tell_state["seen"].add((int(record["offset"]), str(record["raw"])))
            _tell_state["hidden"].add(str(record["raw"]))
            _tell_state["seq"] = int(record["seq"])
    _tell_state["players"] = players
    _tell_state["open"] = open_tell
    moved = offset + len(complete)
    _tell_state["offset"] = moved
    if read_to < _tell_state["offset"]:
        _tell_state["offset"] = read_to
    if pending or moved != offset:
        _tell_write_scan_locked()


def scan_tells() -> None:
    with TELL_LOCK:
        _scan_tells_locked()


def tell_seq() -> int:
    """Current tell sequence. The tell watcher scans the console."""
    with TELL_LOCK:
        try:
            _tell_load_locked()
        except Exception:
            pass
        return int(_tell_state["seq"])


def tell_alert_seq() -> int:
    """Current tell alert sequence. The tell watcher scans the console."""
    with TELL_LOCK:
        try:
            _tell_load_locked()
        except Exception:
            pass
        return int(_tell_state["alert"])


def without_tell_lines(text: str) -> str:
    """Drop tell lines from the main log by what the line is now.

    Matching old tell text hid a later look whenever the room printed the
    same lines again.
    """
    with TELL_LOCK:
        try:
            _tell_load_locked()
        except Exception:
            pass
        players = set(_tell_state["players"])
    kept = []
    open_tell = False
    for line in str(text or "").splitlines():
        kind = classify_tell_line(line, players, open_tell)
        if kind:
            open_tell = kind in ("tell", "wrap", "group", "talker")
            continue
        open_tell = False
        kept.append(line)
    return "\n".join(kept)


def tell_hidden_raw() -> set[str]:
    with TELL_LOCK:
        try:
            _tell_load_locked()
        except Exception:
            pass
        return set(_tell_state["hidden"])


_tell_payload = {"seq": -1, "alert": -1, "records": None}


def tell_payload(since: int = 0) -> dict:
    with TELL_LOCK:
        try:
            _scan_tells_locked()
        except Exception:
            pass
        seq = int(_tell_state["seq"])
        alert = int(_tell_state["alert"])
        cached = _tell_payload["records"]
        if cached is None or int(_tell_payload["seq"]) != seq or int(_tell_payload["alert"]) != alert:
            records = []
            state = {"fg": None, "bg": None, "bold": False}
            ordered = sorted(
                _tell_state["records"],
                key=lambda item: (int(item.get("offset") or 0), int(item.get("seq") or 0)),
            )
            for item in ordered:
                raw = str(item.get("raw") or "")
                records.append({
                    "seq": int(item.get("seq") or 0),
                    "offset": int(item.get("offset") or 0),
                    "text": str(item.get("text") or ""),
                    "name": tell_click_name(raw, str(item.get("name") or ""), str(item.get("kind") or "")),
                    "html": colourise(raw, state),
                })
            _tell_payload["seq"] = seq
            _tell_payload["alert"] = alert
            _tell_payload["records"] = records
            cached = records
        if since > 0:
            cached = [item for item in cached if int(item.get("seq") or 0) > since]
        return {
            "seq": seq,
            "alertSeq": alert,
            "records": list(cached),
            "since": since,
        }


def tell_watch_loop() -> None:
    while True:
        try:
            scan_tells()
        except Exception:
            pass
        time.sleep(0.1)


def start_tell_watch() -> None:
    try:
        scan_tells()
    except Exception:
        pass
    threading.Thread(target=tell_watch_loop, daemon=True).start()


def arm_speedwalk_map(raw: str) -> None:
    """Use the known speedwalk rooms. Placement waits until the walk ends."""
    state = daftjunk_minimap.speedwalk_state(raw)
    if state["done"] or not state["steps"]:
        if daftjunk_minimap._route["rooms"]:
            daftjunk_minimap.end_route()
        return
    key = state["key"]
    steps = state["steps"]
    if daftjunk_minimap._route["key"] == key:
        return
    if daftjunk_minimap._route["rooms"]:
        daftjunk_minimap.end_route()
    # The start room is the one printed before spw, not a room already walked.
    spw_at = int(state["spw_at"])
    prefix = raw[:spw_at] if spw_at >= 0 else raw
    fix = daftjunk_minimap.locate(prefix)
    start_id = fix.get("room_id") or ""
    if start_id and daftjunk_minimap.begin_route(start_id, steps, key):
        daftjunk_minimap.catch_route(state["printed"], daftjunk_minimap.room_block(raw))
        # catch_route already placed the rooms printed so far. Advancing those
        # same rooms again would step the marker one room past the character.
        daftjunk_minimap._advance_at = len(raw)


def view_watch_loop() -> None:
    """Rebuild map and hover panels off the log event stream."""
    while True:
        try:
            live_view()
        except Exception:
            pass
        time.sleep(0.05)


def start_view_watch() -> None:
    threading.Thread(target=view_watch_loop, daemon=True).start()


def start_exit_stall() -> None:
    """Wake the agent when live exits stay different from the map exits."""
    import subprocess

    import exit_stall

    pid_path = exit_stall.PIDFILE
    if pid_path.exists():
        old = pid_path.read_text(encoding="utf-8").strip()
        if old.isdigit() and ritual_stall_alive(int(old)):
            return
    subprocess.Popen(
        [sys.executable.replace("python.exe", "pythonw.exe"), "-u", str(ROOT / "exit_stall.py")],
        cwd=str(ROOT),
        creationflags=0x00000008 | 0x08000000,
        close_fds=True,
    )


def start_minimap_stall() -> None:
    """Watch the minimap image and wake the agent when it stays missing."""
    import subprocess

    import minimap_stall

    pid_path = minimap_stall.PIDFILE
    if pid_path.exists():
        old = pid_path.read_text(encoding="utf-8").strip()
        if old.isdigit() and ritual_stall_alive(int(old)):
            return
    subprocess.Popen(
        [sys.executable.replace("python.exe", "pythonw.exe"), "-u", str(ROOT / "minimap_stall.py")],
        cwd=str(ROOT),
        creationflags=0x00000008 | 0x08000000,
        close_fds=True,
    )


def ritual_stall_alive(pid: int) -> bool:
    import ritual_stall

    return ritual_stall._alive(pid)


def render_log() -> str:
    if not LOG.exists():
        return "(waiting for the game)"
    console_tail()
    return render_log_text("")


STATS_REPAIR = {"skills cr", "skills crafts", "skills ma", "skills magic"}


def without_stats_output(text: str) -> str:
    """Drop stats alias output from the main window text."""
    kept = []
    hiding = False
    hide_repair = False
    for line in str(text or "").splitlines():
        cmd = echo_command(line)
        if cmd == "stats":
            hiding = True
            hide_repair = True
            continue
        if hiding:
            if cmd and not (hide_repair and cmd in STATS_REPAIR):
                hiding = False
                hide_repair = False
                kept.append(line)
            continue
        kept.append(line)
    return "\n".join(kept)


_render_log = {
    "chars": 0,
    "carry": "",
    "parts": [],
    "state": {"fg": None, "bg": None, "bold": False},
    "open_tell": False,
    "hiding": False,
    "hide_repair": False,
}


def _render_log_line(line: str, players: set[str]) -> None:
    """Append one console line to the recent log view."""
    kind = classify_tell_line(line, players, bool(_render_log["open_tell"]))
    if kind:
        _render_log["open_tell"] = kind in ("tell", "wrap", "group", "talker")
        return
    _render_log["open_tell"] = False
    cmd = echo_command(line)
    if cmd == "stats":
        _render_log["hiding"] = True
        _render_log["hide_repair"] = True
        return
    if _render_log["hiding"]:
        if cmd and not (_render_log["hide_repair"] and cmd in STATS_REPAIR):
            _render_log["hiding"] = False
            _render_log["hide_repair"] = False
        else:
            return
    state = _render_log["state"]
    if line.startswith(">> "):
        _render_log["parts"].append(f'<span class="cmd">{escape(line)}</span>')
        _render_log["state"] = {"fg": None, "bg": None, "bold": False}
    else:
        _render_log["parts"].append(colourise(line, state))
    if len(_render_log["parts"]) > 500:
        _render_log["parts"] = _render_log["parts"][-500:]


def render_log_text(text: str) -> str:
    """Colour the recent log, rendering only lines added since the last call."""
    with _RENDER_LOCK:
        return _render_log_text(text)


def _reset_render_log() -> None:
    _render_log["chars"] = 0
    _render_log["carry"] = ""
    _render_log["parts"] = []
    _render_log["state"] = {"fg": None, "bg": None, "bold": False}
    _render_log["open_tell"] = False
    _render_log["hiding"] = False
    _render_log["hide_repair"] = False


def _render_log_text(text: str) -> str:
    source = ""
    with _LOG_LOCK:
        if _log_cache.get("reset_render"):
            _log_cache["reset_render"] = False
            reset = True
        else:
            reset = False
        fresh = str(_log_cache.get("fresh") or "")
        if fresh:
            _log_cache["fresh"] = ""
            source = fresh
    if reset:
        _reset_render_log()
    if not source and text and int(_log_cache.get("size") or -1) < 0:
        # Direct callers still pass the console. Render only what is new.
        if len(text) < int(_render_log["chars"]):
            _reset_render_log()
        start = int(_render_log["chars"])
        if start == 0 and len(text) > 120000:
            start = len(text) - 120000
            cut = text.find("\n", start)
            start = cut + 1 if cut >= 0 else start
        source = text[start:]
        _render_log["chars"] = len(text)
        _render_log["carry"] = ""
    data = str(_render_log.get("carry") or "") + source
    end = data.rfind("\n")
    chunk = data[: end + 1] if end >= 0 else ""
    _render_log["carry"] = data[end + 1 :] if end >= 0 else data
    with TELL_LOCK:
        try:
            _tell_load_locked()
        except Exception:
            pass
        players = set(_tell_state["players"])
    for line in chunk.splitlines():
        _render_log_line(line, players)
    parts = list(_render_log["parts"])
    partial = str(_render_log.get("carry") or "")
    if partial:
        # The prompt often arrives without a newline. Show it without consuming it.
        saved = {
            "parts": list(_render_log["parts"]),
            "state": dict(_render_log["state"]),
            "open_tell": _render_log["open_tell"],
            "hiding": _render_log["hiding"],
            "hide_repair": _render_log["hide_repair"],
        }
        _render_log_line(partial, players)
        parts = list(_render_log["parts"])
        _render_log["parts"] = saved["parts"]
        _render_log["state"] = saved["state"]
        _render_log["open_tell"] = saved["open_tell"]
        _render_log["hiding"] = saved["hiding"]
        _render_log["hide_repair"] = saved["hide_repair"]
    body = "\n".join(parts[-500:])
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
    ("_ankhhunt.py", ROOT / "ankhhunt.log"),
    ("_mapgo.py", ROOT / "mapgo.log"),
    ("item_hunt.py", ROOT / "itemhunt.log"),
)
MAPGO = ROOT / "_mapgo.py"
MAPGO_STOP = ROOT / "mapgo.stop"
ITEMHUNT = ROOT / "item_hunt.py"
ITEMHUNT_STOP = ROOT / "itemhunt.stop"
MAPGO_PY = r"C:\Python\Python312\python.exe"
_PROGRESS = {"at": 0.0, "commands": "", "text": "", "gen": 0}
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def hidden_check_output(cmd: list[str]) -> str:
    return subprocess.check_output(
        cmd,
        text=True,
        errors="replace",
        creationflags=NO_WINDOW,
    )


_PROGRESS_LOCK = threading.Lock()
_PROGRESS_BUSY = False


def _refresh_python_commands() -> None:
    """Refresh the python command list without blocking the spectator event stream."""
    global _PROGRESS_BUSY
    with _PROGRESS_LOCK:
        gen = int(_PROGRESS.get("gen") or 0)
    try:
        out = hidden_check_output(
            [
                "powershell",
                "-NoProfile",
                "-WindowStyle",
                "Hidden",
                "-Command",
                "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python' } | ForEach-Object { $_.CommandLine }",
            ]
        )
    except (OSError, subprocess.CalledProcessError):
        out = ""
    with _PROGRESS_LOCK:
        # A cancel can clear the cache while this scan still lists the walker.
        if gen == int(_PROGRESS.get("gen") or 0):
            _PROGRESS["at"] = time.time()
            _PROGRESS["commands"] = out
        _PROGRESS_BUSY = False


def forget_python_commands() -> None:
    """Drop the cached process list so a stopped walker is not still marked running."""
    with _PROGRESS_LOCK:
        _PROGRESS["gen"] = int(_PROGRESS.get("gen") or 0) + 1
        _PROGRESS["at"] = 0.0
        _PROGRESS["commands"] = ""


def python_commands() -> str:
    """Cached python command lines. A stale cache refreshes in the background."""
    global _PROGRESS_BUSY
    now = time.time()
    with _PROGRESS_LOCK:
        cached = str(_PROGRESS["commands"] or "")
        fresh = bool(cached) and now - float(_PROGRESS["at"]) < 5
        busy = _PROGRESS_BUSY
    if fresh:
        return cached
    if not busy:
        with _PROGRESS_LOCK:
            if not _PROGRESS_BUSY:
                _PROGRESS_BUSY = True
                threading.Thread(target=_refresh_python_commands, daemon=True).start()
    return cached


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
    name = ""
    for line in lines:
        if line.startswith("LONG "):
            parts = line.split()
            if len(parts) >= 2 and not parts[1].startswith("steps="):
                name = parts[1]
    progress = f"{shown}/{total}"
    return f"{name} {progress}" if name else progress


def qfil_progress() -> str:
    """Live _qfil.py step, counted from 1 through the saved route length."""
    folder = Path(r"C:\Users\Administrator\.grok\agent-host\projects\C-mud\terminals")
    if not folder.exists():
        return ""
    newest = None
    newest_mtime = 0.0
    cutoff = time.time() - 7200
    try:
        entries = list(folder.glob("*.txt"))
    except OSError:
        entries = []
    for path in entries:
        try:
            mtime = path.stat().st_mtime
        except OSError:
            continue
        if mtime < cutoff:
            continue
        try:
            with path.open("r", encoding="utf-8", errors="replace") as handle:
                head = handle.read(400)
        except OSError:
            continue
        if "_qfil.py" not in head or "status: running" not in head:
            continue
        if mtime >= newest_mtime:
            newest = path
            newest_mtime = mtime
    if newest is None:
        return ""
    return progress_from_log(newest)


def mapgo_route_progress() -> str:
    """Current route-hunt step from mapgo.log, counted from 1 through the last step."""
    path = ROOT / "mapgo.log"
    if not path.exists():
        return ""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    name = ""
    total = None
    current = 0
    for line in lines:
        started = re.match(r"MAPGO route\s+(.+)$", line)
        if started:
            name = started.group(1).strip()
            continue
        found = re.match(r"ROUTE\s+(\S+)\s+steps=(\d+)", line)
        if found:
            name = found.group(1)
            total = int(found.group(2))
            current = 0
            continue
        step = re.match(r"(\d+)\s+\S+", line)
        if step and total is not None:
            current = int(step.group(1))
    if total is None:
        return ""
    tail = "\n".join(lines[-8:])
    if "DONE" in tail or "FAULT" in tail or "HALT" in tail:
        return ""
    shown = current if current else 1
    if shown > total:
        shown = total
    progress = f"{shown}/{total}"
    return f"{name} {progress}" if name else progress


def mapgo_hunt_progress() -> str:
    """Destination and remaining steps for a map hunt to a room."""
    path = ROOT / "mapgo.log"
    if not path.exists():
        return ""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    dest_id = ""
    name = ""
    total = None
    current = 0
    for line in lines:
        started = re.match(r"MAPGO hunt\s+(\S+)$", line)
        if started:
            dest_id = started.group(1).strip()
            name = ""
            total = None
            current = 0
            continue
        found = re.match(r"HUNT\s+(.+?)\s+steps=(\d+)$", line)
        if found:
            name = found.group(1).strip()
            total = int(found.group(2))
            continue
        step = re.match(r"(\d+)\s+\S+", line)
        if step and dest_id:
            current = int(step.group(1))
    if not dest_id:
        return ""
    tail = "\n".join(lines[-8:])
    if "DONE" in tail or "FAULT" in tail or "HALT" in tail:
        return ""
    if not name:
        placed = quow_map.place_of(dest_id) or {}
        name = placed.get("name") or dest_id
    # The event stream calls this on every update. Locating the room and
    # recomputing the path here held the log for several seconds.
    if total is None:
        if current <= 0:
            return ""
        total = current
    if current > total:
        total = current
    return f"{name} {current}/{total}"


def pidfile_alive(name: str) -> bool:
    """True when the pid file names a process that is still running."""
    path = ROOT / name
    try:
        pid = int(path.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return False
    return ritual_stall_alive(pid)


def hunt_progress() -> str:
    """x/n while a hunt walker or keypad hunt is active. Empty otherwise."""
    commands = python_commands()
    # A finished walker can stay in the cached process list. The pid file is
    # the live check, so the step bar and the Go button clear when the hunt ends.
    if pidfile_alive("itemhunt.pid"):
        text = itemhunt_progress()
        if text:
            return text
    if pidfile_alive("mapgo.pid") or "_hunt_dest.py" in commands:
        text = mapgo_route_progress()
        if text:
            return text
        text = mapgo_hunt_progress()
        if text:
            return text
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
    return f"{hunt} {count}/{count}"


def plan_state() -> dict:
    with PLAN_LOCK:
        return dict(PLAN)


def set_plan(**fields) -> dict:
    with PLAN_LOCK:
        PLAN.update(fields)
        return dict(PLAN)


def fight_writer_running() -> bool:
    """True when a hunt command writer other than this spectator is alive."""
    out = python_commands()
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
    """True when a hunt, survey, or map walker is alive."""
    if pidfile_alive("mapgo.pid") or pidfile_alive("itemhunt.pid"):
        return True
    out = python_commands()
    markers = [script for script, _log in HUNT_LOGS if script not in ("_mapgo.py", "item_hunt.py")]
    markers.extend(("_qfil.py", "_survey"))
    for line in out.splitlines():
        low = line.lower()
        if "python" not in low:
            continue
        if any(marker in low for marker in markers):
            return True
        if "hunt" in low and low.rstrip().endswith(".py"):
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
            if hunt_loop.club_held() or hunt_loop.sabre_held():
                hunt_loop.sheathe_sabres()
            return
        hunt_loop.draw_for_combat()
        time.sleep(0.4)
    if hunt_loop.club_held() or hunt_loop.sabre_held():
        hunt_loop.sheathe_sabres()


_ANKH_SHOPS = None
_ANKH_HERE = ""
ANKH_SOURCE = "https://dw.daftjunk.com/show.php"
ANKH_IMAGE = "https://dw.daftjunk.com/Ankh-Morpork.png"


def ankh_shop_match(room: str) -> dict | None:
    """Unique named Ankh-Morpork shop whose shop_links title is in this room."""
    global _ANKH_SHOPS
    if _ANKH_SHOPS is None:
        import daftjunk_rooms

        daftjunk_rooms.ensure_files()
        _ANKH_SHOPS = [item for item in daftjunk_rooms.load_rooms("Ankh-Morpork") if item.get("name")]
    low = " ".join(hunt_loop.plain(room).lower().split())
    hits = []
    for shop in _ANKH_SHOPS:
        name = str(shop["name"]).lower().strip()
        if len(name) >= 8 and name in low:
            hits.append(shop)
    if len(hits) == 1:
        return hits[0]
    return None


def save_ankh_room(room: str, direction: str | None = None) -> None:
    """Save one Ankh arrival: location, exits, mini map, street name, and map reference."""
    global _ANKH_HERE
    disc_db.ensure()
    text = hunt_loop.plain(room)
    if "obvious exit" not in text.lower():
        return
    name = route_graph.identify(text)
    if not name:
        name = route_graph.name_room(text) or room_note(text)
        name = re.sub(r"[\\/@$&|#+*^]+", " ", name)
        name = " ".join(name.split())
    if not name:
        return
    exits = {step: "" for step in hunt_loop.exits_of(text)}
    if direction and _ANKH_HERE and _ANKH_HERE != name:
        route_graph.save_room(_ANKH_HERE, {direction: name})
    route_graph.save_room(name, exits)
    parsed = room_map.room_from_block(text)
    if parsed:
        room_map.save_rooms([parsed])
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute("SELECT location_id FROM dbo.location WHERE name = ?", name[:180])
        row = cur.fetchone()
        if not row:
            return
        shop = ankh_shop_match(text)
        cur.execute("SELECT x, y FROM dbo.location_map WHERE location_id = ?", row[0])
        existing = cur.fetchone()
        x = shop["x"] if shop else (existing[0] if existing else None)
        y = shop["y"] if shop else (existing[1] if existing else None)
        kind = shop["kind"] if shop else None
        cur.execute(
            """
            MERGE dbo.location_map AS t
            USING (SELECT ? AS location_id) AS s
            ON t.location_id = s.location_id
            WHEN MATCHED THEN UPDATE SET
                map_name = ?, x = ?, y = ?, kind = COALESCE(?, t.kind),
                source_url = ?, image_url = ?, updated_at = sysdatetime()
            WHEN NOT MATCHED THEN INSERT
                (location_id, map_name, x, y, kind, source_url, image_url)
                VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            row[0],
            "Ankh-Morpork",
            x,
            y,
            kind,
            ANKH_SOURCE,
            ANKH_IMAGE,
            row[0],
            "Ankh-Morpork",
            x,
            y,
            kind,
            ANKH_SOURCE,
            ANKH_IMAGE,
        )
        con.commit()
    _ANKH_HERE = name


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
    clear_send_stop()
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
    if route == "Ankh" or name == "Ankh":
        save_ankh_room(current_room())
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
    clear_send_stop()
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
                if PLAN["route"] == "Ankh" or PLAN["hunt"] == "Ankh":
                    save_ankh_room(room, cmd)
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


MOVE_LOCK = threading.Lock()
_move_overlay = {
    "pack_at": -1,
    "inv_at": -1,
    "vault_at": -1,
    "parts": {},
    "carried": None,
    "purse": None,
    "vault": {},
}
MOVE_ERROR = re.compile(
    r"cannot find|no match|won't fit|will not fit|cannot put|can't put|is closed|"
    r"too heavy|doesn't fit|does not fit|what\?|you are not|get kicked|doesn't work",
    re.I,
)


def take_command(item: str, source: str) -> str:
    """Saddlebags are reached with retrieve. Other containers use get."""
    if source == "saddlebags":
        return "retrieve " + item + " from dobin"
    return "get " + item + " from " + source


def place_command(item: str, dest: str) -> str:
    """Saddlebags are filled with stash. Other containers use put."""
    if dest == "saddlebags":
        return "stash " + item + " in dobin"
    return "put " + item + " in " + dest


def move_command_list(name: str, source: str, dest: str) -> list[str]:
    item = (name or "").strip()
    source = (source or "").strip()
    dest = (dest or "").strip()
    if source == "scabbards":
        source = "scabbard"
    if dest == "scabbards":
        dest = "scabbard"
    if source == "saddlebag":
        source = "saddlebags"
    if dest == "saddlebag":
        dest = "saddlebags"
    if not item or not dest or source == dest:
        return []
    if source in ("wearing", "under"):
        if dest == "carried":
            return ["remove " + item]
        return ["remove " + item, place_command(item, dest)]
    if source in ("", "carried"):
        if dest == "carried":
            return []
        return [place_command(item, dest)]
    if source == "purse":
        if dest in ("carried", "purse"):
            return []
        return [place_command(item, dest)]
    if dest in ("carried", "purse"):
        if not source:
            return []
        return [take_command(item, source)]
    return [take_command(item, source), place_command(item, dest)]


def wait_queued_reply(cmd: str, start: int, timeout: float = 12.0) -> str:
    """Wait until one queued command has echoed and the reply has gone quiet."""
    deadline = time.time() + timeout
    marker = ">> " + repr(cmd)
    alt = '>> "' + cmd + '"'
    while time.time() < deadline:
        text = console_text()
        at = text.find(marker, start)
        if at < 0:
            at = text.find(alt, start)
        if at >= 0:
            tail = text[at:]
            reply = tail.split("\n", 1)[1] if "\n" in tail else ""
            if re.search(r"(?m)^>", reply):
                return tail
        time.sleep(0.05)
    return ""


def reply_failed(reply: str, verb: str) -> bool:
    plain = ANSI.sub("", reply or "")
    if not plain or MOVE_ERROR.search(plain):
        return True
    low = plain.lower()
    if verb == "get" and "you get" not in low:
        return True
    if verb == "put" and "you put" not in low:
        return True
    if verb == "retrieve" and "you retrieve" not in low:
        return True
    if verb == "stash" and "you stash" not in low:
        return True
    if verb == "remove" and "you remove" not in low and "you stop using" not in low:
        return True
    return False


def move_reply_text(reply: str) -> str:
    """Plain game lines from one move reply, without the echo or prompt."""
    plain = ANSI.sub("", reply or "").replace("\r", "")
    kept = []
    for line in plain.splitlines():
        text = line.strip()
        if not text or text.startswith(">>") or text == ">" or text.startswith("> "):
            if text.startswith("> ") and text[2:].strip():
                kept.append(text[2:].strip())
            continue
        kept.append(text)
    return " ".join(kept).strip()


def item_matches(listed: str, name: str) -> bool:
    left = vault_get_name(listed).lower()
    right = vault_get_name(name).lower()
    return bool(left and right and (left == right or left.endswith(" " + right) or right.endswith(" " + left)))


def rewrite_contents_line(line: str, name: str, add: bool) -> str:
    stripped = line.strip()
    prefix = ""
    contents = stripped
    for marker in ("contains:", "full with:"):
        at = stripped.lower().find(marker)
        if at >= 0:
            prefix = stripped[: at + len(marker)]
            contents = stripped[at + len(marker):].strip()
            break
    items = split_vault_items(contents)
    if add:
        if not any(item_matches(item, name) for item in items):
            items.append(name)
    else:
        items = [item for item in items if not item_matches(item, name)]
    if not items:
        return ""
    if len(items) == 1:
        listed = items[0]
    elif len(items) == 2:
        listed = items[0] + " and " + items[1]
    else:
        listed = ", ".join(items[:-1]) + " and " + items[-1]
    indent = line[: len(line) - len(line.lstrip())] or "  "
    if prefix:
        return indent + prefix + " " + listed + "."
    return indent + listed + "."


def contents_block(lines: list[str], start: int) -> tuple[str, int]:
    """Join one contents line with the wrapped lines that belong to it."""
    chunk = [lines[start]]
    index = start + 1
    while index < len(lines):
        nxt = lines[index]
        low = nxt.lower()
        if not nxt.strip():
            break
        if "contains:" in low or "full with:" in low:
            break
        if nxt[:1] not in (" ", "\t"):
            break
        chunk.append(nxt)
        index += 1
    return " ".join(part.strip() for part in chunk if part.strip()), index


def edit_store_body(body: str, name: str, add: bool, holder: str = "") -> str:
    if not holder and " ".join(str(body or "").split()).strip().rstrip(".").lower() in ("", "nothing carried"):
        items = [name.strip()] if add and name.strip() else []
        return format_carried_items(items)
    lines = str(body or "").splitlines()
    out = []
    changed = False
    index = 0
    while index < len(lines):
        line = lines[index]
        low = line.lower()
        starts = "contains:" in low or "full with:" in low or (line[:1] in (" ", "\t") and bool(line.strip()))
        if not starts:
            out.append(line)
            index += 1
            continue
        joined, nxt = contents_block(lines, index)
        belongs = True
        if holder in ("scabbard", "belt loop") and "contains:" in joined.lower() and holder not in joined.lower():
            belongs = False
        if belongs and not changed:
            rewritten = rewrite_contents_line(joined_contents(joined), name, add)
            changed = True
            if rewritten:
                out.append(rewritten)
        else:
            out.extend(lines[index:nxt])
        index = nxt
    if add and not changed:
        kept = "\n".join(line.rstrip() for line in lines).strip()
        if kept and not kept.startswith("No "):
            return kept + "\n  It contains: " + name + "."
        return "  It contains: " + name + "."
    if not add and not changed:
        return str(body or "").strip()
    return "\n".join(out).strip()


def apply_move_overlay(text: str, panels: dict) -> None:
    pack_at = max(
        latest_echo_at(text, container_commands(text)),
        latest_echo_at(text, ("stats",)),
    )
    inv_at = latest_echo_at(text, INV_COMMANDS)
    with MOVE_LOCK:
        if pack_at > int(_move_overlay["pack_at"]):
            _move_overlay["parts"] = {}
            _move_overlay["pack_at"] = pack_at
        if inv_at > int(_move_overlay["inv_at"]):
            _move_overlay["carried"] = None
            _move_overlay["purse"] = None
            _move_overlay["inv_at"] = inv_at
        parts = dict(_move_overlay["parts"])
        carried = _move_overlay["carried"]
        purse = _move_overlay["purse"]
        vault = dict(_move_overlay["vault"])
    for key, body in parts.items():
        panels.setdefault("packParts", {})[key] = body
        panels.setdefault("packHtml", {})[key] = (
            format_carried_html(body) if key == "carried" else format_container_html(body, "scabbard" if key == "scabbards" else key)
        )
    if carried is not None:
        panels.setdefault("packParts", {})["carried"] = carried
        panels.setdefault("packHtml", {})["carried"] = format_carried_html(carried)
    if purse is not None:
        panels.setdefault("packParts", {})["purse"] = purse
        panels.setdefault("packHtml", {})["purse"] = format_container_html(purse, "purse")
    if vault:
        for vault_id, body in vault.items():
            panels.setdefault("vaultParts", {})[vault_id] = body
            store = ""
            meta = (panels.get("vaultMeta") or {}).get(vault_id) or {}
            store = meta.get("store") or ""
            panels.setdefault("vaultHtml", {})[vault_id] = format_vault_html(body, store)


def run_item_move(name: str, source: str, dest: str) -> dict:
    commands = move_command_list(name, source, dest)
    if not commands:
        return {"ok": False, "message": "That move is not available."}
    panels = hover_panels(console_text())
    start = len(console_text())
    for command in commands:
        queued = queue_command(command)
        if not queued.get("ok"):
            return queued
        reply = wait_queued_reply(command, start)
        start = len(console_text())
        if command.startswith("stash "):
            verb = "stash"
            tries = 0
            while "don't feel up to stashing anything" in ANSI.sub("", reply or "").lower() and tries < 8:
                tries += 1
                time.sleep(10)
                queued = queue_command(command)
                if not queued.get("ok"):
                    return queued
                reply = wait_queued_reply(command, start)
                start = len(console_text())
        elif command.startswith("retrieve "):
            verb = "retrieve"
        elif command.startswith("put "):
            verb = "put"
        elif command.startswith("remove "):
            verb = "remove"
        else:
            verb = "get"
        if reply_failed(reply, verb):
            detail = move_reply_text(reply) or "The move failed."
            return {"ok": False, "message": detail}
    source_key = "scabbards" if source in ("scabbard", "belt loop", "scabbards") else source
    dest_key = "scabbards" if dest in ("scabbard", "belt loop", "scabbards") else dest
    with MOVE_LOCK:
        _move_overlay["pack_at"] = latest_echo_at(console_text(), container_commands(console_text()))
        _move_overlay["inv_at"] = latest_echo_at(console_text(), INV_COMMANDS)
        if source_key == "carried":
            body = str((panels.get("packParts") or {}).get("carried") or _move_overlay.get("carried") or "")
            _move_overlay["carried"] = edit_store_body(body, name, False)
        elif source_key == "purse":
            body = str((panels.get("packParts") or {}).get("purse") or "")
            _move_overlay["purse"] = edit_store_body(body, name, False)
        elif source_key in (panels.get("packParts") or {}):
            body = str(_move_overlay["parts"].get(source_key) or panels["packParts"].get(source_key) or "")
            _move_overlay["parts"][source_key] = edit_store_body(body, name, False, source)
        if dest_key == "carried":
            body = str(_move_overlay.get("carried") or (panels.get("packParts") or {}).get("carried") or "")
            _move_overlay["carried"] = edit_store_body(body, name, True)
        elif dest_key == "purse":
            body = str(_move_overlay.get("purse") or (panels.get("packParts") or {}).get("purse") or "")
            _move_overlay["purse"] = edit_store_body(body, name, True)
        elif dest_key in (panels.get("packParts") or {}):
            body = str(_move_overlay["parts"].get(dest_key) or panels["packParts"].get(dest_key) or "")
            _move_overlay["parts"][dest_key] = edit_store_body(body, name, True, dest)
        vault_meta = panels.get("vaultMeta") or {}
        for vault_id, meta in vault_meta.items():
            store = str((meta or {}).get("store") or "")
            if source == store:
                body = str(_move_overlay["vault"].get(vault_id) or (panels.get("vaultParts") or {}).get(vault_id) or "")
                _move_overlay["vault"][vault_id] = edit_store_body(body, name, False)
            if dest == store:
                body = str(_move_overlay["vault"].get(vault_id) or (panels.get("vaultParts") or {}).get(vault_id) or "")
                _move_overlay["vault"][vault_id] = edit_store_body(body, name, True)
    global _view_key
    _view_key = None
    fresh = hover_panels(console_text())
    return {
        "ok": True,
        "message": "Moved.",
        "packParts": fresh.get("packParts") or {},
        "packHtml": fresh.get("packHtml") or {},
        "packOrder": fresh.get("packOrder") or [],
        "vaultParts": fresh.get("vaultParts") or {},
        "vaultHtml": fresh.get("vaultHtml") or {},
        "invHtml": fresh.get("invHtml") or "",
    }


SEND_STOP = ROOT / "send.stop"


def send_stopped() -> bool:
    return SEND_STOP.exists()


def clear_send_stop() -> None:
    try:
        SEND_STOP.unlink()
    except FileNotFoundError:
        pass


def queue_command(cmd: str) -> dict:
    """Append one emergency command. play_session.py sends it from cmds.txt."""
    if send_stopped():
        return {"ok": False, "message": "Emergency stop is holding commands."}
    text = " ".join(str(cmd).splitlines()).strip()
    if not text:
        text = "[[BLANK]]"
    if text == "[[QUITSESSION]]":
        return {"ok": False, "message": "That command is not allowed here."}
    with CMD_LOCK:
        with CMDS.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")
    return {"ok": True, "message": "Queued: " + text}


def clear_command_queue() -> None:
    """Drop unsent cmds.txt lines. Do not rewrite cmds.txt."""
    (ROOT / "cmds.skip").write_text("skip", encoding="utf-8")


def emergency_stop() -> dict:
    """Stop every command sender and clear the unsent command queue."""
    SEND_STOP.write_text("stop", encoding="utf-8")
    clear_command_queue()
    MAPGO_STOP.write_text("stop", encoding="utf-8")
    ITEMHUNT_STOP.write_text("stop", encoding="utf-8")
    set_fight(busy=False, message="Emergency stop.")
    killed = stop_senders()
    return {"ok": True, "killed": killed, "message": "Emergency stop. Nothing is sending."}


def stop_senders() -> int:
    """Kill mud python writers. Leave play_session.py and spectator.py running."""
    keep = ("play_session.py", "spectator.py", "minimap_stall.py", "exit_stall.py", "_roommap.py")
    killed = 0
    try:
        out = hidden_check_output(
            [
                "powershell",
                "-NoProfile",
                "-WindowStyle",
                "Hidden",
                "-Command",
                "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python' } | ForEach-Object { '{0}`t{1}' -f $_.ProcessId, $_.CommandLine }",
            ]
        )
    except (OSError, subprocess.CalledProcessError):
        out = ""
    for line in out.splitlines():
        pid, _, command = line.partition("\t")
        pid = pid.strip()
        low = command.lower()
        if not pid.isdigit():
            continue
        if any(name in low for name in keep):
            continue
        if "mud" not in low and "_mapgo" not in low and "_qfil" not in low:
            continue
        subprocess.run(
            ["taskkill", "/PID", pid, "/F"],
            capture_output=True,
            text=True,
            creationflags=NO_WINDOW,
        )
        killed += 1
    forget_python_commands()
    return killed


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
        set_fight(message=f"Killing {name}.")
        hunt_loop.send(f"kill {idword}")
        hunt_loop._spec_at = 0
        hunt_loop._spec_stop = False
        hunt_loop._spec_i = 0
        quiet_since = time.time()
        saw_combat = False
        while True:
            if send_stopped():
                set_fight(message="Emergency stop.")
                return
            text = hunt_loop.console()
            low = text[mark:].lower()
            if "your feet run away" in low:
                set_fight(message="Fled. Weapons stay out.")
                return
            if "you cannot attack" in low or "temporary pacifist" in low:
                if not hunt_loop.still_fighting(hunt_loop.console()):
                    if hunt_loop.club_held() or hunt_loop.sabre_held():
                        hunt_loop.sheathe_sabres()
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
    clear_send_stop()
    target = room_target(name)
    if not target:
        return {"ok": False, "message": "Select someone in this room."}
    idword = hunt_loop.prey_id(target)
    if not idword:
        return {"ok": False, "message": "No target."}
    return queue_command("consider " + idword)


def queue_fight(name: str) -> dict:
    """Start one manual fight. Refuse while a hunt writer is already sending."""
    clear_send_stop()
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


def file_stat(path: Path):
    """Stat a session file. Path.stat on the UNC share was about 35ms a call."""
    try:
        return os.stat(path)
    except OSError:
        return None


_SIZE_LOCK = threading.Lock()
_SIZE_HANDLES = {}


def byte_size(path: Path) -> int:
    """Current file size from a kept handle. UNC stat was about 35ms a call."""
    key = str(path)
    with _SIZE_LOCK:
        handle = _SIZE_HANDLES.get(key)
        try:
            if handle is None or handle.closed:
                handle = path.open("rb")
                _SIZE_HANDLES[key] = handle
            handle.seek(0, 2)
            return handle.tell()
        except OSError:
            try:
                if handle is not None:
                    handle.close()
            except OSError:
                pass
            _SIZE_HANDLES[key] = None
            return -1


def _tail_of(text: str, limit: int = 200000) -> str:
    if len(text) <= limit:
        return text
    tail = text[-limit:]
    cut = tail.find("\n")
    return tail[cut + 1 :] if cut >= 0 else tail


def _remember_console(decoded: str, reset: bool) -> None:
    """Keep the new console text without copying the whole log on every read."""
    global _log_gen
    if reset:
        _log_cache["parts"] = [decoded] if decoded else []
        _log_cache["text"] = decoded
        _log_cache["joined"] = _log_cache["size"]
        _log_cache["reset_render"] = True
        seed = decoded[-120000:] if len(decoded) > 120000 else decoded
        if len(decoded) > len(seed):
            cut = seed.find("\n")
            seed = seed[cut + 1 :] if cut >= 0 else seed
        _log_cache["fresh"] = seed
        _log_cache["tail"] = _tail_of(decoded)
    elif decoded:
        _log_cache["parts"].append(decoded)
        _log_cache["joined"] = -1
        _log_cache["fresh"] = str(_log_cache.get("fresh") or "") + decoded
        _log_cache["tail"] = _tail_of(str(_log_cache.get("tail") or "") + decoded)
    _log_gen += 1
    with _LOG_COND:
        _LOG_COND.notify_all()


def _ingest_console_locked() -> None:
    """Read bytes added since the last ingest. Caller holds _LOG_LOCK."""
    file_size = byte_size(LOG)
    if file_size < 0:
        _log_cache["size"] = -1
        _log_cache["text"] = ""
        _log_cache["parts"] = []
        _log_cache["joined"] = -1
        _log_cache["tail"] = ""
        _log_cache["fresh"] = ""
        return
    size = int(_log_cache["size"])
    if file_size == size:
        return
    if size < 0 or file_size < size:
        data = LOG.read_bytes()
        _log_cache["size"] = len(data)
        _remember_console(data.decode("utf-8", errors="replace"), True)
        return
    with LOG.open("rb") as handle:
        handle.seek(size)
        chunk = handle.read()
        # Record the bytes actually read. A size taken before the read can
        # sit behind a write that arrived during the read, and the next
        # poll would append that tail again.
        _log_cache["size"] = handle.tell()
    if chunk:
        _remember_console(chunk.decode("utf-8", errors="replace"), False)


def console_text() -> str:
    """Keep the console in memory and read only the bytes added since last time."""
    with _LOG_LOCK:
        _ingest_console_locked()
        joined = _log_cache.get("joined")
        if joined is None or int(joined) != int(_log_cache["size"]):
            _log_cache["text"] = "".join(_log_cache.get("parts") or [])
            _log_cache["joined"] = _log_cache["size"]
        return str(_log_cache.get("text") or "")


def console_tail(limit: int = 200000) -> str:
    """Recent console text for the live display. Does not join the whole log."""
    with _LOG_LOCK:
        _ingest_console_locked()
        tail = str(_log_cache.get("tail") or "")
    if limit >= len(tail):
        return tail
    return _tail_of(tail, limit)


def console_watch_loop() -> None:
    """Notice new game text immediately and wake the display stream."""
    while True:
        try:
            with _LOG_LOCK:
                before = int(_log_cache["size"])
                _ingest_console_locked()
                changed = int(_log_cache["size"]) != before
            if changed:
                render_log_text("")
        except Exception:
            pass
        time.sleep(0.005)


def start_console_watch() -> None:
    threading.Thread(target=console_watch_loop, daemon=True).start()


DAY_TIME = re.compile(
    r"It is a .{0,90}?\b(morning|afternoon|evening|night|day)\b",
    re.I,
)


def map_is_day(text: str) -> bool:
    """True when the latest outdoor time line is morning, afternoon, or day."""
    span = 40000
    limit = min(len(text), 2000000)
    while True:
        tail = text[-span:] if len(text) > span else text
        plain = ANSI.sub("", tail.replace("\r", ""))
        hits = DAY_TIME.findall(plain)
        if hits:
            return hits[-1].lower() in ("morning", "afternoon", "day")
        if span >= limit:
            return False
        span = min(limit, span * 2)


_pending_cache = {"key": None, "value": []}


def pending_commands() -> list[str]:
    """Commands written to cmds.txt that the console has not echoed yet."""
    cmd_size = byte_size(CMDS)
    log_size = byte_size(LOG)
    if cmd_size < 0:
        cmd_size = 0
    if log_size < 0:
        log_size = 0
    cache_key = (cmd_size, log_size)
    with CMD_VIEW_LOCK:
        if _pending_cache["key"] == cache_key:
            return list(_pending_cache["value"])
        if cmd_size <= 0 and not CMDS.exists():
            _pending_cache["key"] = cache_key
            _pending_cache["value"] = []
            return []
        size = cmd_size
        if _cmd_cursor["size"] is None or size < _cmd_cursor["size"]:
            _cmd_cursor["size"] = size
            _cmd_cursor["lines"] = []
            _cmd_cursor["console_from"] = len(console_text())
            _pending_cache["key"] = cache_key
            _pending_cache["value"] = []
            return []
        if size > _cmd_cursor["size"]:
            with CMDS.open("rb") as handle:
                handle.seek(_cmd_cursor["size"])
                chunk = handle.read().decode("utf-8", errors="replace")
            _cmd_cursor["size"] = size
            console_now = console_text()
            for line in chunk.splitlines():
                cmd = line.strip()
                if cmd and cmd != "[[QUITSESSION]]":
                    _cmd_cursor["lines"].append(
                        {"cmd": cmd, "mark": len(console_now), "blanks": 0}
                    )
        raw = console_text()
        # Match echoes in command order from the console position at spectator
        # start. The echo often lands before cmds.txt is noticed, so a search
        # that starts at that later mark leaves the command stuck on screen.
        pos = int(_cmd_cursor["console_from"] or 0)
        queued = []
        for item in _cmd_cursor["lines"]:
            cmd = item["cmd"] if isinstance(item, dict) else item
            mark = item["mark"] if isinstance(item, dict) else 0
            blanks = item["blanks"] if isinstance(item, dict) else 0
            if cmd == "[[BLANK]]":
                markers = (">> ''", '>> ""')
            else:
                shown = "********" if cmd == "********" else cmd
                markers = (f">> {shown!r}", f'>> "{shown}"')
            found = -1
            for marker in markers:
                at = raw.find(marker, pos)
                if at >= 0 and (found < 0 or at < found):
                    found = at
            queued.append(({"cmd": cmd, "mark": mark, "blanks": blanks}, found))
            if found >= 0:
                pos = found + 1
        # A play-session restart skips commands already sitting in cmds.txt.
        # Those skipped commands never echo. Once a later command has echoed,
        # the skipped ones are no longer waiting and must leave the screen.
        last_echoed = -1
        for index, (_item, found) in enumerate(queued):
            if found >= 0:
                last_echoed = index
        still = [
            item
            for index, (item, found) in enumerate(queued)
            if found < 0 and index > last_echoed
        ]
        _cmd_cursor["lines"] = still
        value = [item["cmd"] for item in still if item["cmd"] not in ("[[BLANK]]", "stats")]
        _pending_cache["key"] = cache_key
        _pending_cache["value"] = value
        return list(value)


_log_view = {"key": None, "body": None}
_LOG_VIEW_LOCK = threading.Lock()


def live_log() -> dict:
    """Log and vitals for the current console, without waiting on hover panels."""
    size = byte_size(LOG)
    key = size if size >= 0 else None
    with _LOG_VIEW_LOCK:
        if key == _log_view["key"] and _log_view["body"] is not None:
            body = dict(_log_view["body"])
        else:
            raw = console_tail() if key else ""
            summary = fight_summary(raw)
            body = {
                "log": render_log_text(""),
                "fight": summary["fight"],
                "tone": summary["tone"],
                "hp_pct": summary["hp_pct"],
                "gp_pct": summary["gp_pct"],
                "hp": summary["hp"],
                "hp_max": summary["hp_max"],
                "gp": summary["gp"],
                "gp_max": summary["gp_max"],
                "xp": summary["xp"],
                "burden_pct": burden_percent(raw),
                "exits": current_exits(raw),
                "street": cheap_street(raw),
                "vaultHere": current_vault(raw),
                "day": map_is_day(raw),
                "people": room_people(raw),
            "fighting": hunt_loop.still_fighting(raw[-30000:]),
            "tellSeq": tell_seq(),
            "tellAlertSeq": tell_alert_seq(),
            "statsPending": bool(_hover_snap.get("pending")),
        }
            _log_view["key"] = key
            _log_view["body"] = body
            body = dict(body)
    held = _view_body or {}
    if held.get("panels") is not None:
        body["panels"] = held["panels"]
    for field in ("map", "map_stamp", "map_path", "map_mark", "statsPending"):
        if field in held:
            body[field] = held[field]
    body["statsPending"] = bool(_hover_snap.get("pending"))
    return body


def live_view() -> dict:
    """Render the log once per console change. SSE clients share that result."""
    global _view_key, _view_body, _view_seq
    size = byte_size(LOG)
    if size >= 0:
        key = (size, tell_seq())
    else:
        key = None
    with VIEW_LOCK:
        if key == _view_key and _view_body is not None:
            return _view_body
        raw = console_text() if key else ""
        arm_speedwalk_map(raw)
        map_path = daftjunk_minimap.advance(raw)
        summary = fight_summary(raw)
        map_stamp = daftjunk_minimap.stamp(raw)
        # The exit watcher reads this file. Write it before hover panels, which
        # can take many seconds and otherwise leave the marker one room behind.
        fix = daftjunk_minimap.locate(raw)
        try:
            (ROOT / "map-fix.json").write_text(
                json.dumps({
                    "room_id": fix.get("room_id") or "",
                    "name": fix.get("name") or "",
                    "stamp": map_stamp or "",
                }),
                encoding="utf-8",
            )
        except OSError:
            pass
        body = {
            "log": render_log_text(""),
            "fight": summary["fight"],
            "tone": summary["tone"],
            "hp_pct": summary["hp_pct"],
            "gp_pct": summary["gp_pct"],
            "hp": summary["hp"],
            "hp_max": summary["hp_max"],
            "gp": summary["gp"],
            "gp_max": summary["gp_max"],
            "xp": summary["xp"],
            "burden_pct": burden_percent(raw),
            "map": "",
            "map_stamp": map_stamp,
            "map_path": map_path,
            "map_mark": daftjunk_minimap.crop_mark(raw),
            "exits": current_exits(raw),
            "street": current_street(raw),
            "vaultHere": current_vault(raw),
            "day": map_is_day(raw),
            "panels": hover_panels(raw),
            "statsPending": bool(_hover_snap.get("pending")),
            "people": room_people(raw),
            "fighting": hunt_loop.still_fighting(raw[-30000:]),
            "tellSeq": tell_seq(),
            "tellAlertSeq": tell_alert_seq(),
        }
        _view_key = key
        _view_body = body
        _view_seq += 1
        return body


def current_map_fix() -> dict:
    raw = ""
    try:
        raw = console_text()
    except Exception:
        raw = ""
    return daftjunk_minimap.locate(raw)


def map_id_of(fix: dict) -> int | None:
    room_id = fix.get("room_id") or ""
    placed = quow_map.place_of(room_id) if room_id else None
    if placed:
        return int(placed["map_id"])
    image = str(fix.get("image") or "")
    name = Path(image).name.lower() if image else ""
    for map_id, (_label, filename) in quow_map.MAPS.items():
        if filename.lower() == name:
            return int(map_id)
    label = fix.get("map") or ""
    for map_id, (map_label, _filename) in quow_map.MAPS.items():
        if map_label == label or map_label.replace(" ", "_") == label:
            return int(map_id)
    return None


def map_view_of(fix: dict, view: str) -> tuple[int | None, dict | None, bool, str]:
    """Return the map to draw, the city anchor, whether a swap exists, and the view."""
    building_id = map_id_of(fix)
    anchor = quow_map.city_anchor(fix.get("room_id") or "") if fix.get("room_id") else None
    can_swap = bool(
        anchor
        and building_id is not None
        and building_id not in quow_map.OUTDOOR_MAPS
    )
    if view == "city" and can_swap and anchor:
        return int(anchor["map_id"]), anchor, True, "city"
    return building_id, anchor, can_swap, "building"


def fullmap_image_path(fix: dict, view: str = "building") -> Path | None:
    map_id, _anchor, _can, shown = map_view_of(fix, view)
    if shown == "building":
        image = fix.get("image") or ""
        if image and Path(image).exists():
            return Path(image)
    if map_id is None:
        label = fix.get("map") or ""
        for candidate, (name, _filename) in quow_map.MAPS.items():
            if name == label:
                map_id = int(candidate)
                break
    if map_id is None:
        return None
    path = quow_map.image_path(map_id)
    return path if path.exists() else None


def fullmap_state(view: str = "building") -> dict:
    fix = current_map_fix()
    map_id, anchor, can_swap, shown = map_view_of(fix, view)
    image = fullmap_image_path(fix, shown)
    width = height = 0
    if image:
        try:
            from PIL import Image
            with Image.open(image) as picture:
                width, height = picture.size
        except Exception:
            width = height = 0
    here = None
    if shown == "city" and anchor:
        here = {
            "room_id": anchor.get("room_id") or "",
            "name": anchor.get("name") or "",
            "x": int(anchor["x"]),
            "y": int(anchor["y"]),
        }
    elif fix.get("x") is not None and fix.get("y") is not None:
        here = {
            "room_id": fix.get("room_id") or "",
            "name": fix.get("name") or "",
            "x": int(fix["x"]),
            "y": int(fix["y"]),
        }
    rooms = quow_map.rooms_on_map(map_id) if map_id is not None else []
    hunts = []
    try:
        hunts = _mapgo.hunts_starting_here(fix, fix.get("room") or "")
    except Exception:
        hunts = []
    map_name = quow_map.map_name(map_id) if map_id is not None else (fix.get("map") or "")
    return {
        "map": map_name,
        "map_id": map_id,
        "stamp": f"{fix.get('map')}:{fix.get('x')}:{fix.get('y')}",
        "width": width,
        "height": height,
        "here": here,
        "rooms": rooms,
        "hunts": hunts,
        "running": map_walker_running(),
        "can_swap": can_swap,
        "view": shown,
        "building_map": fix.get("map") or "",
        "city_map": (anchor or {}).get("map") or "",
    }


def fullmap_path(room_id: str) -> dict:
    fix = current_map_fix()
    start_id = fix.get("room_id") or ""
    dest = quow_map.place_of(room_id) if room_id else None
    if not start_id:
        return {"ok": False, "message": "Current room is not placed on the Quow map.", "steps": []}
    if not dest:
        return {"ok": False, "message": "That room is not on the Quow map.", "steps": []}
    steps = quow_map.shortest_path(start_id, room_id)
    if steps is None:
        return {"ok": False, "message": "No path from here to that room.", "steps": []}
    return {
        "ok": True,
        "message": dest.get("name") or "",
        "steps": steps,
        "name": dest.get("name") or "",
    }


def itemhunt_progress() -> str:
    """Shop count while an item hunt is walking."""
    path = ROOT / "itemhunt.log"
    if not path.exists():
        return ""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    total = 0
    seen = 0
    for line in lines:
        started = re.match(r"ITEM HUNT .+ shops=(\d+)$", line)
        if started:
            total = int(started.group(1))
            seen = 0
            continue
        if line.startswith("SHOP "):
            seen += 1
    tail = "\n".join(lines[-8:])
    if "DONE" in tail or "FAULT" in tail or "HALT" in tail:
        return ""
    if total <= 0:
        return "Item hunt"
    shown = seen if seen else 1
    if shown > total:
        shown = total
    return f"Item hunt {shown}/{total}"


def map_walker_running() -> bool:
    """True only while the map walker process named by its pid file is alive."""
    return pidfile_alive("mapgo.pid") or pidfile_alive("itemhunt.pid")


def stop_map_walker() -> dict:
    MAPGO_STOP.write_text("stop", encoding="utf-8")
    ITEMHUNT_STOP.write_text("stop", encoding="utf-8")
    killed = 0
    try:
        out = hidden_check_output(
            [
                "powershell",
                "-NoProfile",
                "-WindowStyle",
                "Hidden",
                "-Command",
                "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python' -and ($_.CommandLine -match '_mapgo.py' -or $_.CommandLine -match 'item_hunt.py') } | ForEach-Object { $_.ProcessId }",
            ]
        )
    except (OSError, subprocess.CalledProcessError):
        out = ""
    for line in out.splitlines():
        pid = line.strip()
        if not pid.isdigit():
            continue
        subprocess.run(
            ["taskkill", "/PID", pid, "/F"],
            capture_output=True,
            text=True,
            creationflags=NO_WINDOW,
        )
        killed += 1
    forget_python_commands()
    return {"ok": True, "running": False, "message": "Map walker stopped." if killed else "Map closed."}


def start_map_walker(body: dict) -> dict:
    mode = str(body.get("mode") or "").strip().lower()
    room_id = str(body.get("room_id") or "").strip()
    hunt = str(body.get("hunt") or "").strip()
    if mode not in ("speedwalk", "hunt", "route", "survey", "itemhunt"):
        return {"ok": False, "running": False, "message": "Choose a map mode first."}
    clear_send_stop()
    if hunt_walker_running() or map_walker_running():
        return {"ok": False, "running": map_walker_running(), "message": "Another hunt or survey walker is already running."}
    if mode == "itemhunt":
        items = str(body.get("items") or "").strip()
        if not items:
            return {"ok": False, "running": False, "message": "Enter the item names, comma separated."}
        if ITEMHUNT_STOP.exists():
            ITEMHUNT_STOP.unlink()
        if MAPGO_STOP.exists():
            MAPGO_STOP.unlink()
        visited = ROOT / "item-hunt-visited.json"
        if visited.exists():
            visited.unlink()
        subprocess.Popen(
            [MAPGO_PY, "-u", str(ITEMHUNT), "run", items],
            cwd=str(ROOT),
            creationflags=NO_WINDOW,
        )
        return {"ok": True, "running": True, "message": "Started item hunt."}
    if mode in ("speedwalk", "hunt"):
        path = fullmap_path(room_id)
        if not path.get("ok"):
            return {"ok": False, "running": False, "message": path.get("message") or "No path."}
        arg = room_id
    elif mode == "route":
        if not hunt:
            return {"ok": False, "running": False, "message": "Choose a hunt that starts here."}
        here = _mapgo.hunts_starting_here()
        if hunt not in here:
            return {"ok": False, "running": False, "message": "That hunt does not start in this room."}
        arg = hunt
    else:
        arg = ""
    if MAPGO_STOP.exists():
        MAPGO_STOP.unlink()
    cmd = [MAPGO_PY, "-u", str(MAPGO), mode]
    if arg:
        cmd.append(arg)
    subprocess.Popen(cmd, cwd=str(ROOT), creationflags=NO_WINDOW)
    return {"ok": True, "running": True, "message": f"Started {mode}."}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/minimap.png"):
            raw = ""
            query = parse_qs(urlparse(self.path).query)
            stamp = (query.get("v") or [""])[0]
            # A stamp already names the crop. Do not re-read placement for it.
            if not stamp:
                try:
                    raw = console_text()
                except Exception:
                    raw = ""
            data = daftjunk_minimap.crop_stamp(raw, stamp)
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if self.path.startswith("/fullmap.png"):
            query = parse_qs(urlparse(self.path).query)
            view = (query.get("view") or ["building"])[0]
            fix = current_map_fix()
            image = fullmap_image_path(fix, view)
            data = image.read_bytes() if image else b""
            self.send_response(200 if data else 404)
            self.send_header("Content-Type", "image/png")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if self.path.startswith("/fullmap/running"):
            payload = {"running": map_walker_running()}
            data = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if self.path.startswith("/fullmap/path"):
            query = parse_qs(urlparse(self.path).query)
            room_id = (query.get("room_id") or [""])[0]
            try:
                payload = fullmap_path(room_id)
            except Exception as err:
                payload = {"ok": False, "message": str(err) or "Path check failed.", "steps": []}
            data = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if self.path.startswith("/fullmap"):
            query = parse_qs(urlparse(self.path).query)
            view = (query.get("view") or ["building"])[0]
            try:
                payload = fullmap_state(view)
            except Exception as err:
                payload = {"map": "", "rooms": [], "hunts": [], "here": None, "message": str(err)}
            data = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if self.path.startswith("/tells"):
            query = parse_qs(urlparse(self.path).query)
            since_text = (query.get("since") or ["0"])[0]
            since = int(since_text) if str(since_text).isdigit() else 0
            data = json.dumps(tell_payload(since)).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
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
            last_sig = None
            last_size = None
            try:
                while True:
                    size = byte_size(LOG)
                    if size < 0:
                        size = 0
                    mtime = size
                    # Fight text has to reach the screen before hover, map, and
                    # panel work. Those rebuilds were holding the log for seconds.
                    step = hunt_progress()
                    if size != last_size:
                        packet = live_log()
                        packet["plan"] = plan_state()
                        packet["fightjob"] = fight_state()
                        packet["huntstep"] = step
                        encoded = json.dumps(packet)
                        if encoded != last:
                            self.wfile.write(f"data: {encoded}\n\n".encode("utf-8"))
                            self.wfile.flush()
                            last = encoded
                        last_size = size
                    sig = (
                        size,
                        mtime,
                        _view_seq,
                        tell_seq(),
                        plan_state().get("message"),
                        fight_state().get("busy") if isinstance(fight_state(), dict) else fight_state(),
                        step,
                        tuple(pending_commands()),
                    )
                    if sig != last_sig:
                        packet = live_log()
                        packet["plan"] = plan_state()
                        packet["fightjob"] = fight_state()
                        packet["huntstep"] = step
                        packet["pending"] = pending_commands()
                        encoded = json.dumps(packet)
                        if encoded != last:
                            self.wfile.write(f"data: {encoded}\n\n".encode("utf-8"))
                            self.wfile.flush()
                            last = encoded
                        last_sig = sig
                        last_size = size
                    with _LOG_COND:
                        seen = _log_gen
                    if seen == _log_gen:
                        with _LOG_COND:
                            _LOG_COND.wait(0.02)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError, OSError):
                return
            return
        data = PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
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
        if self.path.startswith("/stop"):
            payload = emergency_stop()
        elif self.path.startswith("/cmd"):
            # A typed command is the user asking to send again.
            clear_send_stop()
            payload = queue_command(str(body.get("cmd", "")))
        elif self.path.startswith("/plan/start"):
            payload = start_hunt(str(body.get("name", "")))
        elif self.path.startswith("/plan/key"):
            payload = plan_key(str(body.get("code", "")))
        elif self.path.startswith("/consider"):
            payload = queue_consider(str(body.get("name", "")))
        elif self.path.startswith("/fight"):
            payload = queue_fight(str(body.get("name", "")))
        elif self.path.startswith("/move"):
            payload = run_item_move(
                str(body.get("name", "")),
                str(body.get("source", "")),
                str(body.get("dest", "")),
            )
        elif self.path.startswith("/fullmap/go"):
            payload = start_map_walker(body)
        elif self.path.startswith("/fullmap/cancel"):
            payload = stop_map_walker()
        elif self.path.startswith("/minimap/missing"):
            import minimap_stall

            minimap_stall.note_client(bool(body.get("missing")))
            payload = {"ok": True}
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
    start_console_watch()
    start_hover_watch()
    start_tell_watch()
    start_view_watch()
    start_minimap_stall()
    start_exit_stall()
    DualServer(("::", PORT), Handler).serve_forever()
