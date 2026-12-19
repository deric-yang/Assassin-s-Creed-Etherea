# Resolve the installation directory once for interactive, test and cook builds.
$install = if ($env:BIAN_UE_ROOT) { $env:BIAN_UE_ROOT } else { 'D:/UE_5.8' }
$dir = Join-Path $install 'Engine'
if (!(Test-Path -LiteralPath (Join-Path $dir 'Build/Build.version'))) {
    throw "Unreal Engine not found in $install. Set BIAN_UE_ROOT to the directory containing Engine."
}
(Resolve-Path -LiteralPath $dir).Path
