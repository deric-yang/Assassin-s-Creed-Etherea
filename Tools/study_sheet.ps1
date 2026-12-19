param([Parameter(Mandatory=$true)][string]$Case,[int]$Size=448,[string]$Dir="",[string]$At="",[int]$Cols=3)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
if(!$Dir){$Dir=Join-Path $root "Saved/Checks/$Case"}
if(!$At){$At='Bridgehead,RainStall,Ivy,Bridge,Wake,Quay,Weir,Roofs,Market,Well,Wall,Lamps,Skyline'}
$target=Join-Path $root "QA/$Case.jpg"
$tools=Get-Command ffmpeg.exe -ErrorAction SilentlyContinue
$ff=if($env:BIAN_FFMPEG){$env:BIAN_FFMPEG}elseif($tools){$tools.Source}else{throw 'Install ffmpeg or set BIAN_FFMPEG to ffmpeg.exe.'}
$pictureList=@()
foreach($item in ($At -split ',')){
    $file=Join-Path $Dir "$item.png"
    if(Test-Path $file){$pictureList+="file '$($file.Replace('\','/'))'"}
}
$list=Join-Path $root "QA/$Case.frames"
if(!$pictureList.Count){throw "No captured frames for $Case in $Dir"}
[System.IO.File]::WriteAllLines($list,[string[]]$pictureList,[System.Text.UTF8Encoding]::new($false))
$rows=[math]::Ceiling($pictureList.Count/$Cols)
& $ff -v error -y -f concat -safe 0 -i $list -vf "scale=$($Size):-2:flags=lanczos,tile=$($Cols)x$($rows):padding=3:color=0x18232c" -frames:v 1 -q:v 2 $target
if($LASTEXITCODE -ne 0){throw "Failed to assemble $Case"}
Write-Output $target
