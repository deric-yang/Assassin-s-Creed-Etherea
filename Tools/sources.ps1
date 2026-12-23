# UBT 5.8 may reuse the old list of translation units even with
# -NoUBTMakefiles, for example after adding a source in an existing module.
# Distinguish changes in names from ordinary edits. Invalidate the cached
# graph in the same way as an edit to the rules file, preserving its bytes.
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$dir=Join-Path $root 'Source/Bianjing'
$build=Join-Path $root 'Intermediate/Build'
$inventory=Join-Path $build 'BianjingSourceList.txt'
$names=(Get-ChildItem -LiteralPath $dir -File -Recurse |
    Where-Object { $_.Extension -in '.cpp','.h','.inl','.cs' } |
    ForEach-Object { $_.FullName.Substring($dir.Length) } |
    Sort-Object -CaseSensitive) -join "`n"
if (!(Test-Path -LiteralPath $inventory) -or
    [System.IO.File]::ReadAllText($inventory) -cne $names) {
    [void][System.IO.Directory]::CreateDirectory($build)
    if ((Get-ChildItem -LiteralPath $build -Filter 'Makefile.bin' -File -Recurse | Select-Object -First 1)) {
        (Get-Item -LiteralPath (Join-Path $dir 'Bianjing.Build.cs')).LastWriteTimeUtc=[DateTime]::UtcNow
        Write-Host 'Source file list changed. Refreshing the build graph.'
    }
    [System.IO.File]::WriteAllText($inventory,$names)
}
