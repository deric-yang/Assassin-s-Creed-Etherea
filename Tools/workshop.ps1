param([Parameter(Mandatory=$true)][string]$Script,[switch]$Seed,[switch]$Render, [string]$Options='')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$ueRoot = & (Join-Path $PSScriptRoot 'engine_path.ps1')
$studio=Join-Path $root 'Local/Workshop'
$logPath=Join-Path $root "QA/studio_$([IO.Path]::GetFileNameWithoutExtension($Script)).log"
$scriptPath=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot $Script)).Path
if ($Seed -or !(Test-Path "$studio/Workshop.uproject")){
    New-Item -ItemType Directory -Force -Path "$studio/Content","$studio/Config" | Out-Null
    Copy-Item -LiteralPath "$PSScriptRoot/Workshop.uproject" -Destination "$studio/Workshop.uproject"
    foreach($folder in @('River','Blockout')){
        if(Test-Path -LiteralPath "$root/Content/$folder"){ Copy-Item -Recurse -Force -LiteralPath "$root/Content/$folder" -Destination "$studio/Content" }
    }
    $lines=Get-Content -LiteralPath "$root/Config/DefaultEngine.ini" | Where-Object { !($_ -match 'GlobalDefaultGameMode|GameName=|EditorStartupMap=') }
    $lines | Set-Content -Encoding utf8NoBOM -LiteralPath "$studio/Config/DefaultEngine.ini"
}
$extra = @($Options.Split(' ',[StringSplitOptions]::RemoveEmptyEntries))
$project=Join-Path $studio 'Workshop.uproject'
if ($Render) {
    $launch=@($project,('-ExecutePythonScript='+$scriptPath),'-RenderOffscreen','-windowed','-ResX=1280','-ResY=720','-NoSplash','-Unattended','-NoCrashDialog','-NoSound',('-abslog='+$logPath))+$extra
    $proc=Start-Process "$ueRoot/Binaries/Win64/UnrealEditor.exe" -ArgumentList $launch -WindowStyle Hidden -PassThru -Wait
    $engineExit=$proc.ExitCode
} else {
    & "$ueRoot/Binaries/Win64/UnrealEditor-Cmd.exe" $project '-run=pythonscript' ('-script='+$scriptPath) '-nullrhi' '-unattended' '-nosplash' '-stdout' '-NoSound' '-NoP4' @extra *> $logPath
    $engineExit=$LASTEXITCODE
}
if ($engineExit -ne 0 -or (Select-String -LiteralPath $logPath -SimpleMatch 'LogPython: Error:' -Quiet)) {
    Select-String -Path $logPath -Pattern 'Error:|Fatal error' | Select-Object -Last 12
    throw "Unreal preview failed in $Script (see $logPath)"
}
Get-Content -LiteralPath $logPath -Tail 4
