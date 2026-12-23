param([switch]$Game)
$ErrorActionPreference="Stop"
$root=Split-Path $PSScriptRoot -Parent
$ueRoot = & (Join-Path $PSScriptRoot 'engine_path.ps1')
& (Join-Path $PSScriptRoot 'sources.ps1')
$target=if ($Game) {'Bianjing'} else {'BianjingEditor'}
& "$ueRoot/Build/BatchFiles/Build.bat" $target Win64 Development "-Project=$root\Bianjing.uproject" -WaitMutex -NoHotReloadFromIDE -NoUBTMakefiles -MaxParallelActions=4
if ($LASTEXITCODE -ne 0) { throw "C++ build failed $LASTEXITCODE" }
