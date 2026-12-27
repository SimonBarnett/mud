import subprocess
import time

script = r'''
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$root = [System.Windows.Automation.AutomationElement]::RootElement
$cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, "disc")
$win = $root.FindFirst([System.Windows.Automation.TreeScope]::Children, $cond)
if (-not $win) { Write-Output "NO_WINDOW"; exit 1 }
Write-Output ("WINDOW " + $win.Current.Name)
$btnCond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Button)
$buttons = $win.FindAll([System.Windows.Automation.TreeScope]::Descendants, $btnCond)
$names = @()
foreach ($b in $buttons) { $names += $b.Current.Name }
Write-Output ("BUTTONS " + ($names -join " | "))
$connects = @()
foreach ($b in $buttons) {
  if ($b.Current.Name -eq "Connect") { $connects += $b }
}
Write-Output ("CONNECT_COUNT " + $connects.Count)
if ($connects.Count -lt 1) { exit 2 }
# Agent Connect is the later Connect button when the play session is already connected.
$target = $connects[$connects.Count - 1]
$invoke = $target.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern)
$invoke.Invoke()
Write-Output "CLICKED"
'''

r = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True)
print(r.stdout)
print(r.stderr)
print("exit", r.returncode)
