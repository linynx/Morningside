using UnrealBuildTool;

public class Morningside : ModuleRules
{
    public Morningside(ReadOnlyTargetRules Target) : base(Target)
    {
        PrivateDependencyModuleNames.Add("AnimGraphRuntime");
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] {
            "Core", "CoreUObject", "Engine", "InputCore", "RapidJSON", "ProceduralMeshComponent"
        });
    }
}
