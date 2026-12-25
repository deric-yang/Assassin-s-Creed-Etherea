# Exercise the new places in a staged game. Leave the user's ordinary
# save folder untouched. Paper conversations are deterministic and offline.
param(
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='InkEaves',
    [ValidatePattern('^[0-9]{1,14}$')][string]$Tag=(Get-Date -Format 'yyyyMMddHHmmss'),
    [string[]]$Include=@(),
    [switch]$Render,
    [switch]$Measure,
    [switch]$Lens,
    [string]$Python=''
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$save=Join-Path $root "QA/Standalone/$Name/Saved/Checks"
$routes=[ordered]@{
    heronCowl='60 -RiverBones'
    heronCowlDash='60 -RiverBones'
    heronCowlRipple='60 -RiverBones'
    heronCowlBrake='30 -RiverBones'
    heronCowlDepart='60 -RiverBones'
    heronCowlExchange='60 -RiverBones'
    heronCowlSoar='60 -RiverBones'
    heronCowlSoarFlickKeys='60 -RiverBones'
    heronCowlSoarFlickKeysDash='30 -RiverBones'
    riverwalkOnePalms='60 -RiverBones'
    paperKiteRunPalms='60 -RiverBones'
    peonyShowRunSilkHands='60 -RiverBones'
    watchGalleryLineReadyPalms='60 -RiverBones'
    cragRoofDelay='60 -RiverSeams'
    heronLoftSteps='30'
    heronLoftRidges='30'
    heronLoftRidgesSprint='60'
    heronLoftRidgesOblique='30'
    heronLoftRidgesAlong='30'
    heronLoftCross='60'
    heronLoftWindowClear='30'
    heronLoftWindowSweep='60'
    heronLoftWindowSweepSkewPanDash='24'
    heronLoftWindowSweepLeapTurn='30'
    heronLoftShelterKeys='30'
    heronLoftShelterKeysCancel='60'
    heronCoachCurb='30'
    heronCoachCurbTalk='30'
    heronCoachCircuit='30'
    heronCoachBywayCircuitWards='30'
    heronCoachSalt='30 -RiverBones'
    heronCoachBywayRoad='30'
    heronSpire='30'
    heronSpireSilkPalms='60 -LampHour -RiverBones'
    heronSpireSilkOblique='30'
    heronEavesPaths='30'
    heronEavesFootings='30'
    heronEavesCabinetHUD='30'
    heronEavesReedsExamineHUD='30'
    heronEavesHarvestHUD='60 -RiverBones'
    heronEavesHarvestAbort='30'
    heronEavesHarvestCrops='30'
    heronEavesHarvestCropsFence='30'
    heronEavesHarvestBanks='30'
    heronEavesHarvestBanksSkew='30'
    heronEavesGuests='30'
    heronEavesReedsHistory='30'
    heronEavesReedsWitnessHUD='30'
    heronEavesReedsVersesHUD='30'
    heronEavesReedsGround='30'
    heronEavesReedsTracesHUD='30'
    heronEavesReedsCastHUD='30'
    heronEavesReedsGiftsHUD='30'
    heronEavesReedsGiftsCatchHUD='30 -RiverBones'
    heronEavesReedsPouchHUD='30'
    heronEavesReedsGearHUD='30'
    heronEavesReedsFittingsHUD='30'
    heronEavesMeadowHUD='60 -RiverBones -RecitalTest'
    heronEavesMeadowAbort='30 -RecitalTest'
    heronEavesChimes='60 -RiverBones'
    heronEavesVisitHandsAll='60 -RiverBones'
    heronEavesVisitOnlyLeafDrumHands='60 -RiverBones'
    heronEavesVisitOnlyLeafDrumHandsReverse='60 -RiverBones'
    heronEavesVisitOnlyLeafDrumHandsWithdraw='60 -RiverBones'
    heronEavesVisitOnlyLeafDrumHandsReverseWithdraw='30 -RiverBones'
    heronEavesVisitHUD='30'
    heronEavesVisitOnlyRegisterPilgrimHUD='30'
    heronEavesTutor='30'
    heronEavesTutorLeaves='30'
    heronEavesVisitDebateHUD='30'
    heronEavesVisitOnlyLecturerFolioHUD='30'
    heronEavesSlateHUD='30'
    heronEavesBalcony='30'
    heronEavesBalconyGateTurn='30'
    heronEavesBalconyGateTurnMouseKeys='30'
    heronEavesBalconyGateTurnMouseLimitsKeys='30'
    heronEavesChartHUD='24 -HoldSilk'
}
if($Render){
    $routes.heronEavesTitleHUD='30 -RiverTitles'
    $routes.heronEavesTitleEarlyHUD='30 -RiverTitles'
    $routes.heronCowlWristStudy='60 -RiverBones'
    $routes.heronEavesGlassHUD='30'
    $routes.heronEavesGlassPoppyHUD='30 -RiverDress=PaintedSleeves'
    $routes.heronEavesReedsGearNeedleAlbumHUD='30'
    $routes.heronEavesViews='30 -LampHour'
    $routes.heronEavesViewsBelfry='30'
    $routes.heronEavesViewsAirs='30'
    $routes.heronEavesViewsMasonry='30'
    $routes.heronEavesIntervalsHUD='30 -RecitalTest -ScoreTest'
    $routes.heronEavesReedsHistoryRecallHUD='30 -RecitalTest'
    $routes.heronEavesReedsHistoryAfterwordHUD='30 -RecitalTest'
    $routes.heronEavesReedsAlbumHUD='30'
    $routes.heronEavesReedsGleanHUD='30'
    $routes.heronEavesRecitalAssetsHUD='30 -RecitalTest'
    $routes.heronEavesQuietRoomsHUD='30 -ScoreTest'
    $routes.heronEavesQuietRoomsReaders='24 -ScoreTest'
    $routes.heronSpirePendants='30 -LampHour'
    $routes.heronEavesEarshotHUD='30 -RecitalTest'
    $routes.heronEavesVisitPortraitsHUD='30 -RecitalTest'
    $routes.heronEavesVisitOnlyTeaHUD='30'
    $routes.heronEavesVisitOnlyTeaBoilHUD='30'
    # Render the same mix heard by the listener to a private test file.
    $mix='30 -ScoreTest -NoRiverShots -ini:Engine:[ConsoleVariables]:au.nrt.RenderEveryTick=0 -ini:Engine:[ConsoleVariables]:au.NeverMuteNonRealtimeAudioDevices=1 -ini:Engine:[Audio]:UseAudioThread=false -ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1 -DeterministicAudio -RiverMix'
    $routes.heronEavesRecitalAssetsUncut="$mix -RecitalTest"
    $routes.heronEavesEastWind=$mix
    $routes.heronEavesEastWindSustain=$mix
    $routes.heronEavesQuietRoomsEcho=$mix
    $routes.heronEavesHarvestPanorama='30'
    $routes.heronEavesHarvestCropsViews='30'
    $routes.heronEavesHarvestCropsFenceFollowViews='30'
    $routes.heronEavesHarvestBanksFewViews='30'
    $routes.heronCoachVerge='30'
    $routes.heronCoachVergeWalk='30'
    $routes.heronLoftViews='30'
    $routes.heronEavesSurvey='20'
}
foreach($key in $Include){
    if(!$routes.Contains($key)){throw "Unknown or disabled route $key. Check -Render."}
}
$skins=@($routes.Keys | Where-Object {
    (!$Include.Count -or $Include -contains $_) -and $routes[$_] -match '-RiverBones'
})
if($Measure -and $skins.Count){
    # The installation tests work off the cooked game alone. Only the
    # optional skin replay needs a separate local authoring checkout.
    $cast=@('NightHeron')
    if($skins -contains 'peonyShowRunSilkHands'){$cast+='Musician'}
    if($skins -contains 'heronCoachSalt'){$cast+=@('Fisher','Woodworker','Hauler')}
    foreach($actor in $cast){
        $mesh="SourceAssets/Characters/$actor/Prepared/Flow/$actor.glb"
        if(!(Test-Path -LiteralPath (Join-Path $root $mesh) -PathType Leaf)){
            throw "Skin replay requires local $mesh. Remove -Measure to test the staged game without source meshes."
        }
    }
    if(!$Python){$Python=Join-Path $root 'Local/py/Scripts/python.exe'}
    if(!(Test-Path -LiteralPath $Python)){throw 'Pass -Python with the full path to the analysis environment.'}
    & $Python -c 'import numpy, scipy, trimesh, PIL'
    if($LASTEXITCODE -ne 0){throw 'Skin replay requires NumPy, SciPy, trimesh and Pillow.'}
}
if($Lens){
    if(!$Python){$Python=Join-Path $root 'Local/py/Scripts/python.exe'}
    foreach($loft in 'CottonLoft','SundryLoft','PrecinctBooks','Gate','Lookout','Merlon','SutraCrown','SutraRing5','SutraTurn','TideCrown','TideRing5','VotiveCrown','VotiveRing5','IncenseCrown','IncenseRing5'){
        $mesh="SourceAssets/Architecture/SM_$loft.glb"
        if(!(Test-Path -LiteralPath (Join-Path $root $mesh) -PathType Leaf)){
            throw "Camera checks require local $mesh. Omit -Lens to run the install tests on their own."
        }
    }
    & $Python -c 'import numpy, scipy, trimesh, embreex'
    if($LASTEXITCODE -ne 0){throw 'Camera replay needs NumPy, SciPy, trimesh and embreex.'}
}
foreach($key in $routes.Keys){
    if($Include.Count -and $Include -notcontains $key){continue}
    $hz,$argsText=$routes[$key].Split(' ',2)
    $probe=$key+'QA'+$Tag
    $file=Join-Path $save "$probe/report.json"
    $w,$h=if($key -eq 'heronEavesSurvey'){3072,1728}else{1920,1080}
    if($argsText -match '-RiverMix'){$w=960;$h=540}
    $foley=if($argsText -match '-RiverMix'){''}else{'-RiverFoley'}
    $audio=$Render -or $key -match 'Cowl|GalleryLine|SpireSilk|Chimes|HarvestHUD|HarvestAbort|Meadow|LoftSteps|LoftCross'
    Write-Host "Checking $probe"
    & (Join-Path $PSScriptRoot 'test_game.ps1') -Name $Name -Probe $probe -Width $w -Height $h -Quiet -Hz $hz `
        -NoAudio:(!$audio) -NoGraphics:(!$Render) -Timeout 1800 -Options "-CoreLimit=6 $foley $argsText" | Out-Null
    $r=Get-Content -LiteralPath $file -Raw -Encoding UTF8 |ConvertFrom-Json
    if($r.case -cne $probe -or !$r.fixed_time_step -or $r.null_rhi -ne (!$Render) -or
       !$r.pass -or $r.resets -ne 0){throw "Unexpected run state. Inspect $file"}
    if($Render -and ($key -eq 'heronCowlWristStudy' -or $key -like 'heronEavesTitle*') -and
       ($r.subject_checks -lt 1 -or $r.subject_missing -ne 0)){
        throw "No drawable character during picture checks in $file"
    }
    if($key -in 'riverwalkOnePalms','paperKiteRunPalms','heronEavesVisitHandsAll' -and
       ($r.kneel_pairs -lt 60 -or $r.kneel_tests -lt 32*$r.kneel_pairs -or
        $r.kneel_missing -or $r.kneel_slips -or $r.leading_gap_cm -gt 1.35 -or
        $r.trailing_gap_cm -gt 1.35 -or $r.kneel_depth_cm -gt .55)){
        throw "Inspect kneeling foot placement and floor collision in $file"
    }
    $expected=if($key -eq 'heronCowlRipple'){6}else{2}
    if($key -like 'heronCowl*' -and ($r.blade_switches -ne $expected -or $r.veil_steps -lt 120 -or
       $r.veil_flutter_cm -le .1 -or $r.wrist_edge_cm -lt 21.93 -or $r.wrist_edge_cm -gt 22.36 -or
       $null -eq $r.rigid_edge_error_cm -or $r.rigid_edge_error_cm -gt .001 -or
       $null -eq $r.wrist_rail_error_cm -or $r.wrist_rail_error_cm -gt .001 -or
       $r.wrist_gap_cm -gt 7 -or $r.edge_cuts_coat -or $r.edge_cloth_cm -lt 1.5)){
        throw "Missing veil simulation or wrist-blade travel in $file"
    }
    if(($key -eq 'heronCowlExchange' -and $r.wrist_and_sword -lt .2) -or
       ($key -like 'heronCowlSoar*' -and $r.wrist_in_air -lt .3) -or
       ($key -like 'heronCowlSoarFlickKeys*' -and ($r.air_requests -ne 2 -or $r.air_clicks -ne 2 -or $r.air_inputs -ne 8)) -or
       ($key -match '^heronCowl(Brake|Depart|Dash|SoarFlickKeysDash)$' -and $r.wrist_speed -lt 418)){
        throw "Missing wrist-blade transition in $file"
    }
    if($key -like 'heronLoftRidges*' -and ($r.profiles -lt 65 -or $r.ridge_out -ne $r.profiles -or
       $r.ridge_back -ne $r.profiles -or $r.blocked_ridges -or $r.missing -or $r.verge_miss -or
       $r.ridge_void -or $r.ridge_clip -or $r.shoe_frames -ne $r.ridge_samples -or
       $r.shoe_contacts -lt (220*$r.shoe_frames) -or $r.shoe_frames -lt 2200 -or
       $r.tile_through -or $r.knee_backwards -or $r.knee_bend -gt 151.5)){
        throw "Check the roof crossing, sole clearance and knee alignment in $file"
    }
    if($key -eq 'heronLoftShelterKeys' -and ($r.screens -ne 19 -or $r.input_events -ne 76 -or
        $r.hid -ne 38 -or $r.sheltered -ne 114 -or $r.peeked -ne 57 -or $r.direct_view -ne 57 -or
        $r.stood -ne 19 -or $r.knee_bend -gt 145 -or $r.shoe_frames -lt 2000 -or
        $r.hem_checks -ne 38 -or $r.hem_pins -lt 800000 -or $r.hem_through -or $r.hem_strain -gt .15 -or
        $r.through_crate -or $r.tile_through -or $r.knee_backwards)){
        throw "Check the crouch, peek, occlusion or boot contact in $file"
    }
    if($key -eq 'heronLoftShelterKeysCancel' -and ($r.low_start -ne 6 -or $r.released -ne 6 -or
        $r.action_taken -ne 6 -or $r.lost_action -or $r.on_stack -ne 1 -or $r.back_on_roof -ne 1 -or
        $r.peak_head -gt 10.5 -or $r.anchor_error_cm -gt .1 -or $r.blows -ne 1 -or $r.jump_height -lt 70 -or $r.climb_height -lt 120)){
        throw "Check the crouch transition into traversal, survey or combat in $file"
    }
    if($key -eq 'heronLoftSteps' -and ($r.sampled -lt 1053 -or $r.gable_samples -lt 342 -or
       $r.verge_miss -or $r.exposed_wall -or $r.inside -lt 9 -or
       $r.open_shafts -ne $r.inside -or $null -eq $r.mark_error_cm -or $r.mark_error_cm -gt .1 -or
       $r.exits -ne $r.inside -or $r.ropes -lt 13 -or $r.bridges -lt 15 -or
       $r.return_ropes -ne $r.ropes -or $r.return_bridges -ne $r.bridges -or $r.missing -or $r.failed)){
        throw "Missing a sloped roof, shop or return crossing in $file"
    }
    if($key -eq 'heronLoftSteps' -and ($r.heard_planks -ne (2*$r.bridges) -or
       $r.heard_cords -ne (2*$r.ropes) -or $r.missing_tread -or $r.wrong_tread -or
       $r.repeat_last_two -or $r.crossing_contacts -lt 120)){
        throw "Wrong or missing foot contacts over a plank or rope in $file"
    }
    if($key -eq 'heronEavesPaths'){
        $districts=Get-Content -LiteralPath (Join-Path $root 'Content/River/Data/Precincts.json') -Raw -Encoding UTF8 |ConvertFrom-Json
        $itinerary=$districts.names.Count
        if($itinerary -lt 44 -or $itinerary -ne @($districts.routes.PSObject.Properties).Count -or
           $r.walks -ne (2*$itinerary) -or $r.route_metres -lt 3000 -or $r.route_stops){
            throw "Not all precinct and riverside routes were walked twice in $file"
        }
    }
    if($key -eq 'heronEavesFootings' -and ($r.ledges -lt 18 -or $r.ledge_cm -gt .1)){
        throw "Inspect the mountain landings and real contacted ledges in $file"
    }
    if($key -eq 'heronEavesCabinetHUD' -and ($r.rim_grips -lt 78 -or $r.rim_palm_cm -gt .55 -or
       $r.left_grips -lt 24 -or $r.right_grips -lt 54 -or $null -eq $r.rim_normal_error -or $r.rim_normal_error -gt .11 -or
       $r.printings -ne 3 -or $r.sweep_dps -gt 84)){
        throw "Check the handwheel, inscription, binding and return in $file"
    }
    if($key -eq 'heronEavesIntervalsHUD' -and ($r.corrected_apart -ne 3 -or $r.inlay_faces -lt 10000 -or
       $r.winds_heard -ne 6 -or $r.case_inspections -lt 8 -or $r.pod_mix_drift -gt .002)){
        throw "Inspect all three ceiling riddles, the earned bronze and the six refrains in $file"
    }
    if($key -eq 'heronEavesReedsExamineHUD' -and $r.studies -ne 6){
        throw "Study and reverse all six original pieces of evidence in $file"
    }
    if($key -eq 'heronEavesViewsMasonry' -and $r.plates -lt 29){throw "Insufficient hill detail images in $file"}
    if($key -eq 'heronEavesGuests' -and ($r.guests -lt 125 -or $r.routes -lt 20 -or $r.samples -lt 3300 -or $r.stools -ne 5 -or $r.reading_feet -ne 10)){
        throw "Incomplete attendance or wayfinding sample in $file"
    }
    if($key -eq 'heronLoftWindowClear' -and ($r.cleared_tiles -ne 18 -or $r.jumped -ne 18 -or $r.guided_drops -or $r.offscreen -or $r.in_coat)){
        throw "Follow camera took over during a jump across a roof opening in $file"
    }
    if($key -like 'heronLoftWindowSweep*' -and ($r.landed_inside -ne 36 -or $r.guided_drops -ne 36 -or
       $r.offscreen -or $r.no_lens -or $r.in_coat -or $r.stalled_lens)){
        throw "Lost chase camera in $file"
    }
    if($key -like 'heronEavesBalcony*' -and ($r.departures -ne 3 -or $r.balcony_views -lt 2400)){
        throw "Missing early returns or gallery views in $probe"
    }
    if($key -like 'heronEavesBalconyGateTurnMouse*' -and ($r.mouse_pitch -ne 8 -or $r.inverted -or
       ($key -like '*LimitsKeys' -and ($r.gate_lookup -ne 4 -or $r.gate_lookdown -ne 4)))){
        throw "Missing real mouse approaches at the water gate in $probe"
    }
    if($key -like 'heronSpireSilk*' -and ($r.panorama_sharp -or $r.pinches -le 100 -or $r.bell_clips -ne 8 -or
       $r.interruptions -ne 1 -or $r.camera_degrees_per_sec -gt 43 -or $r.camera_cm_per_sec -gt 570 -or
       $r.upper_light -ne 4 -or $r.lit_landings -ne 20 -or $r.wave_samples -lt (26*[double]$hz))){
        throw "Inspect the bell approach, panorama and return in $file"
    }
    if($key -in 'heronCoachVerge','heronCoachVergeWalk'){
        if($r.verge_samples -lt 12*[double]$hz -or $r.png_saved -ne 38){
            throw "Missing views from the two marks beside the oil shops in $file"
        }
        if($Lens){
            $trace=Join-Path $root "QA/Standalone/$Name/$probe.log"
            $walkArgs=@()
            if($key -eq 'heronCoachVergeWalk'){$walkArgs+=@('--walk')}
            & $Python (Join-Path $PSScriptRoot 'verge_lens.py') $trace --hz $hz --check @walkArgs
            if($LASTEXITCODE -ne 0){throw "Inspect the posts or lamps in $probe"}
        }
    }
    if($Lens -and $key -match '^heron(EavesBalcony|SpireSilk)'){
        & $Python (Join-Path $PSScriptRoot 'lookout_lens.py') --installed $Name --check $probe
        if($LASTEXITCODE -ne 0){throw "Inspect the view from the gallery in $probe"}
    }
    if($Lens -and ($key -like 'heronLoftWindow*' -or $key -eq 'heronLoftCross')){
        & $Python (Join-Path $PSScriptRoot 'loft_lens.py') --installed $Name --check $probe
        if($LASTEXITCODE -ne 0){throw "Check the roof aperture above $probe"}
    }
    if($key -eq 'watchGalleryLineReadyPalms' -and ($r.outlook_frames -lt 1310 -or $r.outlook_cut -or
       $r.bell_pan -gt 43 -or $r.bell_metres -gt 10 -or
       $r.bell_metres -lt 4 -or $r.cable_metres -lt 4 -or $r.grip_pan -lt 14 -or
       $r.grip_pan -gt 119 -or $r.cable_sounds -ne 2)){
        throw "Discontinuous view or missing sound from the bell to the wharf in $file"
    }
    if($key -eq 'heronCoachBywayCircuitWards' -and ($r.shortest_alley -lt 32.1 -or $r.laps -lt 6 -or
       $r.laps_dyers -lt 2 -or $r.laps_salt -lt 2 -or $r.laps_silk -lt 2 -or
       $r.mapped_spurs -lt 17000 -or $r.missing_road -or $r.road_rise -ge 5 -or $r.arrival_at_pagoda -lt 1)){
        throw "Incomplete second journeys in $file"
    }
    if($key -eq 'heronCoachSalt' -and ($r.salt_holds -lt 730 -or $r.rein_error -gt .4)){
        throw "Lost rein contact in $file"
    }
    if($key -like 'heronCoach*Circuit*' -and ($r.berths -lt 6 -or $r.unloading_seconds -lt 20 -or
       $r.hoofs -lt 60 -or !$r.stops -or !$r.restarts)){
        throw "Coaches did not call, yield and resume service in $file"
    }
    if($key -eq 'heronLoftCross' -and ($r.travel_m -lt 41 -or $r.descent_seconds -lt .34 -or
       $r.drop_cm -lt 390 -or !$r.inside -or !$r.line -or !$r.plank -or
       $r.tile_steps -lt 8 -or $r.plank_steps -lt 7 -or $r.cord_steps -lt 3 -or
       $r.wooden_steps -lt 2 -or $r.repeat_last_two)){
        throw "Missing a continuous crossing in $file"
    }
    if($key -like '*LeafDrumHands*' -and ($r.visits -ne 1 -or $r.LeafDrum_pairs -lt 3 -or
        $null -eq $r.LeafDrum_turn -or $r.LeafDrum_turn -gt .11 -or $r.LeafDrum_cm -gt .55 -or $r.wrong_palm)){
        throw "Inspect the direction of the palm on the moving rail in $file"
    }
    if($key -eq 'heronEavesVisitHandsAll' -and ($r.visits -lt 87 -or $r.guests -lt 125 -or $r.wrong_palm)){
        throw "Missing sites, people or inward contact in $file"
    }
    if($key -eq 'heronEavesChimes' -and ($r.strikes -ne 6 -or $r.listen -lt 8 -or !$r.closed -or
        $r.paired_hands -lt 60 -or $null -eq $r.chime_grip_cm -or $r.chime_grip_cm -ge .3 -or $r.rod_angle -ge 4 -or $r.wrong_palm)){
        throw "Missing a note, grip or reunion in $file"
    }
    if($key -match '^heronEavesHarvestBanks'){
        # The four-camera review visits one inlet per bank. Both full
        # traversal routes below the dykes still visit all sixteen.
        $inlets=if($key -eq 'heronEavesHarvestBanksFewViews'){4}else{16}
        if($r.returned_banks -ne $inlets -or $r.water_entries -ne $inlets -or
           $r.bank_exits -ne $inlets -or $r.stranded -or $r.afloat -lt (25*$inlets/16) -or
           $r.cresting -lt (8*$inlets/16)){
            throw "Inspect wading and swimming along the outer banks in $file"
        }
    }
    if($key -match '^heronEavesHarvestCrops'){
        $fence=$key.Contains('Fence')
        $trips=if($fence){3}else{6}
        if($r.traversed_lots -ne $trips -or ($fence -and ($r.cane_stops -ne 3 -or $r.stop_gap_cm -gt 57)) -or
           $r.ears -le 85 -or $r.no_field -or $r.cut_cm -ge .01 -or $r.before_cm -le 50 -or $r.after_cm -ge 3){
            throw "Inspect the reed fence, gaps, crop displacement and recovery in $file"
        }
    }
    if($key -in 'heronEavesHarvestHUD','heronEavesHarvestAbort' -and ($r.visits -lt 7 -or $r.pumps -ne 3 -or
       $r.water -lt .99 -or $r.fish -ne 1 -or !$r.returned -or !$r.released -or !$r.whistles -or
       $r.wrong_palm -or $r.stick_cm -ge .49 -or $r.held -lt 80 -or $r.axis -ge 4 -or
       ($key -eq 'heronEavesHarvestHUD' -and $r.mistakes -ne 1))){
        throw "Inspect the two gear trains, the catch and the whistle in $file"
    }
    if(($key -eq 'heronEavesMeadowHUD' -and $r.voices -ne 8) -or
       ($key -eq 'heronEavesMeadowAbort' -and $r.voices -ne 9)){
        throw "Listen to the hosts of the four yards in $file"
    }
    if($key -like 'heronEavesMeadow*' -and ($r.stamps -ne 4 -or $r.yard_marks -ne 8 -or
       $r.trimmings -ne 7 -or $r.tunes -ne 3 -or $r.slips -ne 1 -or $r.hits -ne 1 -or $r.drops -ne 1 -or
       $r.wrong_palm -or $r.buried -or $r.yard_grips -lt 400 -or $r.yard_grip_cm -ge .49 -or
       $r.sag_error -gt .01 -or $r.Pitchpot_eye_deg_s -gt 90 -or $r.SpringKite_eye_deg_s -gt 32 -or
       $r.Silkworm1_axis -gt 7 -or $r.Bamboo0_axis -gt 7 -or $r.SpringKite1_axis -gt 7 -or $r.SpringKite0_axis -gt 7)){
        throw "Check rural hand contacts, props and flight in $file"
    }
    if($key -eq 'heronEavesSlateHUD' -and $r.high_pin -ne 1){
        throw "Missing roof guide or streetside beacon in $file"
    }
    if($key -eq 'heronEavesChartHUD' -and ($r.bare_checks -ne 3 -or $r.pages -ne 65 -or $r.covered1 -le .75 -or
       $r.wrong_region -or $r.wrong_outskirts -or $r.covered -or
       $r.local_hints -ne 11 -or $r.checked_hints -ne 715 -or
       $r.roof_routes -ne 37 -or $r.trace_checks -ne 407 -or $r.hidden_roads -lt 37 -or
       $r.covered10 -ne 0 -or $r.hidden_turns -lt 35)){
        throw "Incomplete chart, turn or fog sequence in $file"
    }
    if($key -eq 'heronEavesChartHUD'){
        $last=1.
        foreach($n in 1..10){
            $fraction=$r.("covered"+$n)
            if($null -eq $fraction -or $fraction -lt 0 -or $fraction -ge $last){
                throw "Missing or out-of-order fog reveal $n in $file"
            }
            $last=$fraction
        }
    }
    if($key -eq 'heronSpirePendants' -and ($r.spindles -ne 20 -or $r.lit_parts -ne 20 -or
       $r.turning -lt .01 -or $r.widest -ge 121 -or $r.max_flight -ge 235 -or
       $r.anchor_height -gt 316.001 -or $r.anchor_radius -gt 20.01)){
        throw "Check hangers above all twenty landings in $file"
    }
    if($key -eq 'heronSpire' -and
       ($r.up -ne 100 -or $r.down -ne 100 -or $r.viewpoints -ne 4 -or $r.roundtrips -ne 4)){
        throw "Check the ascent and return through each staffed tower in $file"
    }
    if($key -eq 'heronEavesViews' -and ($r.plates -lt 134 -or $r.readers -ne 5)){throw "Check the lecture and shrine rooms in $file"}
    if($key -eq 'heronEavesViewsBelfry' -and $r.plates -ne 16){throw "Incomplete tower study in $file"}
    if($key -eq 'heronEavesViewsAirs' -and ($r.plates -ne 36 -or $r.air_stops -ne 36 -or $r.air_changes -ne 5)){
        throw "Check district music across the six walks in $file"
    }
    if($key -eq 'heronEavesReedsWitnessHUD' -and ($r.leads -ne 17 -or $r.places -ne 6)){throw "Not all leads were followed in $file"}
    if($key -eq 'heronEavesReedsVersesHUD' -and ($r.verses -ne 9 -or $r.articles -ne 5 -or $r.drift_cm_s -gt 228)){
        throw "Missing verses or broken floating cup in $file"
    }
    if($key -eq 'heronEavesReedsTracesHUD' -and ($r.readings -ne 27 -or $r.fresh -ne 15 -or $r.upper -ne 8 -or $r.balance -ne 22)){
        throw "Furnishings did not follow the current tale in $file"
    }
    if($key -eq 'heronEavesReedsGround' -and ($r.inspected_places -lt 61 -or $r.reading_rooms -ne 6 -or $r.invalid_places)){
        throw "Check the placement and sightlines of the buried articles and cast in $file"
    }
    if($key -eq 'heronEavesReedsHistoryRecallHUD' -and $r.voices_recalled -ne 2){throw "Missing oral accounts in $file"}
    if($key -eq 'heronEavesReedsHistoryAfterwordHUD' -and ($r.ending_art -ne 21 -or $r.opening_art -ne 6)){
        throw "Confirm the six opening pages and the 21 earned pictures in $file"
    }
    if($key -like 'heronEavesReedsHistory*' -and
       ($r.last_locations -ne 17 -or $r.recorded_endings -ne 21 -or $r.recorded_accounts -lt 42 -or $r.routes -ne 119 -or $r.scenes -ne 91 -or $r.outcomes -ne 21 -or $r.decisions -ne 673 -or
        $r.ran_out -ne 2 -or $r.walkaway -ne 2)){throw "Incomplete state and timeout coverage in $file"}
    if($key -eq 'heronEavesReedsCastHUD' -and ($r.actors -ne 17 -or $r.moves -ne 22 -or $r.codas -ne 6 -or $r.skipped -ne 3 -or $r.beat_clock -ne 1 -or !$r.unanswered)){
        throw "Missing actors, relocations or timed decisions in $file"
    }
    if($key -match '^heronEavesReedsGifts' -and ($r.chests -ne 7 -or $r.articles -ne 24 -or $r.balance -ne 6)){
        throw "Check the chests and seller's balance in $file"
    }
    if($key -eq 'heronEavesReedsGiftsCatchHUD' -and
       ($r.ring_frames -lt 47 -or $r.hold_frames -lt 395 -or
        $r.kneel_pairs -lt 917 -or $r.ring_cm -gt .122 -or $r.hold_cm -gt .122 -or
        ($Render -and ($r.png_saved -ne 89 -or $r.png_jobs -ne $r.png_saved)))){
        throw "Inspect the seven moving clasps and ten loose finds in $file"
    }
    if($key -eq 'heronEavesReedsGleanHUD' -and ($r.glean_total -ne 17 -or $r.real_views -ne 17 -or
        $r.found_notes -ne 17 -or $r.look_only -ne 17 -or $r.case_inspections -ne 18 -or
        $r.png_saved -ne 73 -or $r.png_jobs -ne $r.png_saved)){
        throw "Incomplete album, stamp or object handoff in $file"
    }
    if($key -match 'Reeds(Pouch|Album)' -and ($r.specimens -ne 60 -or
       ($Render -and ($r.captures -lt 112 -or $r.case_inspections -ne 112 -or $r.case_area -gt .95 -or $r.case_edge -gt .999)))){
        throw "Inspect turntable captures in $file"
    }
    if($key -eq 'heronEavesReedsFittingsHUD' -and
       ($r.fittings -ne 12 -or $r.fitting_details -ne 5 -or ($Render -and $r.case_inspections -lt 31))){
        throw "Check camera, trial components and inventory isolation in $file"
    }
    if($key -eq 'heronEavesGlassPoppyHUD' -and
       ($r.pattern -ne 4 -or $r.independent_dyes -lt 40 -or $r.reflections -lt 20)){
        throw "Check garment and face colour slots at the mirror in $file"
    }
    if($key -eq 'heronEavesReedsGearNeedleAlbumHUD' -and
       ($r.drop_cm_BankMantle -ge $r.drop_cm_CloudSilk - 12 -or $r.silk_strain -gt .116)){
        throw "Inspect the fall of the train after switching patterns in $file"
    }
    if($key -like 'heronEavesReedsGear*' -and
       ($r.blades -ne 6 -or $r.costumes -ne 6 -or $r.elapsed_WindBlade -lt 1)){
        throw "Check all equipment and three chained strikes in $file"
    }
    if($key -in 'heronEavesVisitOnlyTeaHUD','heronEavesVisitOnlyTeaBoilHUD' -and
       ($r.selected -ne 1 -or $r.missing -or $r.visits -ne 1)){
        throw "Inspect the conversation and tasting at the tea stall in $file"
    }
    if($key -eq 'heronEavesEarshotHUD' -and ($r.cast -ne 83 -or $r.porch_requests -ne 83 -or
       $r.started -ne 83 -or $r.moving_lips -ne 83 -or $r.distance -gt 210 -or $r.vowels -lt 83)){
        throw "Check public paths, volume, subtitles and lips in $file"
    }
    if($key -eq 'heronEavesVisitPortraitsHUD' -and
       ($r.portraits -ne 42 -or $r.silent_greeting -or $r.visits -ne 42)){
        throw "Check every conversational close-up and greeting in $file"
    }
    if($key -like '*RecitalAssets*' -and ($r.voices_assigned -ne 125 -or $r.cast_spoken -ne 42 -or
       $r.recital_assets -ne 787 -or $r.readings_unique -ne 241 -or
       $r.conversations -ne 120 -or $r.porches -ne 83 -or $r.visemes -ne 787 -or $r.voiced_frames -lt 200 -or
       $r.started -ne 10 -or $r.unprompted -lt 2 -or $r.missing_waves)){
        throw "Check local voices and face cues in $file"
    }
    if($key -eq 'heronEavesQuietRoomsReaders' -and
       ($r.reader_forms -ne 11 -or $r.reader_posts -ne 20 -or $r.reader_flips -ne 20 -or
        $r.off_book -or $r.reading_grips -lt 7100 -or $r.page_stretch -gt .002 -or
        $r.cover_tests -lt 7100 -or $r.cover_gap -gt .32)){
        throw "Check physical contact and page movement in $file"
    }
    if($key -in 'heronEavesQuietRoomsHUD','heronEavesQuietRoomsEcho' -and
       ($r.beds -ne 4 -or $r.repeats -ne 0 -or $r.power_error -gt .002 -or
        $r.touch_0 -lt 3 -or $r.touch_1 -lt 3 -or $r.touch_2 -lt 3 -or
        $r.leaf_frames -lt 8 -or $r.page_stretch -gt .002 -or $r.off_book -or $r.reading_grips -lt 900)){
        throw "Check reader, beads, broom, runnel and waterfall in $file"
    }
    if($key -eq 'heronEavesEastWind' -and
       ($r.tunes -ne 6 -or $r.transitions -ne 9 -or $r.power_error -gt .002 -or $r.simultaneous -lt 3)){
        throw "Incomplete transition or interruption checks in $file"
    }
    if($key -eq 'heronEavesEastWindSustain' -and
       ($r.tunes -ne 2 -or $r.transitions -ne 2 -or $r.cue_2_starts -ne 2 -or $r.power_error -gt .002)){
        throw "Incomplete loop and return test in $file"
    }
    if($argsText -match '-RiverMix'){
        $folder=Split-Path -Parent $file
        if(!(Test-Path -LiteralPath (Join-Path $folder 'Output.wav'))){throw "No stereo mix in $folder"}
        if($Measure){
            if(!$Python){$Python=Join-Path $root 'Local/py/Scripts/python.exe'}
            if($key -eq 'heronEavesQuietRoomsEcho'){
                & $Python (Join-Path $PSScriptRoot 'place_audit.py') $probe --base (Join-Path $root "QA/Standalone/$Name")
            }
            else{
                & $Python (Join-Path $PSScriptRoot 'east_wind_audit.py') $folder
            }
            if($LASTEXITCODE -ne 0){throw "Listen to the captured game audio in $folder"}
        }
    }
    if(($key -eq 'heronEavesVisitOnlyRegisterPilgrimHUD' -and
       ($r.visits -ne 2 -or $r.margin_clear -ne 1 -or $r.margin_added)) -or
       ($key -eq 'heronEavesVisitHUD' -and ($r.margin_added -ne 1 -or $r.margin_clear))){
        throw "Check the archive with and without the sculptor's clues in $file"
    }
    if($key -eq 'heronEavesTutorLeaves' -and ($r.paths -ne 567 -or $r.debate_answers -ne 336 -or $r.choices -ne 2835)){throw "Incomplete question book in $file"}
    if($key -eq 'heronEavesTutor' -and ($r.turns -ne 12 -or $r.kept -ne 10 -or
       $r.folio_back -ne 75 -or $r.folio_forward -ne 75 -or $r.oldest_kept -ne 12 -or $r.openings -ne 7 -or $r.debate_answers -ne 336)){throw "Unexpected dialogue length in $file"}
    if($key -in 'heronEavesVisitOnlyLecturerFolioHUD','heronEavesVisitDebateHUD' -and
       ($r.folio_seen -ne 1 -or $r.folio_closed -ne 1)){throw "Failed to review the answer in $file"}
    if($key -eq 'cragRoofDelay'){
        if($r.seam_samples -lt 300 -or $r.climb_m -lt 1 -or $r.robe_points -ne 1108){
            throw "Missing climb or long coat samples in $file"
        }
        if($Measure){
            if(!$Python){$Python=Join-Path $root 'Local/py/Scripts/python.exe'}
            & $Python (Join-Path $PSScriptRoot 'robe_bend.py') --installed $Name --check $probe
            if($LASTEXITCODE -ne 0){throw "Review the lumbar seam at the lintel in $probe"}
        }
    }
    if($Measure -and $argsText -match '-RiverBones'){
        $analysis=if($key -like 'heronCowl*'){'wrist_pose.py'}
            elseif($key -in 'heronEavesVisitHandsAll','heronEavesChimes','heronEavesHarvestHUD','heronEavesMeadowHUD'){'ritual_pose.py'}
            elseif($key -like '*LeafDrumHands*'){'ritual_pose.py'}
            elseif($key -eq 'heronCoachSalt'){'cart_pose.py'}
            else{'eaves_pose.py'}
        & $Python (Join-Path $PSScriptRoot $analysis) --installed $Name --check $probe
        if($LASTEXITCODE -ne 0){throw "Inspect limb positions in $probe"}
        if($key -like '*LeafDrumHands*'){
            & $Python (Join-Path $PSScriptRoot 'rim_contact.py') --installed $Name --check $probe
            if($LASTEXITCODE -ne 0){throw "Inspect the glove against the rail in $probe"}
        }
        if($key -like 'heronCowl*'){
            & $Python (Join-Path $PSScriptRoot 'bracer_fit.py') --installed $Name --verify $probe
            if($LASTEXITCODE -ne 0){throw "Inspect bracer bindings in $probe"}
        }
        if($key -in 'riverwalkOnePalms','paperKiteRunPalms','heronEavesVisitHandsAll'){
            & $Python (Join-Path $PSScriptRoot 'kneel_pose.py') --installed $Name --check $probe
            if($LASTEXITCODE -ne 0){throw "Inspect kneeling transitions in $probe"}
        }
        if($key -eq 'paperKiteRunPalms'){
            & $Python (Join-Path $PSScriptRoot 'kite_guard.py') --installed $Name --check $probe
            if($LASTEXITCODE -ne 0){throw "Inspect kite, palm and sword contacts in $probe"}
        }
    }
    [pscustomobject]@{Route=$key;Hz=[int]$hz;Rendered=!$r.null_rhi;Passed=$r.pass;Report=$file}
}
