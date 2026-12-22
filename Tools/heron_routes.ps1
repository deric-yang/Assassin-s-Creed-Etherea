# Start each route in an isolated Development game profile. Numeric suffixes
# cannot accidentally switch between modes such as Run, Kin, Silk or Rinse.
param(
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='InkEaves',
    [ValidatePattern('^[0-9]{1,14}$')][string]$Tag=(Get-Date -Format 'yyyyMMddHHmmss'),
    [string[]]$Include=@(),
    [switch]$Render,
    [switch]$Quick
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$save=Join-Path $root "QA/Standalone/$Name/Saved/Checks"
$cases=[ordered]@{
    heronWornCourt='60 -RiverSeams'
    heronBankRinse='60 -RiverSeams'
    heronBladeChase='60'
    heronShatter='60'
    heronWard='60'
    heronWardKin='60'
    heronBank='60'
    heronCoachCircuit='30'
    heronSpireSilk='60 -LampHour'
    heronSpireJourney='30 -LampHour'
    eddyFluxEastMillTouchFinishReeds='30'
    cragRoofDelay='30 -LampHour'
    dyerMillFlowAskRun='30 -LampHour'
    brushAtlas='30 -RiverTitles'
    watchGalleryLineReady='30 -LampHour'
    peonyBoxAllShadeStoryKeysGoldCarpRun='30 -LampHour'
}
if($Quick -and $Include.Count){throw 'Use -Quick or -Include, not both.'}
if($Quick){$Include=@('heronWornCourt','heronBankRinse','heronBladeChase','heronShatter','heronWard','brushAtlas','watchGalleryLineReady')}
foreach($key in $Include){
    if(!$cases.Contains($key)){throw "Not a route: $key"}
}
foreach($key in $cases.Keys){
    if($Include.Count -and $Include -notcontains $key){continue}
    $hz,$flags=$cases[$key].Split(' ',2)
    $probe=$key+'QA'+$Tag
    # Walk the same logic without a renderer by default. The bell and the
    # zipline require the audio mixer even for a headless check.
    $silent=!$Render -and $key -ne 'watchGalleryLineReady'
    $file=Join-Path $save "$probe/report.json"
    Write-Host "Checking $probe"
    & (Join-Path $PSScriptRoot 'test_game.ps1') -Name $Name -Probe $probe -Width 1920 -Height 1080 -Quiet -Hz $hz `
        -NoAudio:$silent -NoGraphics:(!$Render) -Timeout 900 -Options "-CoreLimit=6 -RiverFoley $flags" | Out-Null
    $result=Get-Content -LiteralPath $file -Raw -Encoding UTF8 | ConvertFrom-Json
    if($result.case -cne $probe -or !$result.fixed_time_step -or $result.null_rhi -ne (!$Render) -or
       !$result.pass -or $result.resets -ne 0){throw "Unexpected run state in $file"}
    if($key.StartsWith('heron') -and
        ($result.robe_points -lt 1108 -or $result.silk_steps -le 0 -or $result.coat_motion -le 0)){
        throw "Missing cloth simulation. See $file"
    }
    if($flags -match '-RiverSeams' -and $result.seam_samples -le 0){throw "No seam trace in $file"}
    if($key -eq 'heronBankRinse' -and ($result.both_panels -lt .48 -or $result.both_boots -lt .48 -or
        $result.swam -lt 2 -or $result.after -gt .02)){throw "Failed silt and rinse cycle in $file"}
    if($key -eq 'watchGalleryLineReady' -and ($result.outlook_frames -lt 655 -or $result.outlook_cut -or
       $result.bell_pan -gt 43 -or $result.bell_metres -gt 10 -or
       $result.cable_metres -lt 4 -or $result.grip_pan -gt 119)){throw "Inspect the watchtower camera in $file"}
    if($key -eq 'watchGalleryLineReady' -and $result.cable_sounds -lt 2){throw "Lost bell or cable sound in $file"}
    if($Render -and $key -eq 'brushAtlas' -and !(Test-Path -LiteralPath (Join-Path $save "$probe/Overview.png"))){
        throw "No atlas overview in $save/$probe"
    }
    [pscustomobject]@{Route=$key;Hz=[int]$hz;Rendered=!$result.null_rhi;Passed=$result.pass;Report=$file}
}
