param(
    [ValidateSet('Development','Shipping')][string]$Config='Development',
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='Preview',
    [switch]$Compiled,
    [switch]$Iterative,
    [switch]$WithLecturer
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$ueRoot = & (Join-Path $PSScriptRoot 'engine_path.ps1')
$project=Join-Path $root 'Bianjing.uproject'
$destination=Join-Path $root "Distribution/$Name"
$log=Join-Path $root "QA/Cook_$Name.log"
New-Item -ItemType Directory -Path (Join-Path $root 'QA') -Force |Out-Null
try { & (Join-Path $PSScriptRoot 'survey.ps1') -Verify }
catch { Write-Warning 'Review the map before distribution. See Docs/Handscroll.md.' }
$plan=@('BuildCookRun',"-project=$project",'-noP4',"-clientconfig=$Config",'-platform=Win64','-cook','-stage','-pak','-iostore','-package','-archive',"-archivedirectory=$destination",'-unattended','-utf8output','-nocompileeditor','-installed','-NoDebugInfo','-unrealexe=UnrealEditor-Cmd.exe','-additionalcookeroptions=-CoreLimit=7')
if(!$Compiled){$plan+='-build'}
if($Iterative){$plan+='-iterate'}
& "$ueRoot/Build/BatchFiles/RunUAT.bat" @plan *> $log
$exitCode=$LASTEXITCODE
Get-Content -LiteralPath $log -Tail 12
if(Select-String -Path $log -Pattern 'Failed to compile Material|Default Material will be used|LogMaterial: Error:' -Quiet){throw "Cook fell back on a default material. See $log"}
if($exitCode -ne 0 -or !(Test-Path -LiteralPath "$destination/Windows/Bianjing.exe")){
  Select-String -LiteralPath $log -Pattern 'Error:|fatal error|Unhandled exception|Failed to|AutomationTool exiting' | Select-Object -Last 11|ForEach-Object {$_.Line}
  throw "Packaging failed with exit code $exitCode. See $log"
}
& (Join-Path $PSScriptRoot 'guide_copy.ps1') -Name $Name
if ($WithLecturer) {
  $python = Join-Path $root 'Local/py/Scripts/python.exe'
  if (!(Test-Path -LiteralPath $python)) { $python = 'python' }
  & $python (Join-Path $PSScriptRoot 'lecturer_runtime.py') --stage $Name
  if ($LASTEXITCODE -ne 0) { throw 'No verified on-device model. Run Tools/lecturer_runtime.py --download.' }
}
Write-Output "$destination/Windows/Bianjing.exe"
