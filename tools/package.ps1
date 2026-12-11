param(
    [string]$Version = '0.1.1',
    [string]$GameDir = "${env:USERPROFILE}\Desktop\Peggy's Post",
    [string]$BepInExCore = (Join-Path $GameDir 'BepInEx\core')
)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
& dotnet build (Join-Path $Root 'RTLC.PeggysPost.RussianTranslate.csproj') -c Release --nologo -v:q "-p:GameDir=$GameDir" "-p:BepInExCore=$BepInExCore"
if ($LASTEXITCODE -ne 0) { throw 'Plugin build failed' }
$Loader = Join-Path $Root 'dist\BepInEx_win_x64_5.4.23.5.zip'
New-Item -ItemType Directory -Force -Path (Join-Path $Root 'dist') | Out-Null
if (-not (Test-Path -LiteralPath $Loader)) {
    Invoke-WebRequest -Uri 'https://github.com/BepInEx/BepInEx/releases/download/v5.4.23.5/BepInEx_win_x64_5.4.23.5.zip' -OutFile $Loader
}
if (-not (Test-Path -LiteralPath (Join-Path $Root 'dist\BepInEx-LICENSE.txt'))) {
    Invoke-WebRequest -Uri 'https://raw.githubusercontent.com/BepInEx/BepInEx/v5.4.23.5/LICENSE' -OutFile (Join-Path $Root 'dist\BepInEx-LICENSE.txt')
}
if ((Get-FileHash -LiteralPath $Loader -Algorithm SHA256).Hash -ne '82F9878551030F54657792C0740D9D51A09500EEAE1FBA21106B0C441E6732C4') { throw 'BepInEx checksum mismatch' }
$Stage = Join-Path $Root 'dist\stage'
if (Test-Path -LiteralPath $Stage) { Remove-Item -LiteralPath $Stage -Recurse -Force }
Expand-Archive -LiteralPath $Loader -DestinationPath $Stage
$Dest = Join-Path $Stage 'BepInEx\plugins\RTLC.PeggysPost.RussianTranslate'
New-Item -ItemType Directory -Force -Path (Join-Path $Dest 'translations') | Out-Null
Copy-Item -LiteralPath (Join-Path $Root 'bin\Release\netstandard2.1\RTLC.PeggysPost.RussianTranslate.dll') -Destination $Dest
Copy-Item -LiteralPath (Join-Path $Root 'translations\ru.json') -Destination (Join-Path $Dest 'translations')
& (Join-Path $PSScriptRoot 'copy_texture_payload.ps1') -Destination $Dest
New-Item -ItemType Directory -Force -Path (Join-Path $Dest 'fonts') | Out-Null
Copy-Item -LiteralPath (Join-Path $Root 'assets\fonts\basis33.ttf'),(Join-Path $Root 'assets\fonts\basis33.LICENSE.txt') -Destination (Join-Path $Dest 'fonts')
Copy-Item -LiteralPath (Join-Path $Root 'dist\BepInEx-LICENSE.txt') -Destination $Stage
Copy-Item -LiteralPath (Join-Path $Root 'README.md') -Destination $Stage
Copy-Item -LiteralPath (Join-Path $Root 'CHANGELOG.md') -Destination $Stage
$ReleaseDocs = Join-Path $Stage 'docs'
New-Item -ItemType Directory -Force -Path $ReleaseDocs | Out-Null
foreach ($name in @('RELEASE_QA.md', 'TEXTURE_REPLACEMENTS.md', 'QA_COVERAGE.md')) {
    Copy-Item -LiteralPath (Join-Path $Root "docs\$name") -Destination $ReleaseDocs
}
$Zip = Join-Path $Root "dist\RTLC.PeggysPost.RussianTranslate-v$Version.zip"
if (Test-Path -LiteralPath $Zip) { Remove-Item -LiteralPath $Zip }
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory($Stage,$Zip,[System.IO.Compression.CompressionLevel]::Optimal,$false)
Get-Item $Zip | Select-Object Name,Length
Get-FileHash $Zip -Algorithm SHA256 | Select-Object Hash
