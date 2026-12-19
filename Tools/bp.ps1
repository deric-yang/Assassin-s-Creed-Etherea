param([Parameter(Mandatory=$true)][string]$Script,[string]$Options='',[string]$Label='',[int]$Cores=4)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$ueRoot = & (Join-Path $PSScriptRoot 'engine_path.ps1')
$studio=Join-Path $root 'Studio'
$project=Join-Path $studio 'RainOnTheBian.uproject'
$path=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot $Script)).Path
if(-not $Label){$Label=[IO.Path]::GetFileNameWithoutExtension($Script)}
$logs=Join-Path $root 'QA/Blueprint'
New-Item -ItemType Directory -Path $logs -Force|Out-Null
$log=Join-Path $logs "$Label.log"
$extra=@($Options.Split(' ',[StringSplitOptions]::RemoveEmptyEntries))
& "$ueRoot/Binaries/Win64/UnrealEditor-Cmd.exe" $project '-run=pythonscript' ('-script='+$path) '-nullrhi' '-unattended' '-nosplash' '-stdout' '-NoSound' '-NoP4' "-CoreLimit=$Cores" @extra *> $log
$result=$LASTEXITCODE
if ($result -ne 0 -or (Select-String -LiteralPath $log -Pattern '(LogPython|LogBlueprint|LogK2Compiler): Error:|Fatal error:' -Quiet)){
    Select-String -LiteralPath $log -Pattern 'Error:|Fatal error|Assertion failed' | Select-Object -First 15|ForEach-Object { $_.Line }
    throw "Blueprint commandlet failed in $Script. See $log"
}
Select-String -LiteralPath $log -Pattern 'BIAN |Execution of commandlet|Success -' | Select-Object -Last 6|ForEach-Object { $_.Line }
