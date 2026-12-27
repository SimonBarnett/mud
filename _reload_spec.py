"""Reload the disc spectator pane. Does not send a MUD command."""
import subprocess
import time

script = r"""
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class F {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int n);
}
"@
$p = Get-Process disc | Select-Object -First 1
[F]::ShowWindow($p.MainWindowHandle, 9) | Out-Null
[F]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
Start-Sleep -Milliseconds 300
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.SendKeys]::SendWait('{F5}')
Write-Output 'SENT F5'
"""
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", script],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r.stdout)
print(r.stderr)
time.sleep(2)
