# Verify the story itineraries using ordinary movement and interaction inputs.
# Needs a rebuilt editor, the working project and the game's offline data.
[CmdletBinding()]
param(
    [ValidatePattern('^[0-9]{1,14}[a-z]?$')]
    [string]$Tag = (Get-Date -Format 'yyyyMMddHHmmss'),
    [ValidateSet(30, 60)][int]$Hz = 30,
    [switch]$ReadAloud,
    [switch]$Publish,
    [string]$Python = 'python'
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$mark=if($ReadAloud){"HearHUD$Tag"}else{$Tag}
$stories=@('Byline','Clay','Glass','Ferry','Curtain','Cricket')
$names=foreach($story in $stories){"heronEavesReedsTrek${story}Keys$mark"}
$tool=Join-Path $PSScriptRoot 'reed_walk.py'
foreach($name in $names){
    if(Test-Path -LiteralPath (Join-Path $root "Saved/Checks/$name")){
        throw "An earlier result uses $name. Run with a new numeric tag."
    }
}
& $Python $tool --help | Out-Null
if($LASTEXITCODE){throw 'Read Docs/Walks.md for the Python prerequisites.'}
foreach($name in $names){
    Write-Output "Walking $name"
    if($ReadAloud){
        # Leave the GPU free while a player is exploring the separate Windows build.
        while(Get-Process -Name Bianjing -ErrorAction SilentlyContinue){
            Start-Sleep -Seconds 3
        }
        & (Join-Path $PSScriptRoot play.ps1) -Probe $name -Hz $Hz -Offscreen -Options '-CoreLimit=6 -RiverQuiet -RecitalTest'
    }else{
        & (Join-Path $PSScriptRoot play.ps1) -Probe $name -Hz $Hz -Offscreen -Options '-CoreLimit=6 -RiverQuiet' -NoAudio -NoGraphics
    }
}
$verify=@($tool,$mark)
if($ReadAloud){$verify+='--readings'}
if(!$Publish){$verify+='--check'}
& $Python @verify
if($LASTEXITCODE){throw 'Journey checks failed.'}
