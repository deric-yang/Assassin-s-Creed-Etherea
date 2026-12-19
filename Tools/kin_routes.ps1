# Each case runs in the installed executable. Never touch a visitor's saves.
param(
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='SpringTide',
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Tag='Spring01',
    [string[]]$Include=@(),
    [switch]$NoAudio,
    [switch]$Quick
)
$root=Split-Path -Parent $PSScriptRoot
$qa=Join-Path $root "QA/Standalone/$Name"
$cases=[ordered]@{
    guidePages='30 -LampHour'
    yardStringsKeysHUD='48 -LampHour'
    yardStringsKeysMiss='27'
    yardStringsPostWait='0'
    yardStringsCarriedAgain='30 -LampHour'
    yardStringsLeave='27'
    yardStringsReset='60'
    gazetteCraneAgain='30'
    yardPressSetHUD='48 -LampHour'
    yardPressShelf="30 -StudyBook=yardPressSetHUD$Tag"
    gazettePaper='30'
    yardPressCarriedLionPostHUD='27 -LampHour'
    yardPressWaitLotus='0'
    yardPressLeave='27'
    yardPressReset='30'
    yardPressMid='48 -LampHour'
    yardPressUnroll='27'
    yardPressQuickLotus='60'
    houseDTalk='30 -LampHour'
    boothHUD='48'
    yardPoolHUD='30'
    yardSchoolHUD='48 -LampHour'
    yardDrumHUD='30 -LampHour'
    gazetteReedAgain='0 -LampHour'
    gazetteClassAgain='27'
    gazetteCarpAgain='48 -LampHour'
    gazetteLionAgain='0 -LampHour'
    houseA='48'
    houseB='30 -LampHour'
    houseC='27'
    houseD='48 -LampHour'
    houseATalk='30'
    houseBTalk='27 -LampHour'
    houseCTalk='48'
    houseAWait='30 -LampHour'
    boothLateHUD='27 -LampHour'
    boothOnce='60'
    boothLeave='27'
    boothReset='30'
    yardPoolNight='27 -LampHour'
    yardPoolOnce='48'
    yardPoolLeave='27'
    yardPoolReset='30'
    yardPoolWait='0 -LampHour'
    yardSchoolMiss='27'
    yardSchoolStudy='60'
    yardSchoolLeave='48'
    yardSchoolReset='27'
    yardSchoolWait='0'
    yardListen='30'
    yardListenEast='27 -LampHour'
    yardWalk='48'
    yardStudy='30'
    yardDrumLeave='27'
    yardDrumReset='30'
    yardDrumWaitHUD='0'
    cragSideEdgeLens='60'
    cragTeaEdgeLens='48 -LampHour'
    cragRoofDelayEdgeLens='48'
    cragCorner='27 -LampHour'
    eddyMillTowInProfileLens='60'
    eddyEastFleet='30'
    eddyPier='27 -LampHour'
    eddyPierFoot='48 -LandingY=-3167.6 -LampHour'
    eddyPierNet='60 -LandingY=-3150'
    eddyPierReeds='30 -LandingY=-3220 -LampHour'
    eddyShallow='60'
    eddyUnder='27 -LampHour'
    ferryRampHighAbort='27'
    ferryRampOne='48 -LampHour'
    ferryRamp='48'
    ferryDeckOne='30'
    ferryDeck='30 -LampHour'
    ferry='30'
    ferryCallRamp='30 -LampHour'
    eddyWishWindBookLeavesHint='36 -LampHour'
    eddyEastWishShipBookLeavesHint="48 -EarlierLeaf=eddyWishWindBookLeavesHint$Tag"
    eddyEastWishBallBookLeavesHint="30 -EarlierLeaf=eddyEastWishShipBookLeavesHint$Tag"
    eddyWishLionBookLeavesHint="42 -EarlierLeaf=eddyEastWishBallBookLeavesHint$Tag -LampHour"
    eddyWishShelfHint="30 -EarlierLeaf=eddyWishLionBookLeavesHint$Tag"
    eddyWishWindBookLeave='27'
    eddyEastWishBallBookSoft='24'
    eddyEastWishShipLeaveThumb='60 -LampHour'
    eddyWishLionSoft='30'
    eddyLatchHintKeys='48'
    eddyLatchTwiceHintEastKeys='60 -LampHour'
    eddyLatchDropEastKeys='24'
    eddyLatchKickKeys='30 -LampHour'
    strideStepsLaneWalkSide='60'
    strideStepsLaneTrotSide='48'
    strideStepsLaneDashSide='60'
    strideStepsHitchSide='60'
    strideShuffleHitchSide='60'
}
# Read four test-only booklets in succession. The player's save directory
# and the booklets produced by preceding probes are never modified.
if($Name -ne 'SpringTide'){
    $leaves="-EarlierLeaf=eddyWishLionBookLeavesHint$Tag"
    $all="-EarlierLeaf=echoDWishKeys$Tag"
    $cases.echoAWishKeys="30 $leaves"
    $cases.echoBWishKeys="48 -EarlierLeaf=echoAWishKeys$Tag -LampHour"
    $cases.echoCWishKeys="27 -EarlierLeaf=echoBWishKeys$Tag"
    $cases.echoDWishKeys="36 -EarlierLeaf=echoCWishKeys$Tag -LampHour"
    $cases.echoAWishAgainUse="30 $all"
    $cases.echoBWishTwice="30 $leaves"
    $cases.echoCWishAgainBreak="48 $all -LampHour"
    $cases.echoAWishJoined="27 $leaves -LampHour"
    $cases.echoAWishBlock="30 $leaves"
    $cases.echoCWishErrand="27 $leaves -LampHour"
    $cases.echoBWishBehind="60 $leaves"
    $cases.echoDWishWait="27 $leaves"
    $cases.echoCWishEarly="48 $leaves"
    $cases.echoBWishLeave="30 $leaves"
    $cases.echoDWishReset="36 $leaves"
    $cases.echoCWishStep="48 $leaves"
    $cases.eddyWishWindBookHomeKeysHint='30'
    $cases.eddyEastWishShipBookHomeKeysHint='36 -LampHour'
    $cases.eddyEastWishBallBookHomeKeysHint='27'
    $cases.eddyWishLionBookHomeKeysHint='48 -LampHour'
    $cases.strideTack='60'
    $cases.strideTackSlow='30'
    $cases.strideTackJog='48'
    $cases.strideTackHitch='60'
    $cases.strideTackMirrorRush='48'
}
$result=@()
$failed=@()
foreach($id in $cases.Keys){
    if($Include.Count -and $id -notin $Include){continue}
    $probe=$id+$Tag
    $hz,$flags=$cases[$id] -split ' ',2
    $scale=if($id -match '^guide'){1920}elseif($id -match '^stride'){1440}else{1600}
    $opts="-CoreLimit=6 -RiverBones -RiverTiming $flags"
    if($id -match '^(crag|eddy|strideTack)'){$opts+=' -RiverSeams'}
    if($id -match '^eddy'){$opts+=' -RiverShoals'}
    try{
        & (Join-Path $PSScriptRoot 'test_game.ps1') -Name $Name -ExpectedCast 240 -Quiet -Timeout 425 -Probe $probe -NoAudio:$NoAudio -NoHUD:($id -like 'stride*') -Hz $hz -Width $scale -Height ($scale*9/16) -Options $opts |Out-Null
        $dir=Join-Path $qa "Saved/Checks/$probe"
        $r=Get-Content "$dir/report.json" -Raw|ConvertFrom-Json
        if(!$r.pass -or $r.null_rhi -or $r.resets -ne [int]$id.Contains('Reset') -or $r.png_saved -ne $r.png_jobs){throw "Route completion, recovery or rendering"}
        if($r.player_moves -lt 54 -or $r.sounds -lt 107){throw 'Missing movement or audio assets'}
        if($id -match '^(gazette|yard|house|booth|stride|crag|eddy|echo|ferry)' -and !(Test-Path -LiteralPath "$dir/Skeleton.csv")){throw 'No skeletal tracks'}
        switch -regex ($id) {
            '^gazette' {
                $slot=@{gazetteReedAgain=17;gazetteCarpAgain=18;gazetteClassAgain=19;gazetteLionAgain=20;gazettePaper=21;gazetteCraneAgain=22}[$id]
                $runs=if($slot -eq 21){3}else{2}
                if($r.page -ne $slot -or $r.completed_rounds -ne $runs -or $r.awards -ne ($runs-[int]($slot -eq 17)) -or $r.trail_points -lt 3){throw 'Retried activity, waypoints or stamp'}
                if($slot -eq 17 -and ($r.reed_spins -ne 6 -or $r.reed_chimes -ne 6 -or $r.petal_radians -lt .05)){throw 'Petal reaction or chimes'}
            }
            '^house' {
                if($r.kin_samples -lt 7 -or $r.kin_max_cm -gt 1.04){throw 'Hand contact'}
                if($id -match 'Talk' -and (!$r.kin_first -or !$r.kin_second)){throw 'Missing reply'}
            }
            '^booth' {
                $flicks=if($id -match 'Once|Leave|Reset'){1}else{3}
                if($r.wheel_cues -ne $flicks -or $r.wheel_flicks -ne $flicks -or $r.finger_gap_cm -gt 1.3){throw 'Toy rim or bell'}
            }
            '^yardStrings' {
                if($r.string_grips -lt 15 -or $r.string_curl -gt .04 -or $r.string_left -gt .45 -or $r.string_right -gt .45){throw 'String grip'}
                if($id -match 'Keys|Reset' -and $r.string_key_events -lt 7){throw 'Not played with key events'}
                if($id -match 'Leave|Reset'){
                    if($r.string_score -or $r.string_finished){throw 'Unfinished pearl counted'}
                }else{
                    $wins=if($id -match 'Again'){2}else{1}
                    if($r.string_finished -ne $wins -or $r.string_turns -ne 2 -or $r.string_miss -ne [int]$id.Contains('Miss') -or $r.string_worst -gt .01 -or $r.string_sounds -lt 12){throw 'Pickup, misses, turns or audio'}
                }
            }
            '^(crag|eddy)' {
                if(!(Test-Path -LiteralPath "$dir/Seams.bin")){throw 'No posing evidence'}
                if($id.StartsWith('eddyLatch')){
                    $twice=[int]$id.Contains('Twice')
                    $kick=[int]$id.Contains('Kick')
                    if($r.swims -ne 2 -or $r.swim_m -lt 12 -or $r.swim_exit -ne 1-$twice -or $r.wet_grabs -ne 1+$twice -or $r.kicks -ne $kick -or $r.wet_returns -ne 1-$kick -or $r.blocked_rise -or $r.across_m -lt .49){throw 'Waterline, grips or hand-off'}
                }
            }
            '^eddy(Pier|Shallow|Under)' {
                if($r.swims -lt 1 -or $r.swim_exit -ne 1 -or $r.swim_m -lt 4 -or $r.swim_strokes -lt 2 -or $r.blocked_rise){throw 'Bank recovery or immersion'}
                if(!(Test-Path -LiteralPath "$dir/Fleet.csv")){throw 'Missing vessel trace'}
            }
            '^ferry' {
                $aborted=[int]$id.Contains('Abort')
                $called=[int]$id.Contains('Call')
                $legs=if($aborted){0}elseif($called -or $id.Contains('One')){1}else{2}
                if($r.ferryRampStarts -ne ([int]$id.Contains('Ramp')*($legs+$aborted)) -or $r.ferryDeckStarts -ne ([int]$id.Contains('Deck')*($legs+$aborted))){throw 'Did not keep boarding position'}
                if($r.ferryCrossings -ne $legs -or $r.ferryArrivals -ne ($legs+$called) -or $r.ferrySignals -ne $called -or $r.ferryAborts -ne $aborted){throw 'Signal or voyage'}
                if($r.ferryBank_cm -le 12 -or $r.ferryClose_cm -le 12 -or $r.ferryPilot -lt 10){throw 'Pilot or clearance'}
                if(!(Get-Content "$dir/Skeleton.csv" -TotalCount 1).Contains('tide')){throw 'Missing deck trace'}
            }
            '^yardPress' {
                if($id -match 'Shelf'){
                    if($r.print_book -ne 7 -or $r.print_leaves -ne 3){throw 'Album did not reopen'}
                }elseif($id -match 'Leave|Reset|Mid|Unroll'){
                    if($r.print_files -gt 0){throw 'Stored interrupted print'}
                }else{
                    $proofs=if($id -match 'Set'){3}else{1}
                    if($r.print_files -ne $proofs -or $r.print_inputs -ne 3*$proofs -or $r.print_transfer -lt .998){throw 'Print strokes or transfer'}
                    if($r.print_grips -lt 12 -or $r.print_left_cm -gt .285 -or $r.print_right_cm -gt .285 -or $r.print_stow_cm -gt .32 -or $r.print_inward_cm -gt 6){throw 'Finger contact or elbow tuck'}
                }
            }
            '^yardDrum' {
                $hits=if($id -match 'Leave|Reset'){1}else{3}
                if($r.lion_hits -ne $hits -or $r.lion_cue -ne $hits -or $r.lion_hand_open -gt .01 -or $r.lion_sink_cm -gt .821){throw 'Stick, skin or cue'}
            }
            '^yardListen' {if($r.lion_replies -ne 1){throw 'No answer from performers'}}
            '^yardPool' {
                if($id -match 'Leave|Reset'){if($r.pool_casts){throw 'Extra throw'}}
                else{
                    $portions=if($id -match 'Once'){1}else{3}
                    if($r.pool_casts -ne $portions -or $r.pool_fed -ne $portions -or $r.pool_eaten -lt $portions -or $r.pool_blocks_cm -gt .41){throw 'Feeding contact'}
                }
            }
            '^yardSchool' {
                if($id -notmatch 'Leave|Reset|Study' -and ($r.game_scored -ne 3 -or $r.game_gap_cm -gt 1)){throw 'Toe or return pass'}
                if($id -match 'Miss' -and ($r.game_drops -ne 1 -or $r.game_rebounds -ne 1)){throw 'Lost ball did not return'}
            }
            '^echo' {
                $k='ABCD'.IndexOf($id[4])
                $interrupted=$id -match 'Leave|Reset|Wait|Break|Step'
                $before=if($id.Contains('Again')){15}elseif($id -match 'WishKeys$'){(1 -shl $k)-1}else{0}
                $after=if($interrupted){$before}else{$before -bor (1 -shl $k)}
                if($r.breeze_old -ne $before -or $r.breeze_mask -ne $after -or $r.breeze_adults -ne [int](!$interrupted)){throw 'Visit or earlier replies lost'}
                if($r.breeze_keys -lt 8 -or $r.breeze_commands -or $r.breeze_blows -ne [int](!$interrupted -or $id.Contains('Break'))){throw 'Blow or key events'}
                if($r.breeze_pins -lt 4 -or $r.breeze_pin_cm -gt .1){throw 'Route lost the family'}
                if($r.breeze_hold -lt 7 -or $r.breeze_tilt_deg -gt .2 -or $r.breeze_drift_cm -gt .46){throw 'Cup left the hand'}
                if($id -match 'Joined' -and ($r.kin_samples -lt 8 -or $r.kin_max_cm -gt 1.04)){throw 'Family separated'}
                if($id -match 'Errand|Block' -and $r.breeze_away -lt 8){throw 'No chaperone'}
                if($id -match 'Block' -and !$r.breeze_stepped){throw 'Blocked the child'}
                if(!$interrupted){
                    if($r.breeze_saved -ne $after -or !(Test-Path -LiteralPath "$dir/Written.png")){throw 'Reply not filed'}
                    if($r.breeze_frames -lt 10 -or $r.breeze_eye_room -gt .80 -or $r.breeze_screen_gap -lt 6.){throw 'Face or toy not framed'}
                    if($r.breeze_turn -lt @(153,5.6,176,10)[$k]){throw 'Toy travel incomplete'}
                    if($k -eq 3 -and !$r.breeze_wink){throw 'Missed the wink'}
                    if($k -in 1,2 -and $r.breeze_lift -lt .99){throw 'Sail or grass failed to open'}
                }
            }
            '^eddy.*Wish' {
                $old=$id.Contains('Shelf')
                $abort=$id -match 'Leave(?!s)'
                $series=$id.Contains('Leaves') -or $old
                $n=if($old){4}elseif($id -match 'Wind'){1}elseif($id -match 'Ship'){2}elseif($id -match 'Lion'){4}else{3}
                $mask=if($series){(1 -shl $n)-1}elseif($abort){0}else{1 -shl ($n-1)}
                $turns=if($series){$n}elseif($abort -or !$id.Contains('Book')){0}else{1}
                if($r.wish_calls -ne [int](!$old) -or $r.wish_bits -ne $mask -or $r.wish_sent -ne [int](!$old -and !$abort -and !$id.Contains('Soft'))){throw 'Lantern state or caption'}
                if($r.wish_turns -ne $turns -or $r.wish_filed -ne ($mask -gt 0)){throw 'Album pages or persistence'}
                if($id.Contains('Book') -and !$abort -and (!(Test-Path -LiteralPath "$dir/Chart.png") -or !(Test-Path -LiteralPath "$dir/Read.png"))){throw 'Missing close-up or map'}
                if($turns -and !(Test-Path -LiteralPath "$dir/Leaf$n.png")){throw 'Missing painting'}
            }
            '^eddy.*HomeKeys' {
                if($r.swims -ne 1 -or $r.swim_exit -ne 1 -or $r.home_paddle_keys -lt 2 -or $r.home_water_m -lt 18 -or $r.home_walk_m -lt 36){throw 'Incomplete water and land trip'}
                if($r.home_land -ge $r.home_arrive -or $r.home_shift_cm -gt 41.01 -or $r.home_arrow -lt 47 -or $r.breeze_pin_cm -gt .1){throw 'Discontinuity from the bank to the family'}
                if($r.breeze_saved -ne $r.wish_bits -or $r.breeze_adults -ne 1 -or $r.breeze_blows -ne 1 -or $r.breeze_keys -lt 8 -or $r.breeze_commands){throw 'Incomplete meeting or missing key events'}
                if(!(Test-Path -LiteralPath "$dir/Written.png") -or !(Test-Path -LiteralPath "$dir/Partners.csv") -or $r.breeze_drift_cm -gt .46){throw 'Visit evidence or hand grip'}
                if($id -match 'Ball' -and $r.home_aside -lt 1){throw 'Did not follow the waiting place'}
            }
            '^strideTack' {if($r.seconds -lt 21.3 -or $r.metres -lt 22 -or $r.png_saved -lt 40){throw 'Incomplete turn study'}}
            '^stride.*Hitch' {if($r.hitch_long_frames -lt 3 -or $r.hitch_short_frames -lt 3){throw 'No uneven frame intervals'}}
        }
        $result+=[pscustomobject]@{probe=$probe;hz=$hz;metres=$r.metres;seconds=$r.seconds;marks=$r.marks;frames=$r.png_saved;resets=$r.resets}
        Write-Output ('PASS {0}  {1:N1} m  {2:N1} s  {3} captures' -f $probe,$r.metres,$r.seconds,$r.png_saved)
    }catch{
        $failed+=$id
        Write-Output "FAIL $probe  $($_.Exception.Message)"
        if($_.Exception.Message -match 'timed out'){break}
    }
    if($Quick -and $id -eq 'yardDrumHUD'){break}
}
$result|Export-Csv -LiteralPath "$qa/$Tag.csv" -Encoding utf8 -NoTypeInformation
if(!$result.Count -or $failed.Count){throw "Passed $($result.Count). See $qa for $failed."}
Write-Output "All $($result.Count) installed routes passed in $Name."
