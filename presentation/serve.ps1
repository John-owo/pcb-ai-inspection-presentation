# Offline local web server for the deck (Windows PowerShell 5.1+, no installs, no internet).
# Serves this folder at http://localhost:8765/ so the in-browser AI demo can load its model.
# Requests are handled concurrently (runspace pool), so a paused video stream never blocks other files.
# Usage:  powershell -NoProfile -ExecutionPolicy Bypass -File serve.ps1 [-Port 8765] [-NoBrowser]
# Stop with Ctrl+C or by closing the window.
param([int]$Port = 8765, [switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path $PSScriptRoot).Path

$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://localhost:$Port/")
try { $listener.Start() } catch {
  Write-Host "Port $Port is busy or blocked. Try: serve.ps1 -Port 8790" -ForegroundColor Yellow; throw }

$handler = {
  param($ctx, $Root)
  $mime = @{ '.html'='text/html; charset=utf-8'; '.css'='text/css; charset=utf-8'; '.js'='text/javascript; charset=utf-8';
    '.mjs'='text/javascript; charset=utf-8'; '.json'='application/json'; '.wasm'='application/wasm'; '.onnx'='application/octet-stream';
    '.png'='image/png'; '.jpg'='image/jpeg'; '.jpeg'='image/jpeg'; '.svg'='image/svg+xml'; '.woff2'='font/woff2';
    '.mp4'='video/mp4'; '.pdf'='application/pdf'; '.txt'='text/plain; charset=utf-8'; '.md'='text/plain; charset=utf-8' }
  $req = $ctx.Request; $res = $ctx.Response
  try {
    $rel = [Uri]::UnescapeDataString($req.Url.AbsolutePath.TrimStart('/'))
    if ($rel -eq '') { $rel = 'index.html' }
    $full = [IO.Path]::GetFullPath([IO.Path]::Combine($Root, $rel))
    if (-not $full.StartsWith($Root, [StringComparison]::OrdinalIgnoreCase) -or -not [IO.File]::Exists($full)) {
      $res.StatusCode = 404; $b = [Text.Encoding]::UTF8.GetBytes('Not found'); $res.OutputStream.Write($b, 0, $b.Length); return
    }
    $ext = [IO.Path]::GetExtension($full).ToLower()
    $res.ContentType = $(if ($mime.ContainsKey($ext)) { $mime[$ext] } else { 'application/octet-stream' })
    $res.Headers.Add('Cache-Control', 'no-cache')
    $res.Headers.Add('Accept-Ranges', 'bytes')
    $fs = [IO.File]::Open($full, 'Open', 'Read', 'ReadWrite')
    try {
      $len = $fs.Length; $start = 0; $end = $len - 1
      $range = $req.Headers['Range']
      if ($range -and $range -match '^bytes=(\d*)-(\d*)$') {
        if ($Matches[1] -ne '') { $start = [int64]$Matches[1] }
        if ($Matches[2] -ne '') { $end = [Math]::Min([int64]$Matches[2], $len - 1) }
        elseif ($Matches[1] -ne '') { $end = [Math]::Min($start + 4MB - 1, $len - 1) }   # serve open-ended ranges in 4 MB chunks
        if ($Matches[1] -eq '' -and $Matches[2] -ne '') { $start = $len - [int64]$Matches[2]; $end = $len - 1 }
        $res.StatusCode = 206
        $res.Headers.Add('Content-Range', "bytes $start-$end/$len")
      }
      $count = $end - $start + 1
      $res.ContentLength64 = $count
      if ($req.HttpMethod -ne 'HEAD') {
        $fs.Position = $start; $buf = New-Object byte[] 262144; $left = $count
        while ($left -gt 0) {
          $n = $fs.Read($buf, 0, [int][Math]::Min($buf.Length, $left)); if ($n -le 0) { break }
          $res.OutputStream.Write($buf, 0, $n); $left -= $n
        }
      }
    } finally { $fs.Close() }
  } catch { } finally { try { $res.OutputStream.Close() } catch { } }
}

$pool = [runspacefactory]::CreateRunspacePool(1, 16); $pool.Open()
$running = New-Object System.Collections.ArrayList
$url = "http://localhost:$Port/index.html"
Write-Host ""
Write-Host "  AI-Powered PCB Visual Inspection - local presentation server" -ForegroundColor Cyan
Write-Host "  Serving $Root"
Write-Host "  Open $url   (F = fullscreen, P = presenter notes)"
Write-Host "  Keep this window open during the talk. Ctrl+C to stop."
Write-Host ""
if (-not $NoBrowser) { Start-Process $url }

try {
  while ($listener.IsListening) {
    $async = $listener.BeginGetContext($null, $null)
    while (-not $async.AsyncWaitHandle.WaitOne(500)) {
      # tidy finished workers while idle
      for ($i = $running.Count - 1; $i -ge 0; $i--) { $w = $running[$i]; if ($w.H.IsCompleted) { try { $w.P.EndInvoke($w.H) } catch { }; $w.P.Dispose(); $running.RemoveAt($i) } }
    }
    $ctx = $listener.EndGetContext($async)
    $ps = [powershell]::Create(); $ps.RunspacePool = $pool
    [void]$ps.AddScript($handler).AddArgument($ctx).AddArgument($Root)
    [void]$running.Add(@{ P = $ps; H = $ps.BeginInvoke() })
  }
} finally { $listener.Stop(); $listener.Close(); $pool.Close() }
