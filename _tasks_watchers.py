import subprocess
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_watch_|_deploy_disc|_crash_|python') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("PROCS")
print(r.stdout)
r2 = subprocess.run(
    ["schtasks", "/Query", "/FO", "LIST", "/V"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
# print only tasks that ran today around 19:
lines = (r2.stdout or "").splitlines()
block = []
hits = []
for line in lines + [""]:
    if line.startswith("TaskName:") or line.startswith("Folder:"):
        if block:
            blob = "\n".join(block)
            if "19:" in blob or "Last Run Time" in blob:
                hits.append(blob)
        block = [line]
    else:
        block.append(line)
print("TASK HITS", len(hits))
for blob in hits:
    if "Last Run Time:" in blob and ("26/12/2026 19:" in blob or "12/26/2026 19:" in blob or "2026-12-26 19:" in blob or "19:1" in blob or "19:2" in blob):
        # keep short
        keep = [ln for ln in blob.splitlines() if ln.startswith(("TaskName:", "Last Run Time:", "Next Run Time:", "Status:", "Task To Run:"))]
        print("\n".join(keep))
        print("---")
