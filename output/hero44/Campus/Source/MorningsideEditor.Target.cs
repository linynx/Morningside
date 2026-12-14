using UnrealBuildTool;

public class MorningsideEditorTarget : TargetRules
{
    public MorningsideEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V7;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;
        ExtraModuleNames.Add("Morningside");
    }
}
