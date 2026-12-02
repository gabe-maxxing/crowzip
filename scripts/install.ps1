# crowzip installer for Windows: downloads the release binary and checks its SHA256.
# Usage: irm https://raw.githubusercontent.com/gabe-maxxing/crowzip/main/scripts/install.ps1 | iex
$ErrorActionPreference = "Stop"
$repo = "gabe-maxxing/crowzip"
$name = "crowzip-windows-x86_64.exe"
$base = "https://github.com/$repo/releases/latest/download"
$dest = Join-Path $env:LOCALAPPDATA "crowzip"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
$exe = Join-Path $dest "crowzip.exe"
Invoke-WebRequest "$base/$name" -OutFile $exe
$sums = (Invoke-WebRequest "$base/SHA256SUMS").Content -split "`n" | Where-Object { $_ -match " $name$" }
$want = ($sums -split " ")[0]
$have = (Get-FileHash $exe -Algorithm SHA256).Hash.ToLower()
if ($want -ne $have) { Remove-Item $exe; throw "checksum failed" }
$path = [Environment]::GetEnvironmentVariable("Path", "User")
if ($path -notlike "*$dest*") { [Environment]::SetEnvironmentVariable("Path", "$path;$dest", "User") }
Write-Host "installed: $exe  (open a new terminal, then: crowzip pack <folder>)"
