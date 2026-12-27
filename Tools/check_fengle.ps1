# Invoke one or more full-render probes. Never use the player's save path.
param(
    [ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$Name='',
    [ValidatePattern('^[a-zA-Z0-9_]{1,21}$')][string]$Tag=(Get-Date -Format 'yyyyMMddHHmmss'),
    [string[]]$Include=@('Meander','Ledger','Guided','Screens','Poetry','Reverse','Roll',
                         'Rhythm','Laundry','Inspectvenue','Chambers','Baths','Authorship','Welcome','Nightout','Panorama'),
    [int]$Width=1600,
    [ValidateRange(21,60)][int]$Hz=30,
    [string]$Python='',
    [string]$Evidence='',
    [switch]$Day,
    [switch]$Timing
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$entry=Join-Path $PSScriptRoot 'fengle_walk.py'
if(!$Python){$Python=Join-Path $root 'Local/py/Scripts/python.exe'}
$ids=@(& $Python $entry list)
if($LASTEXITCODE -or $ids.Count -lt 11){throw 'Check the walk definitions'}
if($Timing){
    if(!$Name -or $Include.Count -ne 1 -or $Include[0] -cne 'Meander'){
        throw 'Run -Timing on a packaged trial with -Name and -Include Meander.'
    }
    if($PSBoundParameters.ContainsKey('Hz')){throw 'Timing requires a real clock. Omit -Hz.'}
    if(!$PSBoundParameters.ContainsKey('Width')){$Width=1920}
}
$sandboxRoot=if($Name){Join-Path $root "QA/Standalone/$Name"}else{$root}
$checks=Join-Path $sandboxRoot 'Saved/Checks'
New-Item -ItemType Directory -Path $checks -Force|Out-Null
if($Evidence){
    $Evidence=(New-Item -ItemType Directory -Path $Evidence -Force).FullName
}
$staging=if($Evidence){$Evidence}else{$checks}
foreach($k in $Include){
    if($k -cnotin $ids){throw "Choose one of $($ids -join ', ')"}
    $probe="heronDawnHUDLoft$k$Tag"
    $out=Join-Path $checks $probe
    $actual=Join-Path $staging $probe
    if((Test-Path -LiteralPath $out) -or (Test-Path -LiteralPath $actual)){
        throw "Evidence exists for $probe. Use a new tag."
    }
}
foreach($k in $Include){
    $probe="heronDawnHUDLoft$k$Tag"
    $out=Join-Path $checks $probe
    $actual=Join-Path $staging $probe
    New-Item -ItemType Directory -Path $actual|Out-Null
    if($actual -ne $out){New-Item -ItemType Junction -Path $out -Target $actual|Out-Null}
    & $Python $entry $k $out
    if($LASTEXITCODE){throw "Could not write the walk for $probe"}
    $cores=if($Timing){6}else{4}
    $opts="-RiverFoley -CoreLimit=$cores -RecitalTest"
    if(!$Day){$opts+=' -LampHour'}
    if($k -in 'Welcome','Nightout','Panorama'){$opts+=' -FengleTour -RiverNoSave -RiverTitles'}
    $run=@{Probe=$probe; Width=$Width; Height=[int]($Width*9/16); Hz=$Hz}
    $mode=@()
    if($Timing){
        $run.Remove('Hz')
        $opts+=' -RiverQuiet -RiverTiming -RiverTitles -NoRiverShots'
        $mode+=@('--timing')
    }
    if($Name){
        & (Join-Path $PSScriptRoot 'test_game.ps1') @run -Name $Name -Quiet -Options $opts -Timeout 1600
        $log=Join-Path $sandboxRoot "$probe.log"
    }else{
        & (Join-Path $PSScriptRoot 'play.ps1') @run -Offscreen -Options "-RiverQuiet $opts"
        $log=Join-Path $sandboxRoot "QA/play_$probe.log"
    }
    if(Select-String -Path $log -Pattern 'Failed to compile Material|Default Material will be used|LogMaterial: (Error|Warning):|BIAN missing (grip|shape|visitor|held prop|witness shapes) |LogTemp: Error:' -Quiet){
        throw "Review rendering or character loading in $log"
    }
    if($Timing){
        & $Python (Join-Path $PSScriptRoot 'pace_review.py') $Name $probe
        if($LASTEXITCODE){throw "Review real-time trace for $probe"}
    }
    & $Python $entry $k $out --check @mode
    if($LASTEXITCODE){throw "Review input and results for $probe"}
}
