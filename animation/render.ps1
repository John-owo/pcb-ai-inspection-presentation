# One command: rebuild scene, render 3D frames, composite overlays, encode MP4s + stills.
# Usage:  powershell -ExecutionPolicy Bypass -File animation\render.ps1 [-Clean] [-NoStills] [-Jobs 2]
# Needs: Blender 4.0 (set $env:BLENDER to override), Python 3 with Pillow, numpy, imageio-ffmpeg.
param([switch]$Clean, [switch]$NoStills, [switch]$EncodeOnly, [switch]$StillsOnly, [int]$Jobs = 2)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$argsList = @("$here\render.py", '--jobs', "$Jobs")
if ($Clean) { $argsList += '--clean' }
if ($NoStills) { $argsList += '--no-stills' }
if ($EncodeOnly) { $argsList += '--encode-only' }
if ($StillsOnly) { $argsList += '--stills-only' }
$sw = [Diagnostics.Stopwatch]::StartNew()
& python @argsList
if ($LASTEXITCODE -ne 0) { throw "render.py failed ($LASTEXITCODE)" }
Write-Host ("Finished in {0:N1} min" -f $sw.Elapsed.TotalMinutes)
