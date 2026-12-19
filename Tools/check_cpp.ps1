# Development source and reflection checks only. Never links or loads game DLLs.
param([string[]]$Names=@(),[switch]$SkipReflection)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$ueRoot = & (Join-Path $PSScriptRoot 'engine_path.ps1')
$engine="$ueRoot"
$compiler='C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Tools/MSVC/14.44.35207/bin/Hostx64/x64/cl.exe'
$validation=Join-Path $root 'QA/Syntax'
$module=Join-Path $root 'Source/Bianjing'
$meta=Join-Path $root 'Intermediate/Build/Win64/BianjingEditor/BianjingEditor.uhtmanifest'
$initial=Join-Path $root 'Intermediate/Build/Win64/x64/UnrealEditor/Development/Bianjing/RiverMode.cpp.obj.rsp'
New-Item -ItemType Directory -Force $validation |Out-Null
if(!$SkipReflection){
    $spec=Get-Content -LiteralPath $meta -Raw | ConvertFrom-Json -Depth 65
    $target=$spec.Modules | Where-Object Name -eq Bianjing
    $target.PrivateHeaders=@(Get-ChildItem -LiteralPath $module -Filter '*.h' | Where-Object {Select-String -Path $_.FullName -Pattern '\.generated\.h' -Quiet}|ForEach-Object FullName)
    $scan=Join-Path $validation 'Syntax.uhtmanifest'
    $target.OutputDirectory=$validation
    $target.GeneratedCPPFilenameBase=Join-Path $validation 'Bianjing.gen'
    $spec | ConvertTo-Json -Depth 65 -Compress | Set-Content -Encoding utf8NoBOM -LiteralPath $scan
    & "$engine/Binaries/ThirdParty/DotNet/10.0/win-x64/dotnet.exe" "$engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.dll" '-Mode=UnrealHeaderTool' "$root/Bianjing.uproject" $scan '-WarningsAsErrors' '-installed' *> "$validation/headers.log"
    if($LASTEXITCODE -ne 0){ Get-Content "$validation/headers.log" -Tail 12; throw 'Header analysis failed' }
}
if(!$Names){$Names=@(Get-ChildItem -LiteralPath $module -Filter '*.cpp'|ForEach-Object BaseName)}
$flags=Get-Content -LiteralPath $initial | Where-Object {$_ -notmatch '^(/Fo|/experimental:log|/sourceDependencies|")'}
$failed=0
Push-Location "$engine/Source"
try{
    foreach($label in $Names) {
        $src=(Resolve-Path "$module/$label.cpp").Path
        $response=Join-Path $validation "$label.rsp"
        @('/Zs',('/I"'+$validation+'"'),('"'+$src+'"'))+$flags|Set-Content -Encoding utf8NoBOM -LiteralPath $response
        & $compiler ("@"+$response) *> "$validation/$label.log"
        $exitcode=$LASTEXITCODE
        if($exitcode -ne 0){Get-Content "$validation/$label.log" -First 14;$failed+=1}
        Write-Output "$label syntax result $exitcode"
    }
} finally { Pop-Location }
if($failed){throw "$failed source checks failed"}
