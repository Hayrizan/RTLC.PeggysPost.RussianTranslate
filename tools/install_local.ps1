param(
    [string]$GameDir = "${env:USERPROFILE}\Desktop\Peggy's Post",
    [string]$BepInExSource = $GameDir,
    [switch]$SkipBuild
)
$ErrorActionPreference = 'Stop'
$Project = Split-Path -Parent $PSScriptRoot
$DllName = 'RTLC.PeggysPost.RussianTranslate.dll'
$SourceDll = Join-Path $Project "bin\Release\netstandard2.1\$DllName"
if (-not (Test-Path -LiteralPath (Join-Path $GameDir "Peggy's Post.exe"))) { throw "Not a Peggy's Post game folder: $GameDir" }
if (-not $SkipBuild) {
    & dotnet build (Join-Path $Project 'RTLC.PeggysPost.RussianTranslate.csproj') -c Release --nologo -v:q "-p:GameDir=$GameDir" "-p:BepInExCore=$BepInExSource\BepInEx\core"
    if ($LASTEXITCODE -ne 0) { throw 'Plugin build failed' }
}
$TargetCore = Join-Path $GameDir 'BepInEx\core'
if (-not (Test-Path -LiteralPath (Join-Path $TargetCore 'BepInEx.dll'))) {
    $SourceCore = Join-Path $BepInExSource 'BepInEx\core'
    foreach ($file in @('BepInEx.dll', '0Harmony.dll', 'BepInEx.Preloader.dll')) {
        if (-not (Test-Path -LiteralPath (Join-Path $SourceCore $file))) { throw "BepInEx source incomplete: $SourceCore" }
    }
    New-Item -ItemType Directory -Force -Path $TargetCore | Out-Null
    Get-ChildItem -LiteralPath $SourceCore -File | ForEach-Object {
        Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $TargetCore $_.Name) -Force
    }
}
foreach ($file in @('winhttp.dll', 'doorstop_config.ini')) {
    $dest = Join-Path $GameDir $file
    if (-not (Test-Path -LiteralPath $dest)) {
        Copy-Item -LiteralPath (Join-Path $BepInExSource $file) -Destination $dest
    }
}
$TargetPlugin = Join-Path $GameDir 'BepInEx\plugins\RTLC.PeggysPost.RussianTranslate'
New-Item -ItemType Directory -Force -Path (Join-Path $TargetPlugin 'translations') | Out-Null
Copy-Item -LiteralPath $SourceDll -Destination (Join-Path $TargetPlugin $DllName) -Force
Copy-Item -LiteralPath (Join-Path $Project 'translations\ru.json') -Destination (Join-Path $TargetPlugin 'translations\ru.json') -Force
& (Join-Path $PSScriptRoot 'copy_texture_payload.ps1') -Destination $TargetPlugin
Get-FileHash (Join-Path $TargetPlugin $DllName) -Algorithm SHA256 | Select-Object Path,Hash
Write-Output "Installed to $TargetPlugin"
