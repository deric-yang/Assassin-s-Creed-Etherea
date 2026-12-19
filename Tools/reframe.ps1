# Keep an intact copy of generated mesh packages when material slots change.
# Interchange can preserve unused slots while reimporting in place.
param([switch]$Preview)
$ErrorActionPreference='Stop'
$project=Split-Path $PSScriptRoot -Parent
$source=Get-Content -LiteralPath (Join-Path $project 'SourceAssets/Architecture/kit.json') -Raw | ConvertFrom-Json -AsHashtable
$old=Get-Content -LiteralPath (Join-Path $project 'QA/kit_import.json') -Raw | ConvertFrom-Json -AsHashtable
$root=(Resolve-Path -LiteralPath (Join-Path $project 'Content/River/Kit')).Path
$archive=Join-Path $project ("Local/PreviousInterchange/"+[DateTime]::UtcNow.ToString('yyyyMMdd_HHmmss'))
foreach ($id in $source.Keys) {
    if (!$old.ContainsKey($id) -or $id -notmatch '^[A-Za-z0-9_]+$') { continue }
    $entry=$source[$id]
    if ($old[$id].asset -cne "/Game/River/Kit/SM_$id" -or $entry.sha256 -eq $old[$id].sha256) { continue }
    $orphans=@($old[$id].slots | Where-Object { $_ -notin $entry.slots })
    if (!$orphans.Count) { continue }
    $inputFile=Join-Path $root "SM_$id.uasset"
    if (!(Test-Path -LiteralPath $inputFile)){continue}
    $canonical=(Resolve-Path -LiteralPath $inputFile).Path
    if ((Split-Path $canonical -Parent) -ne $root) {throw "Unexpected location $canonical"}
    if ((Get-FileHash -LiteralPath (Join-Path $project "SourceAssets/Architecture/SM_$id.glb")).Hash -ne $entry.sha256) {throw "GLB hash mismatch $id"}
    Write-Output "$id $orphans"
    if (!$Preview) {
        if (!(Test-Path -LiteralPath $archive)) { New-Item -ItemType Directory -Path $archive | Out-Null }
        Move-Item -LiteralPath $canonical -Destination $archive
    }
}
