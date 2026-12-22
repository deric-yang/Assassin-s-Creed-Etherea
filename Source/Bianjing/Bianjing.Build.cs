using UnrealBuildTool;
public class Bianjing : ModuleRules
{
    public Bianjing(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        // Keep each performance and traversal solver's private helpers file-local.
        // A clean clone must compile the same units as the working tree.
        bUseUnity = false;
        if (Target.Platform == UnrealTargetPlatform.Win64)
            PublicSystemLibraries.AddRange(new string[] { "winhttp.lib", "Advapi32.lib" });
        PublicDependencyModuleNames.AddRange(new string[] {
            "Core", "CoreUObject", "Engine", "InputCore", "Json", "JsonUtilities",
            "AudioMixer", "AudioMixerCore", "NonRealtimeAudioRenderer",
            "RHI", "RenderCore", "ImageCore", "AnimGraphRuntime", "Niagara", "SlateCore", "ProceduralMeshComponent"
        });
    }
}
