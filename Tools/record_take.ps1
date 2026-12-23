param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Probe,
    [ValidateRange(24,60)][int]$Rate=30,
    [int]$Width=1920,[int]$Height=1080,[string]$Options='',
    [ValidateRange(0,255)][double]$Start=0,
    [ValidateRange(0.1,258)][double]$Span=200,
    [switch]$HUD,[switch]$CheckOnly,[string]$Python='',
    [switch]$FieldOnly,[switch]$TempFrames
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$target=Join-Path $root "Saved/Checks/$Probe"
$frames=if($TempFrames){
    if(!$env:TEMP -or ![IO.Path]::IsPathFullyQualified($env:TEMP)){throw 'TEMP must be an absolute directory'}
    Join-Path $env:TEMP "BianjingFrames/$Probe"
}else{$target}
if(Test-Path -LiteralPath (Join-Path $frames Picture.bgra)){
    throw 'This take name is already in use. Supply a new name.'
}
# Check the encoder before allocating the large uncompressed capture.
if(!$Python){
    $Python=Join-Path $root 'Local/py/Scripts/python.exe'
    if(!(Test-Path -LiteralPath $Python -PathType Leaf)){$Python='python'}
}
& $Python -c 'import numpy, imageio_ffmpeg; imageio_ffmpeg.get_ffmpeg_exe()'
if($LASTEXITCODE -ne 0){throw 'Capture requires NumPy, imageio-ffmpeg and FFmpeg. Select a Python interpreter with -Python.'}
$flags=@(
    '-CoreLimit=7','-UseFixedTimeStep',"-fps=$Rate",
    '-ini:Engine:[ConsoleVariables]:au.nrt.RenderEveryTick=0',
    '-ini:Engine:[ConsoleVariables]:au.NeverMuteNonRealtimeAudioDevices=1',
    '-ini:Engine:[Audio]:UseAudioThread=false',
    '-ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1',
    '-DeterministicAudio','-RiverMix','-NoRiverShots','-RiverTake',
    ('-TakeAt='+$Start.ToString([cultureinfo]::InvariantCulture)),
    ('-TakeFor='+$Span.ToString([cultureinfo]::InvariantCulture)),$Options)
if($TempFrames){$flags+='-RiverTempFrames'}
if($FieldOnly){$flags+='-RiverFieldOnly'}
& (Join-Path $PSScriptRoot play.ps1) -Probe $Probe -Width $Width -Height $Height -Offscreen -Options ($flags -join ' ') -NoHUD:(!$HUD)
$check=Get-Content -LiteralPath (Join-Path $target report.json) -Raw | ConvertFrom-Json
if(!$check.pictureWritten -or !$check.mixWritten -or $check.pictureWidth -ne $Width -or $check.pictureHeight -ne $Height){
    throw 'Missing picture, unexpected dimensions or no offline game mix'
}
if($TempFrames -and !$check.tempFrames){throw 'Expected temporary storage. Rebuild the editor.'}
if($FieldOnly -and !$check.fieldOnly){throw 'Expected a separate ambience track. Rebuild the editor.'}
$checks=@()
if($CheckOnly){$checks+='--check-only'}
& $Python (Join-Path $PSScriptRoot 'encode_take.py') $Probe @checks
if($LASTEXITCODE -ne 0){throw 'Failed take validation or encode'}
