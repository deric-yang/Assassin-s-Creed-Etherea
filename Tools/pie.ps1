# Preview only in UE editor. The user-facing mode uses the editor's own player viewport.
param([string]$Script='session.py',[string]$Options='',[switch]$QA,[switch]$NoGraphics,[switch]$SafeGraphics,[int]$Width=1360,[int]$Height=768)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$ueRoot = & (Join-Path $PSScriptRoot 'engine_path.ps1')
$base=Join-Path $root 'Local/Workshop'
$module=Join-Path $base 'Workshop.uproject'
$main=(Resolve-Path (Join-Path $PSScriptRoot $Script)).Path
$log=Join-Path $root "QA/pie_$([IO.Path]::GetFileNameWithoutExtension($Script)).log"
$editor="$ueRoot/Binaries/Win64/UnrealEditor.exe"
$params=@($module,"-ExecutePythonScript=$main","-abslog=$log",'-NoSplash','-NoP4','-NoRestoreOpenAssetTabs','-windowed',"-ResX=$Width","-ResY=$Height",'-NoLoadingScreen','-NoAutoRecompile')+@($Options.Split(' ',[StringSplitOptions]::RemoveEmptyEntries))
if($NoGraphics){$params+=@('-nullrhi','-NoSound')}
elseif($SafeGraphics){$params+=@('-d3d11','-sm5')}
if($QA){
    $params+=@('-NoSound','-RenderOffscreen','-Unattended','-NoCrashDialog','-RiverQA')
    $p=Start-Process -FilePath $editor -ArgumentList $params -WindowStyle Hidden -PassThru -Wait
    if($p.ExitCode -ne 0 -or (Select-String -LiteralPath $log -Pattern 'LogPython: Error:|Fatal error:|BIAN PIE FAILED' -Quiet)){
        Select-String -LiteralPath $log -Pattern 'LogPython: Error:|Fatal error:|BIAN PIE FAILED'|Select-Object -Last 12
        throw "Preview $Script failed in Unreal Editor."
    }
    Select-String -LiteralPath $log -SimpleMatch 'BIAN PIE' |Select-Object -Last 6
} else {
    # The interactive viewport is for the player.
    Start-Process -FilePath $editor -ArgumentList $params
}
