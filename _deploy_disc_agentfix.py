import ctypes
import datetime
import shutil
import subprocess
import time
from ctypes import wintypes
from pathlib import Path

LOG = Path(r"C:\mud\disc-deploy.log")
SRC = Path(r"C:\mud\host\app")
DST = Path(r"C:\mud")
KEEP = ("play_session.py", "spectator.py", "_mapgo.py")


def log(msg):
    line = datetime.datetime.now().strftime("%H:%M:%S") + " " + msg
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line, flush=True)


TH32CS_SNAPPROCESS = 0x00000002


class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("cntUsage", wintypes.DWORD),
        ("th32ProcessID", wintypes.DWORD),
        ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
        ("th32ModuleID", wintypes.DWORD),
        ("cntThreads", wintypes.DWORD),
        ("th32ParentProcessID", wintypes.DWORD),
        ("pcPriClassBase", ctypes.c_long),
        ("dwFlags", wintypes.DWORD),
        ("szExeFile", wintypes.WCHAR * 260),
    ]


kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)


def snapshot():
    snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    entry = PROCESSENTRY32W()
    entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
    rows = []
    ok = kernel32.Process32FirstW(snap, ctypes.byref(entry))
    while ok:
        rows.append((int(entry.th32ProcessID), int(entry.th32ParentProcessID), entry.szExeFile))
        ok = kernel32.Process32NextW(snap, ctypes.byref(entry))
    kernel32.CloseHandle(snap)
    return rows


def command_line(pid):
    r = subprocess.run(
        ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
         "Get-CimInstance Win32_Process -Filter \"ProcessId=" + str(pid) + "\" | Select-Object -ExpandProperty CommandLine"],
        capture_output=True, text=True, errors="replace",
        creationflags=0x08000000,
    )
    return (r.stdout or "").strip()


def find_named(name):
    return [pid for pid, ppid, exe in snapshot() if exe.lower() == name.lower()]


def python_cmds():
    found = []
    for pid, ppid, exe in snapshot():
        if exe.lower() not in ("python.exe", "pythonw.exe"):
            continue
        cmd = command_line(pid)
        found.append((pid, cmd))
    return found


def keepers_alive():
    cmds = python_cmds()
    status = {}
    for needle in KEEP:
        status[needle] = [pid for pid, cmd in cmds if needle.lower() in cmd.lower()]
    return status


def disc_agent():
    rows = snapshot()
    by_pid = {pid: (ppid, exe) for pid, ppid, exe in rows}
    discs = [pid for pid, ppid, exe in rows if exe.lower() == "disc.exe"]
    agents = []
    for pid, ppid, exe in rows:
        if exe.lower() != "grok.exe":
            continue
        # walk parents to disc
        cur = ppid
        for _ in range(6):
            if cur in discs:
                agents.append(pid)
                break
            parent = by_pid.get(cur)
            if not parent:
                break
            cur = parent[0]
    return discs, agents


def click_connect():
    script = r'''
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$root = [System.Windows.Automation.AutomationElement]::RootElement
$cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, "disc")
$win = $root.FindFirst([System.Windows.Automation.TreeScope]::Children, $cond)
if (-not $win) { Write-Output "NO_WINDOW"; exit 1 }
$btnCond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Button)
$buttons = $win.FindAll([System.Windows.Automation.TreeScope]::Descendants, $btnCond)
$connects = @()
foreach ($b in $buttons) {
  if ($b.Current.Name -eq "Connect") { $connects += $b }
}
if ($connects.Count -lt 1) { Write-Output "NO_CONNECT"; exit 2 }
$target = $connects[$connects.Count - 1]
$invoke = $target.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern)
$invoke.Invoke()
Write-Output ("CLICKED " + $connects.Count)
'''
    r = subprocess.run(
        ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", script],
        capture_output=True, text=True, errors="replace",
        creationflags=0x08000000,
    )
    return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()


def main():
    LOG.write_text("", encoding="utf-8")
    log("deploy start")
    before = keepers_alive()
    log("keepers before " + str(before))
    discs, agents = disc_agent()
    log("disc before " + str(discs) + " agents " + str(agents))

    app_dll = (SRC / "disc.dll").read_bytes()
    if "exit=".encode("utf-16le") not in app_dll or "startup resume".encode("utf-16le") not in app_dll:
        log("ABORT published dll missing exit-code check")
        return 2

    log("stop disc")
    subprocess.run(["taskkill", "/IM", "disc.exe", "/F"], capture_output=True, text=True, creationflags=0x08000000)
    for _ in range(20):
        if not find_named("disc.exe"):
            break
        time.sleep(0.25)
    if find_named("disc.exe"):
        log("ABORT disc still running")
        return 3

    for name in ("disc.exe", "disc.dll", "disc.pdb"):
        src = SRC / name
        dst = DST / name
        if not src.exists():
            log("ABORT missing " + str(src))
            return 4
        for attempt in range(8):
            try:
                shutil.copy2(src, dst)
                break
            except OSError as ex:
                log("copy retry " + name + " " + str(ex))
                time.sleep(0.4)
        else:
            log("ABORT copy failed " + name)
            return 5
        log("copied " + name + " " + str(dst.stat().st_size) + " " + datetime.datetime.fromtimestamp(dst.stat().st_mtime).strftime("%H:%M:%S"))

    live = (DST / "disc.dll").read_bytes()
    if "exit=".encode("utf-16le") not in live or "startup resume".encode("utf-16le") not in live:
        log("ABORT live dll missing exit-code check after copy")
        return 6

    log("start disc")
    subprocess.Popen([str(DST / "disc.exe")], cwd=str(DST))
    for _ in range(40):
        if find_named("disc.exe"):
            break
        time.sleep(0.25)
    discs = find_named("disc.exe")
    log("disc started " + str(discs))
    if not discs:
        log("ABORT disc did not start")
        return 7

    agent_pid = None
    for _ in range(30):
        time.sleep(0.5)
        discs, agents = disc_agent()
        if agents:
            agent_pid = agents[0]
            log("agent auto-started pid " + str(agent_pid) + " " + command_line(agent_pid))
            break
    if not agent_pid:
        log("agent not up yet; clicking Connect")
        for attempt in range(15):
            time.sleep(1)
            code, out, err = click_connect()
            log("connect attempt " + str(attempt) + " exit " + str(code) + " " + out + " " + err)
            discs, agents = disc_agent()
            if agents:
                agent_pid = agents[0]
                log("agent up pid " + str(agent_pid) + " " + command_line(agent_pid))
                break
    if not agent_pid:
        log("ABORT agent did not start")
        return 9

    after = keepers_alive()
    log("keepers after " + str(after))
    for needle in KEEP:
        if not after.get(needle):
            log("WARN keeper missing " + needle)

    log("deploy ready agent " + str(agent_pid))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as ex:
        log("ABORT exception " + type(ex).__name__ + " " + str(ex))
        raise
