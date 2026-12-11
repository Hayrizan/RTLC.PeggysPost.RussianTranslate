param([Parameter(Mandatory=$true)][string]$Destination)
$ErrorActionPreference = 'Stop'
$Project = Split-Path -Parent $PSScriptRoot
$Source = Join-Path $Project 'assets\textures'
$Russian = Join-Path $Source 'ru'
if (-not (Test-Path -LiteralPath $Russian)) { return }
$SourceManifest = Join-Path $Source 'manifest.json'
if (-not (Test-Path -LiteralPath $SourceManifest)) { return }
$assets = Get-Content -LiteralPath $SourceManifest -Raw -Encoding utf8 | ConvertFrom-Json
$entries = @()
$seen = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($asset in $assets) {
    $file = "$($asset.key).png"
    $png = Join-Path $Russian $file
    if (-not (Test-Path -LiteralPath $png)) { continue }
    if (-not $seen.Add([string]$asset.name)) { throw "Ambiguous localized sprite name $($asset.name)" }
    $entries += @{name=[string]$asset.name;file=$file;width=[int]$asset.width;height=[int]$asset.height}
}
if ($entries.Count -eq 0) { return }
$Textures = Join-Path $Destination 'textures'
New-Item -ItemType Directory -Force -Path $Textures | Out-Null
foreach ($entry in $entries) {
    Copy-Item -LiteralPath (Join-Path $Russian $entry.file) -Destination (Join-Path $Textures $entry.file) -Force
}
$json = @{ entries = @($entries) } | ConvertTo-Json -Depth 4
[System.IO.File]::WriteAllText((Join-Path $Textures 'manifest.json'), $json, [System.Text.UTF8Encoding]::new($false))
Write-Output "Staged $($entries.Count) localized sprites"
