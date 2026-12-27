param([Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$folder=Join-Path $root "Distribution/$Name/Windows"
if(!(Test-Path -LiteralPath "$folder/Bianjing.exe")){throw "Missing game in $folder"}
$notes=Join-Path $folder 'Credits'
New-Item -ItemType Directory -Force -Path $notes | Out-Null
Copy-Item -LiteralPath "$root/Docs/Walk.txt" -Destination "$folder/Walk.txt" -Force
Copy-Item -LiteralPath "$root/Docs/Daybook.html" -Destination "$folder/Daybook.html" -Force
Copy-Item -LiteralPath "$root/Tools/FengleTour.cmd" -Destination "$folder/丰乐楼夜游（不存档）.cmd" -Force
$views=Join-Path $folder 'Views'
New-Item -ItemType Directory -Force -Path $views | Out-Null
foreach($page in 'LanternBridge','Scholars','Vigil','Peony','Fitting','Tomorrow','WineShop','HighPosts','GlassLights','TallHall','RingRoad','MaskGate',
    'Wellspring','WhiteLane','ClayWindow','PaperLoft','Basin','SpringStage','PipaPlayer'){
    Copy-Item -LiteralPath "$root/Docs/Views/$page.jpg" -Destination "$views/$page.jpg" -Force
}
Copy-Item -LiteralPath "$root/Docs/Fengle.html" -Destination $folder -Force
$upper=New-Item -ItemType Directory -Path (Join-Path $views 'Loft') -Force
foreach($leaf in @('Lines.js','Steps.jpg')+@(0..19 | ForEach-Object {'Visit{0:D2}.jpg' -f $_})){
    Copy-Item -LiteralPath "$root/Docs/Views/Loft/$leaf" -Destination $upper.FullName -Force
}
Copy-Item -LiteralPath "$root/Docs/WorkshopCredits.txt" -Destination "$notes/Sources.txt" -Force
Copy-Item -LiteralPath "$root/Content/River/Type/OFL.txt" -Destination "$notes/Marcellus.txt" -Force
foreach($family in 'LXGWWenKai-Medium','MaShanZheng-Regular','ZhiMangXing-Regular'){
    Copy-Item -LiteralPath "$root/Content/River/Type/OFL-$family.txt" -Destination "$notes/OFL-$family.txt" -Force
}
foreach($n in 1,2){
    Copy-Item -LiteralPath "$root/Docs/Licenses/Quaternius$n.txt" -Destination "$notes/Quaternius$n.txt" -Force
}
foreach($license in 'Kimodo-Apache','NVIDIA-Open-Model'){
    Copy-Item -LiteralPath "$root/SourceAssets/Kimodo/$license.txt" -Destination "$notes/$license.txt" -Force
}
Copy-Item -LiteralPath "$root/Docs/Licenses/100STYLE-CC-BY-4.txt" -Destination "$notes/100STYLE-CC-BY-4.txt" -Force
