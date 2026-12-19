# Use Epic's content-only game mode with Blueprint logic. No editor Python tick callback.
param([string]$Map='/Game/River/Maps/L_Dawn',[string]$Label='play',[string]$Options='',[switch]$QA,[switch]$NoGraphics,[switch]$SafeGraphics,[switch]$Audible,[int]$Width=1600,[int]$Height=900,[int]$Timeout=900)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$ueRoot = & (Join-Path $PSScriptRoot 'engine_path.ps1')
$module=Join-Path $root 'Studio/RainOnTheBian.uproject'
$dir=Join-Path $root 'QA/Game'
New-Item -ItemType Directory -Force -Path $dir |Out-Null
$log=Join-Path $dir "$Label.log"
$editor="$ueRoot/Binaries/Win64/UnrealEditor.exe"
$launch=@(('"{0}"' -f $module),$Map,'-game',('-abslog="{0}"' -f $log),'-NoSplash','-NoP4','-NoAutoRecompile','-windowed',"-ResX=$Width","-ResY=$Height")
if($NoGraphics){$launch+=@('-nullrhi','-NoSound')}
elseif($SafeGraphics){$launch+=@('-d3d11','-sm5')}
if($Options){$launch+=@($Options.Split(' ',[StringSplitOptions]::RemoveEmptyEntries))}
if($QA){
    $launch+=@('-RenderOffscreen','-Unattended','-NoCrashDialog','-CoreLimit=6')
    if(!$Audible){$launch+='-NoSound'}
    $p=Start-Process -FilePath $editor -ArgumentList $launch -WindowStyle Hidden -PassThru
    if(!$p.WaitForExit($Timeout*1000)){
        if(!$p.HasExited){$p.Kill()}
        throw "Standalone test timed out after $Timeout seconds. Check $log"
    }
    Select-String -LiteralPath $log -Pattern 'BIAN |LogBlueprintUserMessages:|LogScript: Warning:|LogBlueprint: Error:|Fatal error:'|Select-Object -Last 11|ForEach-Object { $_.Line }
    if($p.ExitCode -ne 0 -or (Select-String -LiteralPath $log -Pattern 'LogBlueprint: Error:|Fatal error:|Blueprint Runtime Error|LogScript: Error:' -Quiet)){
        throw "Standalone game failed. Check $log"
    }
} else {
    Start-Process -FilePath $editor -ArgumentList $launch
}
