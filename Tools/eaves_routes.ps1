# Exercise the new places in a staged game. Leave the user's ordinary
# save folder untouched. Paper conversations are deterministic and offline.
param(
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='InkEaves',
    [ValidatePattern('^[0-9]{1,14}$')][string]$Tag=(Get-Date -Format 'yyyyMMddHHmmss'),
    [string[]]$Include=@(),
    [switch]$Render,
    [switch]$LocalScholar,
    [switch]$ScholarGPU,
    [switch]$Measure,
    [string]$Python=''
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$save=Join-Path $root "QA/Standalone/$Name/Saved/Checks"
$routes=[ordered]@{
    heronCowl='60'
    riverwalkOnePalms='60 -RiverBones'
    paperKiteRunPalms='60 -RiverBones'
    peonyShowRunSilkHands='60 -RiverBones'
    watchGalleryLineReadyPalms='60 -RiverBones'
    cragRoofDelay='60 -RiverSeams'
    heronLoftSteps='30'
    heronLoftCross='60'
    heronCoachCircuit='30'
    heronSpireSilkPalms='60 -LampHour -RiverBones'
    heronEavesPaths='30'
    heronEavesGuests='30'
    heronEavesChimes='60 -RiverBones'
    heronEavesVisitHandsAll='60 -RiverBones'
    heronEavesVisitHUD='30'
    heronEavesTutor='30'
    heronEavesChartHUD='24'
}
if($ScholarGPU -and !$LocalScholar){throw 'Use -ScholarGPU together with -LocalScholar.'}
if($LocalScholar){
    $routes.heronEavesTutorLiveLong='30 -ScholarLocal'
    $routes.heronEavesVisitDebateHUD='30 -ScholarLocal'
}
if($Render){
    $routes.heronEavesTitleHUD='30 -RiverTitles'
    $routes.heronEavesGlassHUD='30'
    $routes.heronEavesViews='30 -LampHour'
    $routes.heronLoftViews='30'
    $routes.heronEavesSurvey='20'
}
foreach($key in $Include){
    if(!$routes.Contains($key)){throw "Unknown or disabled route $key. Check -Render and -LocalScholar."}
}
if($Measure -and !$Python){
    $Python=Join-Path $root 'Local/py/Scripts/python.exe'
    if(!(Test-Path -LiteralPath $Python)){throw 'Pass -Python with the full path to the analysis environment.'}
}
foreach($key in $routes.Keys){
    if($Include.Count -and $Include -notcontains $key){continue}
    $hz,$argsText=$routes[$key].Split(' ',2)
    if($argsText -notmatch '-ScholarLocal'){$argsText+=" -ScholarPaper"}
    elseif($ScholarGPU){$argsText+=" -ScholarGPU"}
    $probe=$key+'QA'+$Tag
    $file=Join-Path $save "$probe/report.json"
    $w,$h=if($key -eq 'heronEavesSurvey'){3072,1728}else{1920,1080}
    $audio=$Render -or $key -match 'Cowl|GalleryLine|SpireSilk|Chimes'
    Write-Host "Checking $probe"
    & (Join-Path $PSScriptRoot 'test_game.ps1') -Name $Name -Probe $probe -Width $w -Height $h -Quiet -Hz $hz `
        -NoAudio:(!$audio) -NoGraphics:(!$Render) -Timeout 1800 -Options "-CoreLimit=6 -RiverFoley $argsText" | Out-Null
    $r=Get-Content -LiteralPath $file -Raw -Encoding UTF8 |ConvertFrom-Json
    if($r.case -cne $probe -or !$r.fixed_time_step -or $r.null_rhi -ne (!$Render) -or
       !$r.pass -or $r.resets -ne 0){throw "Unexpected run state. Inspect $file"}
    if($key -eq 'heronLoftCross' -and ($r.travel_m -lt 41 -or $r.descent_seconds -lt .34 -or
       $r.drop_cm -lt 390 -or !$r.inside -or !$r.line -or !$r.plank)){
        throw "Missing a continuous crossing in $file"
    }
    if($key -eq 'heronEavesVisitHandsAll' -and ($r.visits -lt 34 -or $r.guests -lt 67 -or $r.wrong_palm)){
        throw "Missing sites, people or inward contact in $file"
    }
    if($key -eq 'heronEavesChimes' -and ($r.strikes -ne 6 -or $r.listen -lt 8 -or !$r.closed -or
        $r.paired_hands -lt 60 -or $r.grip_cm -ge .3 -or $r.rod_angle -ge 4 -or $r.wrong_palm)){
        throw "Missing a note, grip or reunion in $file"
    }
    if($key -match 'EavesTutor' -and ($r.turns -ne 12 -or $r.kept -ne 10)){throw "Unexpected dialogue length in $file"}
    if($Measure -and $argsText -match '-RiverBones'){
        $analysis=if($key -in 'heronEavesVisitHandsAll','heronEavesChimes'){'ritual_pose.py'}else{'eaves_pose.py'}
        & $Python (Join-Path $PSScriptRoot $analysis) --installed $Name --check $probe
        if($LASTEXITCODE -ne 0){throw "Inspect limb positions in $probe"}
    }
    [pscustomobject]@{Route=$key;Hz=[int]$hz;Rendered=!$r.null_rhi;Passed=$r.pass;Report=$file}
}
