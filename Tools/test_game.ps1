param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9_-]{1,63}$')][string]$Probe,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='Preview',
    [int]$Width=1600,[int]$Height=900,
    [switch]$NoAudio,[switch]$NoGraphics,[switch]$NoHUD,[switch]$Quiet,
    [int]$ExpectedCast=0,[int]$Hz=0,[string]$Options='', [int]$Timeout=240
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$game=Join-Path $root "Distribution/$Name/Windows"
$exe=Join-Path $game 'Bianjing.exe'
$save=Join-Path $root "QA/Standalone/$Name"
$log=Join-Path $save "$Probe.log"
$results=Join-Path $save "Saved/Checks/$Probe"
New-Item -ItemType Directory -Force -Path $save|Out-Null
if(!(Test-Path -LiteralPath $exe)){throw "Missing $exe"}
$params=@('-unattended','-RenderOffscreen','-NoSplash','-NoScreenMessages','-Windowed','-ForceRes','-NoVSync',"-ResX=$Width","-ResY=$Height","-RiverProbe=$Probe",("-UserDir=`"$save`""),("-abslog=`"$log`""))
if($NoGraphics){$params+='-nullrhi'}
if($NoAudio){$params+='-nosound'}
if($NoHUD){$params+='-RiverHide'}
if($Quiet){$params+='-RiverQuiet'}
if($Hz -gt 0){
    # UE suppresses the audio device in benchmark mode. Keep the same
    # seed and time step for checks which need sound components.
    $params+=@('-UseFixedTimeStep',"-fps=$Hz")
    if($NoAudio){$params+='-benchmark'}else{$params+='-FixedSeed'}
}
if($Options){$params+=($Options.Trim() -split '\s+')}
# Posed captures start without the title. Block a first draw on its pipeline
# instead of dropping props and the body. Keep actual cold/title timings intact.
if(!$NoGraphics -and $Options -notmatch 'RiverTitles|RiverTiming|RiverColdStart|PSOPrecache\.ProxyCreationStrategy'){
    $params+='-ini:Engine:[SystemSettings]:r.PSOPrecache.ProxyCreationStrategy=0'
}
# Every packaged run loads the city and its sound banks, even with NullRHI.
# Give a local player or preview the memory before starting the next route.
$marker=Join-Path $root 'QA/PreviewInUse'
if($Quiet){
    while($true){
        $stamp=Get-Item -LiteralPath $marker -ErrorAction SilentlyContinue
        $held=$stamp -and ((Get-Date)-$stamp.LastWriteTime).TotalMinutes -lt 18
        $playing=Get-CimInstance Win32_Process -Filter "Name='Bianjing.exe'" -ErrorAction SilentlyContinue |
            Where-Object {$_.CommandLine -notmatch '-RiverProbe='}
        if(!$held -and !$playing){break}
        Start-Sleep -Milliseconds 1750
    }
}
$now=Get-Date
$handle=Start-Process -FilePath $exe -WorkingDirectory $game -WindowStyle Hidden -PassThru -ArgumentList $params
if(!$handle.WaitForExit($Timeout*1000)){
    throw "Check timed out after $Timeout seconds. Game PID $($handle.Id), $log"
}
if(Test-Path -LiteralPath $log){
    # The unattended engine may load the default map after rejecting a
    # command-line token as a map name. A later pass would hide this.
    if(Select-String -LiteralPath $log -Pattern 'LogLoad: Error: Failed to enter' -Quiet){
        throw "Map selection failed. Check the launch arguments and $log"
    }
    if(Select-String -LiteralPath $log -Pattern 'BIAN missing (?:grip|shape|visitor|held prop|witness shapes) ' -Quiet){
        throw "A cast member is missing a mesh, expression or prop. See $log"
    }
    if(Select-String -Path $log -Pattern 'Failed to compile Material|Default Material will be used|LogMaterial: Error:' -Quiet){throw "Renderer used a fallback. See $log"}
    Select-String -Path $log -Pattern 'BIAN begin|BIAN residents|BIAN .* (FAIL|PASS)|Fatal error|Error: ' |Select-Object -Last 8|ForEach-Object {$_.Line}
}
if($handle.ExitCode -ne 0){throw "Game exited with $($handle.ExitCode). See $log"}
$file=Join-Path $results report.json
if(!(Test-Path -LiteralPath $file)){
    $candidates=@("$game/Bianjing/Saved/Checks/$Probe/report.json","$env:LOCALAPPDATA/Bianjing/Saved/Checks/$Probe/report.json")
    $found=$candidates|Where-Object {(Test-Path -LiteralPath $_) -and ((Get-Item -LiteralPath $_).LastWriteTime -ge $now)}|Select-Object -First 1
    if($found){
        New-Item -ItemType Directory -Path $results -Force|Out-Null
        Get-ChildItem -LiteralPath (Split-Path $found -Parent) -File|Copy-Item -Destination $results -Force
    }
}
if(!(Test-Path -LiteralPath $file) -or ((Get-Item $file).LastWriteTime -lt $now)){throw "Missing fresh probe result $file"}
$check=Get-Content -LiteralPath $file -Raw |ConvertFrom-Json
$check|Select-Object * -ExcludeProperty visited|ConvertTo-Json -Compress
if(!$check.pass){throw "Route did not pass. See $file"}
if(!$ExpectedCast -and $Name -in @('LanternFair','LanternMountain')){$ExpectedCast=212}
if(!$ExpectedCast -and $Name -in @('RiverSwift','TimberRain')){$ExpectedCast=216}
if(!$ExpectedCast -and $Name -in @('Kingfishers','Handscroll')){$ExpectedCast=222}
if(!$ExpectedCast){
    # Both files provide in-world people. Shared gait/voice banks do not
    # reduce the number of independently addressable residents.
    foreach($ledger in 'Riverfolk','Littoral'){
        $list=Get-Content -LiteralPath (Join-Path $root "Content/River/Data/$ledger.json") -Encoding utf8 -Raw | ConvertFrom-Json
        $ExpectedCast+=$list.residents.Count
    }
}
if($ExpectedCast -lt 100){throw 'Unexpectedly small resident manifest'}
if(($Probe.Contains('Reset') -or $Probe.StartsWith('input')) -and $check.resets -ne 1){throw "Expected one player recovery. See $file"}
if($ExpectedCast -ge 222 -and ($Options -notmatch '-RiverTrial|-KingfisherBlocks')){
    if(!$check.swing_ready -or $check.swing_blocks -or $check.swing_plates -ne 20 -or $check.swing_lamps -ne 12 -or $check.swing_tools -ne 3 -or $check.swing_coats -ne 1){
        throw "Missing stage, coat or playing instruments. See $file"
    }
    if($Probe.StartsWith('halcyon')){
        if($check.swing_guided -or $check.swing_shows -ne (1+[int]$Probe.Contains('Again'))){
            throw "Stage state did not return to free movement. See $file"
        }
        if(!$NoGraphics -and !$NoAudio -and $check.swing_score -ne 4){
            throw "Missing live music or an entry. See $file"
        }
        if($Probe -match 'Roam|Skip|Stop|Reset'){
            $roam=[int]$Probe.Contains('Roam')
            if($check.swing_walk -ne $roam -or $check.swing_exit -ne (1-$roam) -or $check.swing_done){throw "Failed to leave the show. See $file"}
            if($Probe.Contains('Reset') -and !$check.amber_flight){throw "Missed the in-flight recovery. See $file"}
            if($Probe.Contains('ResetAfter') -and (!$check.amber_entry -or !$check.azure_flight)){throw "Missed the second flight. See $file"}
        }else{
            if($check.swing_done -ne $check.swing_shows -or $check.swing_sight -ne 1048575 -or $check.swing_voices -ne 6 -or $check.swing_contact_samples -lt 24){
                throw "Missing cut, voice or drum contact. See $file"
            }
            if($check.amber_grip_cm -gt .52 -or $check.azure_grip_cm -gt .52 -or $check.swing_drum_cm -gt .68 -or $check.swing_pipe_cm -gt .43){
                throw "Palm or tip of a tool broke contact. See $file"
            }
            if($check.amber_spray -lt 26 -or $check.azure_spray -lt 26 -or $check.amber_trail -lt 51 -or $check.azure_trail -lt 51){
                throw "Missing spray or surface stroke. See $file"
            }
        }
    }
}
if($ExpectedCast -ge 216 -and ($Options -notmatch '-RiverTrial|-GrainBlocks')){
    if(!$check.grain -or $check.grain_grey -or $check.cloth_leaves -ne 16 -or $check.river_plates -ne 17 -or $check.responses -lt 27 -or $check.sounds -lt 63){
        throw "Missing boat gear, camera strip or lines. See $file"
    }
    if($check.boat_lights -ne 6 -or $check.wake_count -ne 8){throw "Missing deck lights or washes in $file"}
    if($Probe.StartsWith('grain')){
        if($check.guided -or $check.voyages -ne (1+[int]$Probe.Contains('Again'))){
            throw "The watch at the rail did not end. See $file"
        }
        if(!$NoGraphics -and !$NoAudio -and $check.grain_score -ne 3){
            throw "Music or on-deck sound did not start. See $file"
        }
        if($Probe -match 'Roam|Reset|Skip'){
            if($check.quit_rail -ne 1 -or $check.arrived){throw "Failed to interrupt a sailing. See $file"}
        }else{
            if($check.arrived -ne $check.voyages -or $check.camera_mask -ne 131071 -or $check.hails -ne 6 -or $check.grain_reads -ne 3){
                throw "Missing camera, voice cue or sailing. See $file"
            }
            if($check.wake_trail -lt 8 -or $check.wake_at_rest -lt 36 -or $check.wake_fast -lt 120){throw "Wake did not track the hull. See $file"}
            if($check.pole_gap_cm -gt 1.6 -or $check.wheel_gap_cm -gt 1.9 -or $check.peg_gap_cm -gt 1.6 -or $check.pole_grips -lt 120 -or $check.wheel_grips -lt 120 -or $check.peg_fits -lt 40){
                throw "Boat crew grip drifted. See $file"
            }
        }
    }
}
if($ExpectedCast -ge 212 -and ($Options -notmatch '-RiverTrial')){
    if(!$check.mountain -or $check.cups -ne 48){throw "Lantern Mountain is incomplete. See $file"}
    if($Probe.StartsWith('mountain') -and $Probe.Contains('Show')){
        $finished=if($null -eq $check.mountain_shows){$check.shows}else{$check.mountain_shows}
        if($check.shows_started -ne 1){throw "Unexpected number of festival starts. See $file"}
        if(!$NoAudio -and !$NoGraphics){
            if($null -ne $check.guided_stems){
                if($check.guided_stems -ne 3 -or $check.music -ne 3*($check.shows_started+$check.market_shows)){
                    throw "The drum and both water stems must each start once per show. See $file"
                }
            }elseif($check.music -ne 3 -and !($Probe.Contains('Steps') -and $check.music -eq 6)){
                # The previous release accumulated the nearby and the directed runs in one field.
                throw "Unexpected number of drum and water stems. See $file"
            }
        }
        if($Probe.Contains('Reset') -or $Probe.Contains('Skip')){
            if(!$check.still -or $check.stopped -ne 1 -or $finished -ne 0){throw "Failed windlass stop. See $file"}
        }elseif($Probe.Contains('Roam')){
            if($check.detached -ne 1 -or $check.stopped -ne 0){throw "Failed free viewing. See $file"}
        }else{
            if(!$check.still -or $check.valves -ne 12 -or $check.arrivals -ne 12 -or $finished -ne 1 -or $check.feast_frames -ne 36){
                throw "Failed lamp and pool sequence. See $file"
            }
            if($check.copper_grips -lt 154 -or $check.jade_grips -lt 154 -or $check.copper_grip_cm -ge 1 -or $check.jade_grip_cm -ge 1){
                throw "Poor contact between the workers and the handles. See $file"
            }
        }
    }
}
if($ExpectedCast -ge 200 -and ($Options -notmatch '-RiverTrial')){
    if(!$check.post_available -or $check.umbrellas -lt 16){throw "Missing night livery or paper umbrellas. See $file"}
    if($Probe.StartsWith('riverwalk') -and !$Probe.StartsWith('riverwalkOne')){
        $seeded=$Probe.StartsWith('riverwalkFlight')
        $rounds=1+[int]$Probe.Contains('Encore')
        if($check.seededLamps -ne $seeded -or $check.offerings -ne 4 -or $check.cranePlays -ne $rounds -or $check.craneExits -ne $rounds -or $check.craneEnds -ne 1){
            throw "Incomplete votive route or failed return. See $file"
        }
        if($check.craneCount -ne 20 -or $check.craneShots -ne 255 -or $check.ribbon -ne 108 -or $check.craneFrames -lt 200){
            throw "Missing parts of the crane flight. See $file"
        }
        if(!$NoAudio -and !$NoGraphics -and $check.craneScore -ne $rounds){throw "No crane score. See $file"}
    }
}
if($ExpectedCast -ge 192 -and ($Options -notmatch '-RiverTrial')){
    if($check.shadow_rig -ne 35){throw "Incomplete set of puppet parts. See $file"}
    if($Probe.Contains('Story')){
        $required=[int](-not ($Probe.Contains('Abort') -or $Probe.Contains('Reset')))
        if($check.shadow_plays -ne $required){throw "Shadow stage left in an unexpected state. See $file"}
    }
}
if($ExpectedCast -ge 188 -and ($Options -notmatch '-RiverTrial')){
    if($check.fish_rigs -ne 2 -or $check.max_silk_gap_cm -gt .01 -or $check.sounds -lt 55){
        throw "Theatre, cuju or lantern assets are missing. See $file"
    }
    if($Probe.StartsWith('peony') -and !$Probe.Contains('Reset') -and !$Probe.Contains('Abort')){
        $watch=$Probe.Contains('All') -or $Probe.Contains('Show')
        $kick=$Probe.Contains('All') -or $Probe.Contains('Court')
        if($kick -and ($check.shot_samples -ne 3 -or $check.shot_foot_error_cm -gt 4 -or $check.matches -ne 1)){
            throw "Check the striker's contact poses. See $file"
        }
        if($kick -and ($check.carp_salutes -ne ([int]($check.cuju_goals -eq 3)) -or $check.silks -ne $check.cuju_goals)){
            throw "Lantern or scoring mismatch. See $file"
        }
        $story=$Probe.Contains('Story')
        if($story -and ($check.shadow_samples -ne 25 -or $check.shadow_beats -ne 30 -or $check.openJoints -lt 11 -or $check.rivetGapCm -gt .064 -or $check.peakHeight -lt 3.022)){
            throw "Incomplete shadow play or broken pivots. See $file"
        }
        if(($watch -or $story) -and ($check.shows -ne ([int]$story+[int]$watch) -or ($watch -and $check.programme_samples -lt 19))){
            throw "Incomplete Peony programme. See $file"
        }
    }
}
if($ExpectedCast -ge 137 -and ($Options -notmatch '-RiverTrial')){
    # These wall routes start outside the 92 m dyer simulation radius.
    # The fourth household, lion and string plays start at the silk stalls
    # (x=94..110 m). The nearest dyer is west of x=-44 m. Keep shop activity
    # mandatory for journeys from the tea road and routes in the west.
    $distantWall=$Probe -match '^crag(Roof|Corner|Inner|Drop|Kick|Tower|West|Pier)'
    $silkStall=$Probe -match '^(houseD|echoD|yard(Drum|Listen|Walk|Study|Strings))'
    $remoteStall=$silkStall -and
        $check.head -match 'X=([\d.]+)' -and [double]$Matches[1] -gt 6200
    # Returning to the western spawn for just 1.2 s cannot complete a work
    # cycle. Verify that all four workers were reactivated and still grip.
    $reactivated=$silkStall -and $Probe.Contains('Reset') -and $check.resets -eq 1 -and
        $check.head -match 'X=-3100|X=-3099' -and $check.mill_rigs -eq 4 -and
        $check.work_B127 -ge 10 -and $check.work_B128 -ge 10 -and $check.work_B129 -ge 10 -and $check.work_B133 -ge 10
    $shopActive=$check.workers_gripping -eq 4 -and $check.mill_staff -eq 4 -and ($check.mill_cycles -ge 1 -or $reactivated)
    $culledShop=($distantWall -or $remoteStall) -and $check.mill_rigs -eq 4 -and $check.mill_staff -eq 0 -and $check.mill_cycles -eq 0
    # Turning from Shen to the drum in place must change the prompt and
    # still attach both sticks. The approach stays in the eastern silk market.
    if($Probe -match '^yard(Lion|Drum)Turn'){
        $beats=if($Probe -match 'Leave|Reset'){1}else{3}
        if($check.lion_witness -ne 1 -or $check.lion_grip_samples -lt 2 -or
           $null -eq $check.lion_hand_open -or $check.lion_hand_open -ge .01 -or
           $check.lion_player -ne $beats -or $check.lion_cue -ne $beats -or $check.lion_hits -ne $beats){
            throw "Check the witness prompt, grips and drum strokes. See $file"
        }
    }
    # Heron and lion camera paths may see only the edge of the shop's streaming
    # radius. All four rigs must still load. Check actual poses against
    # an independent in-range count for each worker, including re-entry.
    if($Probe -match '^(heron|yardLion)' -and $null -ne $check.mill_in_range){
        $count=0
        foreach($id in 127,128,129,133){
            $eligible=[int]$check."eligible_B$id"
            if($eligible -gt 4){$count++}
            if($eligible -ne [int]$check."work_B$id"){throw "Dyer $id missed visible tool poses. See $file"}
        }
        $shopActive=$check.mill_rigs -eq 4 -and $count -eq $check.mill_in_range -and
            $check.mill_staff -eq $count -and $check.workers_gripping -eq $count -and
            ($check.mill_longest_sec -lt 6 -or $check.mill_cycles -gt 0)
    }
    if((!$shopActive -and !$culledShop) -or $check.sounds -lt 32 -or $check.responses -lt 24 -or $check.exchanges -lt 14){
        throw "The dye shop or conversations are incomplete. See $file"
    }
    if($check.eye_cm -ge 0.1 -or $check.moor_ticks -le 0 -or $check.heave_cm -le 0){throw "Willow mooring failed. See $file"}
    if($Probe.StartsWith('dyerMill') -and !$Probe.Contains('Reset')){
        $turns=2-[int]$Probe.Contains('Flow')
        if($check.sluice -ne $turns -or $check.gate_sounds -ne $turns -or $check.mill_repeats -ne 0){throw "Sluice or mill sound failed. See $file"}
        if($Probe.StartsWith('dyerMillFlowAsk') -and ($check.mill_contacts.Trim() -ne 'B128/ColdVat B131/ B133/FinishBlue B128/FreshBlue' -or $check.reply -ne 'FreshBlue' -or $check.requests -ne 4)){
            throw "The dyers missed a story beat. See $file"
        }
        if($Probe.StartsWith('dyerMillFlowMooring')){
            if($Probe.Contains('Leave')){
                if($check.abandoned -lt 1 -or ($Quiet -and $check.answers -ne 0)){throw "Outside hearing range. See $file"}
            }elseif($check.last_pair -ne 'B135/B136' -or $check.answers -lt 1){throw "The boatman's answer was missing. See $file"}
        }
    }
}
if($Probe.StartsWith('paperKite') -and !$Probe.Contains('Reset')){
    if($check.responses -lt 6 -or $check.swallow -ne 3 -or $check.transfers -ne 2 -or $check.reply -ne 'Repaired' -or $check.last_conversation -ne 'B120' -or $check.completed -ne $check.marks){
        throw "The bird did not reach the right hands. See $file"
    }
    if(!$Probe.StartsWith('paperKiteFind') -and (!$check.directions -or $check.requests -lt 4)){
        throw "The route missed the directions from the tiler. See $file"
    }
}
if($ExpectedCast -ge 125 -and $Probe.StartsWith('ferry')){
    if($check.crew -lt 9 -or $check.sounds -lt 25 -or $check.ferryPilot -lt 10 -or $check.oar_repeats -gt 0){
        throw "Pilot or sound validation failed. See $file"
    }
    if($check.ferryCrossings -gt 0 -and ($check.ferryGreetings -ne $check.ferryCrossings -or $check.dips -lt 15*$check.ferryCrossings -or $check.ramps -lt $check.ferryCrossings)){
        throw "The rider missed the greeting or boarding sounds. See $file"
    }
}
if($check.residents -ne $ExpectedCast -or $check.bodies -ne $ExpectedCast -or $check.voice_assets -ne $ExpectedCast -or $check.crew -ne (8+[int]($ExpectedCast -ge 125)+2*[int]($ExpectedCast -ge 216)+4*[int]($ExpectedCast -ge 222)) -or $check.lamps -lt 42 -or $check.teams -lt 2 -or $check.outfits -ne $ExpectedCast -or $check.rain -ne 9 -or $check.player_moves -lt 11 -or $check.sounds -lt 16 -or $check.repeat_last_two -ne 0){throw "Standalone asset check did not pass. See $file"}
