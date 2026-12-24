# Each new case owns its input, profile and evidence. No shared saves.
param(
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Name='',
    [ValidatePattern('^[0-9]{1,14}$')][string]$Tag=(Get-Date -Format 'yyyyMMddHHmmss'),
    [string[]]$Include=@(),[switch]$Render,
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
    Branch='Branch'
    Gauge='Gauge'
    Crest='Crest'
    Inner='inner'
    Outer='outer'
    Posts='Posts'
    ClayBreak='Clay'
    ClayKeep='ClayKeep'
    ClayNamed='ClayNamed'
}
if($Render){$routes.Add('Shoes','Shoes')}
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
    if($id -in 'Crest','Gauge','Inner','Outer'){
        $arglist=@()
        if($id -eq 'Crest'){$arglist+='--cross'}
        if($id -in 'Inner','Outer'){$arglist+=@('--ward',$walk)}
        & $Python (Join-Path $PSScriptRoot 'courtyard_walk.py') $file @arglist
        if($LASTEXITCODE){throw 'Failed to derive roof sections'}
    }elseif($id -ne 'Posts'){
        $ref=if($id.StartsWith('Clay')){"Design/Walks/$walk.txt"}else{"Design/Boatwalk/$walk.txt"}
        Copy-Item -LiteralPath (Join-Path $root $ref) -Destination $file
    }
    $opts='-CoreLimit=6 -RiverFoley'
    if($Name){
        & "$PSScriptRoot/test_game.ps1" -Name $Name -Probe $probe -Quiet -Hz $Hz -Options $opts -Timeout 1800 -NoGraphics:(!$Render)|Out-Null
    }else{
        & "$PSScriptRoot/play.ps1" -Probe $probe -Offscreen -Hz $Hz -Options "$opts -RiverQuiet" -NoGraphics:(!$Render)|Out-Null
    }
    $r=Get-Content -LiteralPath (Join-Path $out report.json) -Raw -Encoding utf8|ConvertFrom-Json
    if(!$r.pass -or $r.resets -or $r.case -cne $probe -or $r.null_rhi -eq [bool]$Render){throw "Check $out"}
    if($id -eq 'Gauge' -and ($r.tile_misses -or $r.tile_verticals -or $r.tile_checks -lt 1404)){throw "Review the six pitches in $probe"}
    if($id -eq 'Branch' -and ($r.wet_marks -ne 19 -or $r.dry_marks -ne 1)){throw 'The two streams did not connect'}
    if($id -eq 'Crest' -and $r.on_foot -ne 12){throw 'Did not traverse all crests'}
    if($id -eq 'Shoes' -and $r.satchel_checks -ne 6){throw 'Check the witness and the cabinet'}
    Write-Output "$probe  $($r.seconds) s  $($r.metres) m"
}
