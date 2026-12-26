param([string]$Probe='', [switch]$NoHUD, [switch]$NoAudio, [int]$Width=1600, [int]$Height=900, [switch]$Offscreen, [string]$Options='', [switch]$Wait,[switch]$Trial,[switch]$NoGraphics,[int]$Hz=0)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$ueRoot = & (Join-Path $PSScriptRoot 'engine_path.ps1')
New-Item -ItemType Directory -Path (Join-Path $root 'QA') -Force | Out-Null
$engine="$ueRoot/Binaries/Win64/UnrealEditor.exe"
$level=if($Trial){'/Game/Blockout/L_Trial'}else{'/Game/River/Maps/L_Bian'}
$arglist=@(('"{0}\Bianjing.uproject"' -f $root),$level,'-game','-windowed',"-ResX=$Width","-ResY=$Height",'-ForceRes','-NoSplash','-NoP4','-NoScreenMessages','-Unattended','-NoVSync','-NoLoadingScreen')
if ($Probe -and $Probe -notmatch '^[A-Za-z0-9_-]{1,63}$') { throw "Test names must be 1 to 63 letters, numbers, hyphens or underscores" }
if ($Probe){ $arglist+="-RiverProbe=$Probe" }
if ($NoHUD){ $arglist+='-RiverHide' }
if ($Offscreen){ $arglist+='-RenderOffscreen' }
if ($NoAudio){ $arglist+='-nosound' }
if ($NoGraphics){ $arglist+='-nullrhi' }
if ($Hz -gt 0){
    # Benchmark mode suppresses the audio device even without -nosound.
    $arglist+=@('-UseFixedTimeStep',"-fps=$Hz")
    if($NoAudio){$arglist+='-benchmark'}else{$arglist+='-FixedSeed'}
}
if ($Options){ $arglist+=($Options.Trim() -split '\s+') }
# Frame-one offscreen captures bypass the loading art. Let a pending
# pipeline delay its first draw instead of hiding a mesh for the shot.
if($Probe -and $Offscreen -and !$NoGraphics -and $Options -notmatch 'RiverTitles|RiverTiming|RiverColdStart|PSOPrecache\.ProxyCreationStrategy'){
    $arglist+='-ini:Engine:[SystemSettings]:r.PSOPrecache.ProxyCreationStrategy=0'
}
if ($Wait -or $Probe){
    $began=Get-Date
    $log=Join-Path $root "QA/play_$Probe.log"
    & "$ueRoot/Binaries/Win64/UnrealEditor-Cmd.exe" @arglist -stdout *> $log
    if ($LASTEXITCODE -ne 0){ throw "Game process failed $LASTEXITCODE" }
    if(Select-String -LiteralPath $log -Pattern 'BIAN missing (?:grip|shape|visitor|held prop|witness shapes) ' -Quiet){
        throw "A cast member is missing a mesh, expression or prop. See $log"
    }
    if(Select-String -Path $log -Pattern 'Failed to compile Material|Default Material will be used|LogMaterial: Error:' -Quiet){throw "Renderer used a fallback. See $log"}
    if ($Probe){
        $report=Join-Path $root "Saved/Checks/$Probe/report.json"
        if (!(Test-Path $report) -or (Get-Item $report).LastWriteTime -lt $began){throw "Missing fresh result $report"}
        if (!(Get-Content $report -Raw|ConvertFrom-Json).pass){throw "Failed probe $report"}
    }
} else {
    & $engine @arglist
}
