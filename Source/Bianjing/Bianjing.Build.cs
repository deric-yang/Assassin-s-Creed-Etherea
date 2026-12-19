using UnrealBuildTool;
public class Bianjing : ModuleRules
{
    public Bianjing(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] {
            "Core", "CoreUObject", "Engine", "InputCore", "Json", "JsonUtilities",
            "AudioMixer", "AudioMixerCore", "NonRealtimeAudioRenderer",
            "RHI", "RenderCore", "ImageCore", "AnimGraphRuntime", "Niagara", "SlateCore", "ProceduralMeshComponent"
        });
    }
}
