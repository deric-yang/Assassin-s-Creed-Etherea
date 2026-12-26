# Each new case owns its input, profile and evidence. No shared saves.
param(
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='',
    [ValidatePattern('^[0-9]{1,14}$')][string]$Tag=(Get-Date -Format 'yyyyMMddHHmmss'),
    [string[]]$Include=@(),[switch]$Render,[switch]$Timing,
    [ValidateRange(20,90)][int]$Hz=30, [string]$Python=''
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
if(!$Python){
    $Python=Join-Path $root 'Local/py/Scripts/python.exe'
    if(!(Test-Path -LiteralPath $Python -PathType Leaf)){$Python='python'}
}
$base=if($Name){Join-Path $root "QA/Standalone/$Name/Saved/Checks"}else{Join-Path $root "Saved/Checks"}
$routes=[ordered]@{
    Banks='Banks'
    Seams='Seams'
    Branch='Branch'
    Gauge='Gauge'
    Crest='Crest'
    Inner='inner'
    Outer='outer'
    Posts='Posts'
    Ranks='Ranks'
    Answer='Answer'
    Counter='Counter'
    CounterSkills='CounterSkills'
    CounterTalk='CounterTalk'
    TradeTalk='TradeTalk'
    CounterBack='CounterBack'
    Fare='Fare'
    Verge='Verge'
    ClayBreak='Clay'
    ClayKeep='ClayKeep'
    ClayNamed='ClayNamed'
    ClayRopes='ClayNamed'
}
if($Render){
    $routes.Add('Shoes','Shoes')
    $routes.Add('Borders','Borders')
}
# Extended paths are opt-in. Keep the historical smoke run short. The
# underground branches and the close-ups need the actual rendered actors.
$sites=@('Letter','Listening','Seat','Lanterns','Bend','Glass','Tiles','Ridge',
         'Banquet','BanquetBack','HighLamps','Bowls','Song','Toast','Reach','Pale','Wake','Backwater','Echo','Aperture','Salon','Silk','Workshop','Folded','Workrooms','Archive','Family','Antler','Distance','Yards','YardsBack','Hinge','Entry','Guides','StemGuest')
if($Timing){
    if(!$Name -or !$Include.Count -or ($Include | Where-Object {$_ -notin $sites})){
        throw 'Use -Timing with an installed build and named district walks'
    }
    $Render=$true
}
foreach($walk in $sites){
    if($walk -in $Include){
        if(!$Render){throw "Choose -Render to review $walk"}
        $routes.Add($walk,$walk)
    }
}
# Exercise every arc of the walk network in both directions. This is
# independent of the witness orders, which follow the shortest paths.
if('Laneways' -in $Include){
    $circuit=Join-Path $PSScriptRoot 'yard_circuit.py'
    $routes.Add('Laneways','Laneways')
}
# Six complete routes. Keep these separate from the short placement tests.
if($Include -match '^Rounds'){
    if(!$Render -or $Timing){throw 'Choose -Render for Rounds'}
    $circuit=Join-Path $PSScriptRoot 'yard_circuit.py'
    $orders=@(& $Python $circuit list)
    if($LASTEXITCODE -or $orders.Count -ne 6){throw 'Could not enumerate the marked walks'}
    if('Rounds' -in $Include){
        $Include=@($Include | Where-Object {$_ -ne 'Rounds'})+$orders
    }
    foreach($order in $orders){
        if($order -in $Include){$routes.Add($order,$order)}
    }
}
# Six interview orders, two endings. Allow a single order for debugging.
# The short default run does not import the extra script.
if('Testimony' -in $Include -or ($Include -match '^Oath')){
    $witness=Join-Path $PSScriptRoot 'yard_story.py'
    $orders=@(& $Python $witness list)
    if($LASTEXITCODE -or $orders.Count -ne 12){throw 'Check the witness order list'}
    if('Testimony' -in $Include){
        $Include=@($Include|Where-Object {$_ -ne 'Testimony'}) + $orders
    }
    foreach($order in $orders){
        if($order -in $Include){$routes.Add($order,$order)}
    }
}
foreach($id in $Include){
    if(!$routes.Contains($id)){throw "Unknown case $id. Use -Render to check the sightline from the gallery."}
}
foreach($id in $routes.Keys){
    if($Include.Count -and $id -notin $Include){continue}
    $walk=$routes[$id]
    $head=if($id.StartsWith('Clay')){"heronEavesReedsTrekClayKeysProof$($id.Substring(4))HUDHear"}
        elseif($id -eq 'Posts'){'heronWard'}else{"heronDawnHUD$id"}
    $probe=$head+$Tag
    $out=Join-Path $base $probe
    if(Test-Path -LiteralPath $out){throw "Choose a fresh tag for $probe"}
    New-Item -ItemType Directory -Path $out|Out-Null
    $file=Join-Path $out Walk.txt
    if($id.StartsWith('Rounds') -or $id -eq 'Laneways'){
        & $Python $circuit $id $file
        if($LASTEXITCODE){throw "Check the folded routes for $id"}
    }elseif($id.StartsWith('Oath') -or $id -eq 'Backwater'){
        & $Python (Join-Path $PSScriptRoot 'yard_story.py') $id $file
        if($LASTEXITCODE){throw "Check the testimony for $id"}
    }elseif($id -in 'Yards','YardsBack'){
        $direction=@()
        if($id -eq 'YardsBack'){$direction+='--back'}
        & $Python (Join-Path $PSScriptRoot 'yard_walk.py') $file @direction
        if($LASTEXITCODE){throw 'Could not plan the yard walk'}
    }elseif($id -in 'Crest','Gauge','Inner','Outer'){
        $arglist=@()
        if($id -eq 'Crest'){$arglist+='--cross'}
        if($id -in 'Inner','Outer'){$arglist+=@('--ward',$walk)}
        & $Python (Join-Path $PSScriptRoot 'courtyard_walk.py') $file @arglist
        if($LASTEXITCODE){throw 'Failed to derive roof sections'}
    }elseif($id -ne 'Posts'){
        $ref=if($id.StartsWith('Clay')){"Design/Walks/$walk.txt"}else{"Design/Boatwalk/$walk.txt"}
        Copy-Item -LiteralPath (Join-Path $root $ref) -Destination $file
        if($id -eq 'ClayRopes'){
            # Return along the already walked east path for Jin's red fibre
            # after hearing the child. The normal ending routes stay intact.
            $legs=[Collections.Generic.List[string]]::new()
            $placed=0
            foreach($row in (Get-Content -LiteralPath $file -Encoding UTF8)){
                $legs.Add($row)
                if($row -ceq '-155.5 -50 6.8' -and $legs.Contains('talk Fa remember 1:cable')){
                    foreach($cue in (Get-Content -LiteralPath (Join-Path $root 'Design/Boatwalk/RedThread.txt') -Encoding UTF8)){
                        $legs.Add($cue)
                    }
                    ++$placed
                }
            }
            if($placed -ne 1){throw 'Check the table beside the east screen in the walk to Fa'}
            [IO.File]::WriteAllLines($file,$legs,[Text.UTF8Encoding]::new($false))
        }
    }
    if($id -eq 'Answer'){
        & $Python (Join-Path $PSScriptRoot 'gallery_window.py')
        if($LASTEXITCODE){throw 'Check the two uprights, pennants and the rail'}
    }
    $opts='-CoreLimit=6 -RiverFoley'
    if($id -eq 'Antler'){$opts+=' -RiverNightTrace'}
    # Retain the actual loading screen and proxy policy. RiverColdStart
    # bypasses player texture preparation and starts a probe on tick one.
    if($id -eq 'Distance' -and !$Timing){$opts+=' -RiverTitles'}
    if($id -eq 'Workrooms'){
        $opts+=' -ScoreTest'
    }
    if($id -eq 'Ranks'){
        if($Hz -notin 20,30,60){throw 'Use 20, 30 or 60 Hz for the Ranks check'}
        $opts+=' -RankTrace'
    }
    if($id -in 'HighLamps','Bowls','Song','Toast','Reach','Glass','Bend','Silk','Workshop','Workrooms','Archive','Family','Echo','Antler','Guides','StemGuest'){
        $opts+=' -LampHour'
    }
    if($Timing){
        # No fixed delta, screenshots or artificial caps in frame time reports.
        & "$PSScriptRoot/test_game.ps1" -Name $Name -Probe $probe -Quiet -Width 1920 -Height 1080 -Timeout 1800 -Options "$opts -RiverQuiet -RiverTiming -RiverTitles -NoRiverShots" | Out-Null
        & $Python (Join-Path $PSScriptRoot 'pace_review.py') $Name $probe
        if($LASTEXITCODE){throw "Check timing on $probe"}
    }elseif($Name){
        & "$PSScriptRoot/test_game.ps1" -Name $Name -Probe $probe -Quiet -Hz $Hz -Options $opts -Timeout 1800 -NoGraphics:(!$Render)|Out-Null
    }else{
        & "$PSScriptRoot/play.ps1" -Probe $probe -Offscreen -Hz $Hz -Options "$opts -RiverQuiet" -NoGraphics:(!$Render)|Out-Null
    }
    $r=Get-Content -LiteralPath (Join-Path $out report.json) -Raw -Encoding utf8|ConvertFrom-Json
    if(!$r.pass -or $r.resets -or $r.case -cne $probe -or $r.null_rhi -eq [bool]$Render){throw "Check $out"}
    if($id -eq 'Ranks'){
        $logPath=if($Name){"QA/Standalone/$Name/$probe.log"}else{"QA/play_$probe.log"}
        & $Python (Join-Path $PSScriptRoot 'stage_sight.py') (Join-Path $root $logPath) --hz $Hz
        if($LASTEXITCODE){throw "Sightlines failed in $probe"}
    }
    if($id -in 'Letter','Listening','Seat' -and
        ($r.blocked_unmasked -ne 1 -or $r.cover_checks -lt 6 -or $r.visible_costumes -lt 35 -or
         $r.faces -lt 6 -or $r.owned_checks -ne 8 -or $r.wallet_checks -ne 4 -or $r.metres -lt 570)){
        throw "Check mask control, exchanges and the crossing in $probe"
    }
    if($id -in 'Banquet','BanquetBack' -and ($r.metres -lt 760 -or $r.on_foot -ne 73 -or $r.blocked)){
        throw "Check the four galleries and stairs in $probe"
    }
    if($id -eq 'Ridge' -and ($r.metres -lt 430 -or $r.on_foot -ne 28)){throw "Check terrace path in $probe"}
    if($id.StartsWith('Rounds')){
        $commands=Get-Content -LiteralPath $file -Encoding ascii
        $lights=@($commands -match '^letter - [0-6] 1$').Count
        $walked=@($commands -match '^(go|run) ').Count
        $pinned=@($commands -match '^doorstep ').Count
        if($lights -notin 4,7 -or $walked -lt 36 -or $pinned -lt 25 -or $r.matched_lines -ne 13 -or
           $r.blocked -or $r.on_foot -ne $walked -or $r.marked_room -ne $pinned -or
           $r.owned_checks -ne 5 -or $r.folio_checks -ne 2 -or $r.folded_maps -ne 4 -or
           $r.family_letters -ne 9 -or $r.home_letters -ne $lights -or $r.blocked_unmasked -ne 1){
            throw "Check the three shop doors and change of goal in $probe"
        }
    }
    if($id.StartsWith('Oath')){
        $answered=if($id.EndsWith('1')){7}else{4}
        if($r.matched_lines -ne 34 -or $r.owned_checks -ne 55 -or $r.folio_checks -ne 5 -or
           $r.family_letters -ne 9 -or $r.home_letters -ne $answered -or $r.blocked_unmasked -ne 1 -or $r.blocked){
            throw "Check the statements, evidence, decision and family responses in $probe"
        }
    }
    if($id -eq 'Laneways'){
        $logPath=if($Name){"QA/Standalone/$Name/$probe.log"}else{"QA/play_$probe.log"}
        & $Python $circuit $id $file --check (Join-Path $root $logPath)
        if($LASTEXITCODE){throw "Check the lane directions and actual landing heights in $probe"}
    }
    if($id -eq 'StemGuest' -and ($r.on_foot -ne 3 -or $r.blocked -or (!$Timing -and $r.png_saved -ne 24))){
        throw "Check the cup at the table beside the server in $probe"
    }
    if($id -eq 'Silk' -and ($r.matched_lines -ne 10 -or $r.on_foot -ne 30 -or $r.blocked)){throw "Check the audience and the seats in $probe"}
    if($id -in 'Pale','Aperture'){
        if($r.blocked_unmasked -ne 1 -or $r.blocked -or (!$Timing -and $r.png_saved -ne 38)){
            throw "Check mask gate and all witness views in $probe"
        }
        if($id -eq 'Pale' -and ($r.on_foot -ne 66 -or $r.metres -lt 800 -or $r.completed -ne 111)){
            throw "Check the two entrances and the three workshop yards in $probe"
        }
        if($id -eq 'Aperture' -and ($r.on_foot -ne 3 -or $r.completed -ne 52)){
            throw "Check the daylight shaft and return to the well in $probe"
        }
    }
    if($id -in 'Yards','YardsBack'){
        $logPath=if($Name){"QA/Standalone/$Name/$probe.log"}else{"QA/play_$probe.log"}
        & $Python (Join-Path $PSScriptRoot 'yard_walk.py') $file @direction --check (Join-Path $root $logPath)
        if($LASTEXITCODE){throw "Review each courtyard opening in $probe"}
    }
    if($id -in 'Hinge','Entry','Guides'){
        $marks,$legs,$pictures=if($id -eq 'Hinge'){45,6,31}elseif($id -eq 'Entry'){35,7,22}else{41,23,21}
        if($r.blocked -or $r.completed -ne $marks -or $r.on_foot -ne $legs -or
           (!$Timing -and $r.png_saved -ne $pictures)){
            throw "Review the outside turn and the guide lamps in $probe"
        }
    }
    if($id -eq 'Distance' -and !$Timing){
        $logPath=if($Name){"QA/Standalone/$Name/$probe.log"}else{"QA/play_$probe.log"}
        & $Python (Join-Path $PSScriptRoot 'check_skyline.py') $out --log (Join-Path $root $logPath)
        if($LASTEXITCODE){throw "Check the distant floors of the northern hall in $probe"}
    }
    if($id -eq 'Archive' -and ($r.paper_turns -ne 9 -or $r.on_foot -ne 16 -or $r.metres -lt 135 -or $r.blocked -or
        ($Render -and ($r.facing_east -ne 12 -or $r.effigy_shift_cm -gt .06)))){
        throw "Check the turn, foot pivots and return walk on $probe"
    }
    if($id -eq 'Antler' -and ($r.on_foot -ne 13 -or $r.blocked -or $r.metres -lt 129)){
        throw "Walk both lit flights and return to the letter rail in $probe"
    }
    if($id -eq 'Family' -and ($r.family_letters -ne 13 -or $r.home_letters -gt 0 -or $r.blocked)){
        throw "Check the folded notes before the courier leaves in $probe"
    }
    if($id.StartsWith('Rounds') -or $id.StartsWith('Oath') -or $id -in 'Wake','Backwater','Echo','Workshop'){
        & $Python (Join-Path $PSScriptRoot 'yard_story.py') verify $out
        if($LASTEXITCODE){throw "Check saved evidence and exclusive endings in $probe"}
    }
    if($id -in 'Wake','Backwater','Echo'){
        $expectedLamps=if($id -eq 'Wake'){7}else{4}
        if($r.lake_checks -ne 2 -or $r.open_lotuses -ne $expectedLamps -or
            $r.family_letters -ne 9 -or $r.home_letters -ne $expectedLamps -or
            $r.folded_maps -ne 2 -or $r.pond_clicks -ne 1 -or $r.marked_room -ne 2){
            throw "Check the pond seal, letters and seven flower lamps in $probe"
        }
    }
    if($id -eq 'Folded' -and ($r.folded_fog -ne 2 -or $r.lantern_guides -lt 400 -or $r.room_threads -lt 140 -or $r.folded_maps -ne 8 -or
        $r.floor_clicks -ne 6 -or $r.marked_room -ne 11 -or $r.blocked -or $r.metres -lt 321)){
        throw "Check the two plans, route, fog and doors in $probe"
    }
    if($id -eq 'Workrooms' -and !$Timing){
        $workLog=if($Name){"QA/Standalone/$Name/$probe.log"}else{"QA/play_$probe.log"}
        & $Python (Join-Path $PSScriptRoot 'check_workrooms.py') (Join-Path $root $workLog)
        if($LASTEXITCODE){throw "Check the cue history and silence during the map in $probe"}
    }
    if($id -eq 'Workrooms' -and ($r.work_checks -ne 1 -or $r.workroom_0 -lt 3 -or
        $r.workroom_1 -lt 3 -or $r.workroom_2 -lt 3 -or $r.workroom_3 -lt 3)){
        throw "Check workshop sounds in $probe"
    }
    if($id -eq 'Salon'){
        if($r.on_foot -ne 11 -or $r.blocked -or $r.chamber_checks -ne 8 -or $r.chamber_guests -ne 10 -or
            $r.chamber_hands -ne 5 -or $r.chamber_costumes -ne 9){throw "Check the seats, serving props and veils in $probe"}
        & $Python (Join-Path $PSScriptRoot 'silk_contact.py') (Join-Path $out 'Cues.csv')
        if($LASTEXITCODE){throw "Check the ten recorded gestures in $probe"}
    }
    if($id -in 'Wake','Backwater','Echo','Workshop'){
        if($r.folio_checks -ne 3 -or $r.voyage_checks -ne 2 -or $r.window_checks -ne 2){
            throw "Check the return visits and the seven figures in $probe"
        }
        if($id -eq 'Workshop'){
            if($r.witness_checks -ne 6){throw "Check the six witnesses in $probe"}
            & $Python (Join-Path $PSScriptRoot 'silk_contact.py') (Join-Path $out 'Cues.csv') --ash
            if($LASTEXITCODE){throw "Check the hands and exhibits in $probe"}
        }
    }
    if($id -in 'Wake','Backwater'){
        $answers=if($id -eq 'Wake'){7}else{4}
        if($r.on_foot -ne 64 -or $r.blocked -or $r.matched_lines -ne 21 -or
           $r.owned_checks -ne 7 -or $r.blocked_unmasked -ne 1 -or
           $r.family_letters -ne 9 -or $r.home_letters -ne $answers){
            throw "Check the walk from the well, the letters and the seven figures in $probe"
        }
        if(!$Timing){
            $version=@()
            if($id -eq 'Backwater'){$version+='--private'}
            & $Python (Join-Path $PSScriptRoot 'yard_lights.py') $out @version
            if($LASTEXITCODE){throw "Review the pool, shelf and letter lights in $probe"}
        }
    }
    if($id -in 'Echo','Workshop' -and ($r.matched_lines -ne 30 -or $r.owned_checks -ne 10 -or
        $r.blocked_unmasked -ne 1)){throw "Check the private choice at the furnace in $probe"}
    if($id -eq 'Song' -and ($r.matched_lines -ne 18 -or $r.owned_checks -ne 1)){throw "Check banquet dialogue in $probe"}
    if($id -eq 'Answer' -and ($r.drum_rounds -ne 3 -or $r.prize_drums -ne 1 -or $r.checked_beats -ne 8 -or
        $r.took_batons -ne 4 -or $r.returned_batons -ne 4 -or $r.interrupted_drum -ne 1 -or $r.drum_answers -ne 9 -or
        $r.baton_sounds -ne 11 -or $r.baton_keys -ne 13 -or $r.best_streak -ne 4)){throw 'Review the guest musician and both sets of shoes'}
    if($id -eq 'ClayRopes' -and ($r.leaf_opens -ne 13 -or $r.clay_fibre -ne 1 -or $r.leaf_returns -ne $r.leaf_opens -or $r.leaf_tabs -ne $r.leaf_opens*5 -or $r.leaf_summaries -lt 4)){throw 'Review the three witnesses and the two cords'}
    if($id -in 'Counter','Fare','CounterSkills','CounterBack'){
        & $Python (Join-Path $PSScriptRoot 'counter_contact.py') $out --check --quiet
        if($LASTEXITCODE){throw "Hand contact checks failed in $probe"}
        $reloads=@{Counter=3;Fare=4;CounterSkills=0;CounterBack=7}
        if([int]$r.counter_reloads -ne $reloads[$id] -or $r.counter_gifts -ne 3){throw "Check the saved articles in $probe"}
    }
    if($id -eq 'CounterBack' -and ($r.counter_chats -ne 3 -or $r.counter_weights -ne 5)){throw "Review the boatman's replies and the second weighing"}
    if($id -eq 'Seams' -and ($r.blocked -or $r.metres -lt 49 -or $r.metres -gt 53)){
        throw "Check both stair returns in $probe"
    }
    if($id -eq 'Verge'){
        & $Python (Join-Path $PSScriptRoot 'check_verge.py') --walk $out
        if($LASTEXITCODE){throw "Check the banks at the fork in $probe"}
    }
    if($id -eq 'TradeTalk'){
        if($r.trade_cues -ne 28){throw "Missing trade calls in $probe"}
        if($Render -and ($r.trade_portraits -ne 28 -or $r.trade_trimmed)){
            throw "Review framing of the 28 different speakers in $probe"
        }
        & $Python (Join-Path $PSScriptRoot 'trade_hands.py') $out --check --quiet
        if($LASTEXITCODE){throw "Review the speakers in $probe"}
    }
    if($id -eq 'CounterTalk' -and $r.counter_chats -ne 7){throw "Check the seven conversations in $probe"}
    if($id -eq 'Gauge' -and ($r.tile_misses -or $r.tile_verticals -or $r.tile_checks -lt 1404)){throw "Review the six pitches in $probe"}
    if($id -eq 'Branch' -and ($r.wet_marks -ne 19 -or $r.dry_marks -ne 1)){throw 'The two streams did not connect'}
    if($id -eq 'Crest' -and $r.on_foot -ne 12){throw 'Did not traverse all crests'}
    if($id -eq 'Shoes' -and $r.satchel_checks -ne 6){throw 'Check the witness and the cabinet'}
    if($id -in 'Shoes','Borders'){
        $groups=if($id -eq 'Shoes'){1}else{2}
        if($r.audience_upstairs -ne (12*$groups) -or $r.audience_samples -ne (162*$groups) -or
            $r.audience_shoes -ne (36*$groups) -or $r.audience_children -ne (3*$groups)){
            throw "Check the spectators in $probe"
        }
        if($id -eq 'Borders'){
            $images=Get-ChildItem -LiteralPath $out -Filter '*.png' -File
            if(@($images).Count -ne 51){throw "Review all sightlines in $probe"}
        }
    }
    Write-Output "$probe  $($r.seconds) s  $($r.metres) m"
}
