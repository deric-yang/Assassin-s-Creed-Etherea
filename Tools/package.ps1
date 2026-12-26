param(
    [ValidateSet('Development','Shipping')][string]$Config='Development',
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='Preview',
    [switch]$Compiled,
    [switch]$Iterative,
    [switch]$SharedMachine,
    [switch]$StageInTemp
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$ueRoot = & (Join-Path $PSScriptRoot 'engine_path.ps1')
if (!$Compiled) { & (Join-Path $PSScriptRoot 'sources.ps1') }
$project=Join-Path $root 'Bianjing.uproject'
$destination=Join-Path $root "Distribution/$Name"
if (Test-Path -LiteralPath "$destination/Windows/Bianjing/Local/Scholar") {
  throw 'Please use a clean archive directory. A retired runtime is present in this one.'
}
$log=Join-Path $root "QA/Cook_$Name.log"
New-Item -ItemType Directory -Path (Join-Path $root 'QA') -Force |Out-Null
try { & (Join-Path $PSScriptRoot 'survey.ps1') -Verify }
catch { Write-Warning 'Review the map before distribution. See Docs/Handscroll.md.' }
# When a local play session is open, limit the cooker and trigger garbage
# collection earlier. The default plan still applies on a dedicated build host.
$cookFlags='-CoreLimit=7'
if($SharedMachine){$cookFlags='-CoreLimit=3 -ini:Editor:[CookSettings]:MemoryMinFreeVirtual=3072'}
$plan=@('BuildCookRun',"-project=$project",'-noP4',"-clientconfig=$Config",'-platform=Win64','-cook','-stage','-prereqs','-pak','-iostore','-package','-archive',"-archivedirectory=$destination",'-unattended','-utf8output','-nocompileeditor','-installed','-NoDebugInfo','-unrealexe=UnrealEditor-Cmd.exe',"-additionalcookeroptions=$cookFlags")
# Let UAT clean only its own fresh staging area. The archive and Saved
# folders stay at the usual paths, including on a shared workstation.
if ($StageInTemp) {
    $leaf = 'BianjingStage-' + $Name + '-' + [Guid]::NewGuid().ToString('N')
    $stageRoot = Join-Path ([IO.Path]::GetTempPath()) $leaf
    $stage = New-Item -ItemType Directory -Path $stageRoot -ErrorAction Stop
    $plan += "-stagingdirectory=$($stage.FullName)"
    Write-Output "Stage $($stage.FullName)"
}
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
Write-Output "$destination/Windows/Bianjing.exe"
