# Native Windows build. Capture a report beside the QA images for each case.
param(
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='LanternMountain',
    [ValidateSet('Lantern','Earlier','Controls','All','Main','Swift','Kingfishers')][string]$Group='Lantern',
    [ValidateRange(0,120)][int]$Hz=0,
    [string[]]$Include=@(),
    [switch]$NoGraphics
)
$ErrorActionPreference='Stop'
$swift=if($Name -notin @('LanternFair','LanternMountain')){
    @(
        "grainDay01"
        "grainDusk01:-LampHour"
        "grainSkip01"
        "grainRoam01:-LampHour"
        "grainResetAfter01"
        "grainAgain01:-LampHour"
    )
}else{ @() }
$birds=if($Name -notin @('LanternFair','LanternMountain','RiverSwift','TimberRain')){
    @(
        "halcyonWest01:-LampHour"
        "halcyonEast01"
        "halcyonWestSkip01"
        "halcyonEastRoam01:-LampHour"
        "halcyonWestReset01"
        "halcyonEastResetAfter01"
        "halcyonWestAgain01:-LampHour"
        "halcyonEastStop01"
    )
}else{ @() }
$lantern=@(
    "mountainShowDusk01:-LampHour"
    "mountainStepsShow01"
    "mountainShowRoam01:-LampHour"
    "mountainShowSkip01"
    "mountainStepsShowResetAfter01:-LampHour"
    "mountainCrossReverse01"
)
$controls=@(
    "guidePages01"
    "input01:-RiverTitles"
)
$main=@(
    "watchGalleryLineReady01:-LampHour"
    "riverwalkFlightEncore01:-LampHour"
    "peonyBoxAllShadeStoryKeysGoldCarpRun01:-LampHour"
    "quayCastFull01:-LampHour"
)
$earlier=@(
    "watchStairsLineReady01"
    "watchGalleryTile01:-LampHour"
    "watchStairs01"
    "watchStairsLineAfterReset01"
    "watchGalleryLineReset01"
    "cameraCoat01"
    "parasolDrops01"
    "quayWork01:-LampHour"
    "riverwalk01:-LampHour"
    "quayWorkHold01"
    "parasol01:-LampHour"
    "peonyShadeStoryKeysAbortRun01"
    "peonyShadeStoryKeysResetRun01:-LampHour"
    "peonyAllKeysCarpRun01"
    "peonyCourtKeysGoldCarpRun01:-LampHour"
    "peonyBoxShowRun01:-LampHour"
    "peonyCourtKeysWideCarpRun01"
    "camera01"
    "dyerMillRun01"
    "dyerMillFlowAskRun01:-LampHour"
    "dyerHighRun01:-LampHour"
    "dyerBack01"
    "dyerMillFlowMooringRun01"
    "dyerMillFlowMooringLeaveRun01:-LampHour"
    "paperKiteRun01"
    "paperKiteFindRun01:-LampHour"
    "ferry01:-LampHour"
    "ferryCall01"
    "ferryAbort01"
    "paperTalkRun01"
    "visit01"
    "paperFlyRun01:-LampHour"
    "willowTeaRun01"
    "rise01"
    "loop01"
    "roof01"
    "ridgeAngle01"
    "vault01"
)
$tests=switch($Group){
    Kingfishers {$birds}
    Swift {$swift}
    Lantern {$lantern}
    Main {$lantern+$main+$swift+$birds}
    Earlier {$earlier}
    Controls {$controls}
    All {$lantern+$main+$controls+$earlier+$swift+$birds}
}
$root=Split-Path -Parent $PSScriptRoot
$save=Join-Path $root "QA/Standalone/$Name"
$passed=0
$failed=@()
foreach($row in $tests){
    $id,$extra=$row -split ':',2
    if($Include.Count -and $id -notin $Include){ continue }
    try {
        & (Join-Path $PSScriptRoot 'test_game.ps1') -Quiet -Timeout 345 -Probe $id -Name $Name -Hz $Hz -Options "-CoreLimit=7 $extra" -NoGraphics:$NoGraphics -NoAudio:$NoGraphics | Out-Null
        $j=Get-Content -LiteralPath "$save/Saved/Checks/$id/report.json" -Raw | ConvertFrom-Json
        Write-Output ('PASS  {0}  checks {1}  distance {2:N1}  median {3:N2} ms' -f $id,$j.marks,$j.metres,$j.p50_ms)
        $passed++
    }catch{
        $failed+=$id
        Write-Output "FAIL  $id  $($_.Exception.Message)"
        if($_.Exception.Message -match "timed out"){ break }
    }
}
if(!$passed -or $failed.Count){ throw "Passed $passed. See $save for $failed." }
Write-Output "All $passed tests passed in $Name."
