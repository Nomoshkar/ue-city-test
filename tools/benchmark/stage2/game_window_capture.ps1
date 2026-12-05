param(
  [Parameter(Mandatory=$true)][string]$Out,
  [int]$GamePid = 26444,
  [switch]$Resize
)
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class GameWin {
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT rect);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr hWnd, out RECT rect);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hWnd, IntPtr hdcBlt, uint nFlags);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr hWnd, IntPtr after, int x, int y, int cx, int cy, uint flags);
  [DllImport("user32.dll")] public static extern int GetWindowLong(IntPtr hWnd, int index);
  [DllImport("user32.dll")] public static extern int SetWindowLong(IntPtr hWnd, int index, int value);
  public struct RECT { public int Left, Top, Right, Bottom; }
}
'@
$p = Get-Process -Id $GamePid -ErrorAction Stop
$h = $p.MainWindowHandle
if ($Resize) {
  # WS_POPUP | WS_VISIBLE | WS_CLIPSIBLINGS | WS_CLIPCHILDREN
  $style = 0x80000000 -bor 0x10000000 -bor 0x04000000 -bor 0x02000000
  [void][GameWin]::SetWindowLong($h, -16, $style)
  [void][GameWin]::SetWindowPos($h, [IntPtr]::Zero, 0, 0, 2560, 1440,
    ([uint32]0x0020 -bor [uint32]0x0040 -bor [uint32]0x0004))
  Start-Sleep -Seconds 3
}
$r = New-Object GameWin+RECT; [void][GameWin]::GetWindowRect($h, [ref]$r)
$c = New-Object GameWin+RECT; [void][GameWin]::GetClientRect($h, [ref]$c)
$w = $r.Right - $r.Left; $ht = $r.Bottom - $r.Top
$bmp = New-Object System.Drawing.Bitmap($w, $ht)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$hdc = $g.GetHdc()
$ok = [GameWin]::PrintWindow($h, $hdc, 2)
$g.ReleaseHdc($hdc); $g.Dispose()
$dir = Split-Path -Parent $Out
if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
"CAPTURED ok=$ok window=${w}x${ht} client=$($c.Right-$c.Left)x$($c.Bottom-$c.Top) -> $Out"
