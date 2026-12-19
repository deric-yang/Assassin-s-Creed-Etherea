# Play the installed build from a separate profile. Save real frames and
# bone tracks without changing the visitor's preferences or the desktop.
param(
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='Handscroll',
    [string[]]$Include=@(),
    [switch]$NoAudio,
    [string]$Tag='Pack01',
    [switch]$Quick
)
$root=Split-Path -Parent $PSScriptRoot
$qa=Join-Path $root "QA/Standalone/$Name"
$cases=[ordered]@{
    brushAtlas='30 -RiverTitles'
    cragRoofDelay='60'
    eddyEastFleet='60'
    strideJumps='60'
    paperTalkRun='30 -LampHour'
    voicesNear='24 -LampHour'
    cragCorner='30'
    cragInner='30'
    cragRoofLensEdge='30'
    cragSide='30'
    cragDrop='30'
    cragKick='30'
    cragBow='30'
    cragTower='30'
    cragWest='30'
    cragTea='30'
    cragPier='30'
    cragVerge='30'
    strideSteps='60'
    eddyUnder='48 -LampHour'
    eddyEastPier='48'
    cameraCoatSwift='30 -LampHour'
}
$passed=0
$failed=@()
foreach($id in $cases.Keys){
    if($Include.Count -and $id -notin $Include){continue}
    $probe=$id+$Tag
    $hz,$flags=$cases[$id] -split ' ',2
    $hud=$id -match '^(brush|paper|voices|camera)'
    $scale=if($id -match '^brush'){1920}else{1440}
    try{
        & (Join-Path $PSScriptRoot 'test_game.ps1') -Name $Name -Quiet -Timeout 375 -Probe $probe -NoAudio:$NoAudio -NoHUD:(!$hud) -Hz $hz -Width $scale -Height ($scale*9/16) -Options "-CoreLimit=7 $flags" |Out-Null
        $file="$qa/Saved/Checks/$probe/report.json"
        $r=Get-Content $file -Raw|ConvertFrom-Json
        if($r.resets -or !$r.pass -or $r.null_rhi){throw "Recovery, missing renderer or route failure. $file"}
        if($id -match '^(crag|stride|eddy)' -and !(Test-Path -LiteralPath "$qa/Saved/Checks/$probe/Skeleton.csv")){throw 'No samples'}
        $marks=if($r.marks){'  marks '+$r.marks}else{''}
        if($id -match '^crag'){$marks+='  grips '+$r.grabs+'  tops '+$r.tops}
        if($id -match '^eddy'){$marks+='  strokes '+$r.swim_strokes+'  exits '+$r.swim_exit}
        Write-Output ('PASS  {0}{1}  distance {2:N1} m  game time {3:N1} s' -f $probe,$marks,$r.metres,$r.seconds)
        ++$passed
    }catch{
        $failed+=$id
        Write-Output "FAIL  $probe  $($_.Exception.Message)"
        if($_.Exception.Message -match "timed out"){ break }
    }
    if($Quick -and $id -eq 'voicesNear'){break}
}
if(!$passed -or $failed.Count){throw "Passed $passed. See $qa for $failed."}
Write-Output "All $passed installed routes passed in $Name."
