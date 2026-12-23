# Collect actual pipeline uses in a Development build, then expand the
# records against stable keys from the SAME cook. No driver cache is shipped.
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name,
    [ValidatePattern('^[0-9]{1,14}$')][string]$Tag=(Get-Date -Format 'yyyyMMddHHmmss'),
    [switch]$Record,
    [string[]]$Include=@(),
    [switch]$Install
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$engine=& (Join-Path $PSScriptRoot 'engine_path.ps1')
$save=Join-Path $root "QA/Standalone/$Name"
$keys=Join-Path $root 'Saved/Cooked/Windows/Bianjing/Metadata/PipelineCaches'
$ship=Join-Path $root 'Build/Windows/PipelineCaches'
$leaf='Crossing_Bianjing_PCD3D_SM6.spc'
$format='PCD3D_SM6'
$routes=[ordered]@{
    grainPaceTitle='30 -RiverTitles'
    heronBladeChase='60'
    heronShatter='60'
    heronLoftCross='30'
    heronEavesPathsOnlySchoolGateFollow='30'
    heronEavesViews='30 -LampHour'
    heronEavesVisitDebateHUD='30'
    heronEavesReedsPouchHUD='30'
    heronEavesReedsTracesHUD='30'
    heronEavesReedsVersesHUD='30'
    heronEavesReedsCastHUD='30'
    heronEavesReedsGearHUD='30'
    heronEavesReedsFittingsHUD='30'
    heronEavesViewsMasonry='30'
    heronEavesReedsGiftsCatchHUD='30 -RiverBones'
    heronEavesReedsGleanHUD='30'
    heronEavesReedsExamineHUD='30'
    heronEavesCabinetHUD='30'
    heronEavesIntervalsHUD='30 -RecitalTest -ScoreTest'
    heronEavesVisitOnlyTeaHUD='30'
    heronEavesChimesCloseHUD='30'
    heronEavesGlassHUD='30'
    heronEavesSlateHUD='30'
    heronCowlSoarFlickKeysDash='60'
    heronBankRinse='30 -RiverSeams'
    heronEavesHarvestPanorama='30'
    watchGalleryLineReady='30'
    heronSpirePendantsMotifs='30'
    heronEavesQuietRooms='30 -ScoreTest'
    heronSpireSilk='30 -LampHour'
}
foreach($key in $Include){
    if(!$routes.Contains($key)){throw "Unknown route $key"}
}
$plate=Join-Path $root "QA/Pipelines/$Name/$Tag/$([guid]::NewGuid().ToString('N').Substring(0,8))"
New-Item -ItemType Directory -Path $plate |Out-Null
foreach($lib in @('Global','Bianjing')){
    $key=Join-Path $keys "ShaderStableInfo-$lib-$format.shk"
    if(!(Test-Path -LiteralPath $key -PathType Leaf)){throw "Run a full Windows cook first. Missing $key"}
    Copy-Item -LiteralPath $key -Destination $plate
}
$reports=@()
foreach($key in $routes.Keys){
    if($Include.Count -and $key -notin $Include){continue}
    $scene=$key+'QA'+$Tag
    if($Record){
        $hz,$extra=$routes[$key].Split(' ',2)
        $options="-CoreLimit=6 -RiverFoley -NoRiverShots -logPSO -ini:Engine:[ConsoleVariables]:r.ShaderPipelineCache.ExcludePrecachePSO=1 -ini:Engine:[ConsoleVariables]:r.ShaderPipelineCache.OnlyOpenUserCache=1 $extra"
        Write-Host "Recording $scene"
        & (Join-Path $PSScriptRoot 'test_game.ps1') -Name $Name -Probe $scene -Width 1920 -Height 1080 `
            -Quiet -Hz $hz -Timeout 1200 -Options $options | Out-Null
    }
    $log=Join-Path $save "$scene.log"
    $check=Get-Content -LiteralPath (Join-Path $save "Saved/Checks/$scene/report.json") -Raw -Encoding UTF8 |ConvertFrom-Json
    if($check.case -cne $scene -or !$check.pass -or $check.null_rhi -or $check.resets -or
       !(Select-String -LiteralPath $log -SimpleMatch "BIAN $scene PASS" -Quiet)){
        throw "Only successful rendered routes can be expanded. Check $log"
    }
    if(Select-String -LiteralPath $log -SimpleMatch 'Opened FPipelineCacheFile:' -Quiet){
        throw "Unexpected pre-existing cache during recording. Check $log"
    }
    # Use only the record named by this route, never a glob of old play sessions.
    $line=Select-String -LiteralPath $log -SimpleMatch 'Base name for record PSOs is ' | Select-Object -Last 1
    if(!$line -or $line.Line -notmatch '([a-zA-Z0-9+_.-]+Bianjing_PCD3D_SM6_[a-zA-Z0-9]+\.rec\.upipelinecache)\s*$'){
        throw "No D3D12 recording. Check $log"
    }
    $rec=$Matches[1]
    $file=Join-Path $save "Saved/CollectedPSOs/$rec"
    if(!(Test-Path -LiteralPath $file -PathType Leaf)){throw "Missing $file"}
    Copy-Item -LiteralPath $file -Destination $plate
    $reports+=[PSCustomObject]@{Probe=$scene;Recording=$rec;Bytes=(Get-Item -LiteralPath $file).Length}
}
$reports|Export-Csv -LiteralPath (Join-Path $plate 'Inputs.csv') -NoTypeInformation -Encoding UTF8
$dest=Join-Path $plate $leaf
$log=Join-Path $plate 'Expand.log'
& "$engine/Binaries/Win64/UnrealEditor-Cmd.exe" (Join-Path $root 'Bianjing.uproject') `
    -run=ShaderPipelineCacheTools expand "$plate/*.rec.upipelinecache" "$plate/*.shk" "$dest" `
    -nullrhi -unattended -NoSplash -NoSound -stdout -CoreLimit=6 *> $log
$code=$LASTEXITCODE
Select-String -LiteralPath $log -Pattern 'PSOs|stable cache file|Error:|Failed to expand'|Select-Object -Last 10|ForEach-Object Line
if($code -ne 0 -or !(Test-Path -LiteralPath $dest -PathType Leaf) -or (Get-Item -LiteralPath $dest).Length -lt 64){
    throw "No usable stable cache. Check $log"
}
Get-FileHash -LiteralPath $dest
if($Install){
    New-Item -ItemType Directory -Force -Path $ship|Out-Null
    Copy-Item -LiteralPath $dest -Destination (Join-Path $ship $leaf) -Force
    Write-Host "Installed $leaf. Run a new full Windows cook and check first launch."
}
