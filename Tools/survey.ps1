[CmdletBinding(DefaultParameterSetName='Verify')]
param(
    [Parameter(ParameterSetName='Capture',Mandatory=$true)][switch]$Capture,
    [Parameter(ParameterSetName='Apply',Mandatory=$true)][string]$Apply,
    [Parameter(ParameterSetName='RefreshPins',Mandatory=$true)][switch]$RefreshPins,
    [Parameter(ParameterSetName='Verify')][switch]$Verify
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$python=Join-Path $root 'Local/py/Scripts/python.exe'
if (!(Test-Path -LiteralPath $python)) { $python='python' }
function Invoke-InkCheck {
    & $python (Join-Path $PSScriptRoot 'ink_index.py') @args
    if ($LASTEXITCODE -ne 0) { throw 'Map revision does not match the city.' }
}
if ($Capture) {
    $name='heronEavesSurvey'+(Get-Date -Format 'yyyyMMddHHmmss')
    & "$PSScriptRoot/play.ps1" -Probe $name -Width 3072 -Height 1728 -Hz 20 -Offscreen -NoAudio -Options '-RiverQuiet -CoreLimit=6'
    Invoke-InkCheck --capture $name
    Write-Output "Image-to-image input  $root/Saved/Checks/$name/Survey.png"
    Write-Output "Read Docs/Handscroll.md and Design/Survey/City.txt before painting."
} elseif ($Apply) {
    $file=(Resolve-Path -LiteralPath $Apply).Path
    Invoke-InkCheck --prepare $file
    & "$PSScriptRoot/ue.ps1" -Script mist_scroll.py -Options '-CoreLimit=6'
}
if ($Apply -or $RefreshPins) {
    $name='heronEavesChartHUD'+(Get-Date -Format 'yyyyMMddHHmmss')
    & "$PSScriptRoot/play.ps1" -Probe $name -Width 1600 -Height 900 -Hz 24 -Offscreen -NoAudio -Options '-RiverQuiet -ScholarPaper -CoreLimit=6'
    if ($RefreshPins) { Invoke-InkCheck --refresh-pins $name }
    else { Invoke-InkCheck --accepted $name }
    Write-Output "Visually inspect $root/Saved/Checks/$name before release."
} elseif (!$Capture) {
    Invoke-InkCheck
}
