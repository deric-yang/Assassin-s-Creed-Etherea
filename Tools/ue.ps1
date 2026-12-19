param([Parameter(Mandatory=$true)][string]$Script,[string]$Options='')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$ueRoot = & (Join-Path $PSScriptRoot 'engine_path.ps1')
New-Item -ItemType Directory -Path (Join-Path $root 'QA') -Force | Out-Null
$scriptPath=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot $Script)).Path
$logPath=Join-Path $root "QA/$([IO.Path]::GetFileNameWithoutExtension($scriptPath)).log"
$extra = @($Options.Split(' ',[StringSplitOptions]::RemoveEmptyEntries))
& "$ueRoot/Binaries/Win64/UnrealEditor-Cmd.exe" (Join-Path $root 'Bianjing.uproject') '-run=pythonscript' ('-script='+$scriptPath) '-nullrhi' '-unattended' '-nosplash' '-stdout' '-NoSound' '-NoP4' @extra *> $logPath
$engineExit=$LASTEXITCODE
Get-Content -LiteralPath $logPath -Tail 6
if ($engineExit -ne 0 -or (Select-String -LiteralPath $logPath -SimpleMatch 'LogPython: Error:' -Quiet)) {
  Select-String -Path $logPath -Pattern 'Error:|Fatal error' | Select-Object -Last 12
  throw "Unreal script failed in $Script (see $logPath)"
}
