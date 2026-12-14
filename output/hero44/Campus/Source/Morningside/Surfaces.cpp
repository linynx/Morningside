#include "Surfaces.h"

#include "Components/SceneCaptureComponentCube.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTargetCube.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TimerManager.h"

namespace
{
struct FScan
{
    const TCHAR* Name;
    FColor Mean;
    float Centimeters;
};

// Spatial scale and approximate albedo of the CC0 scans. Normal maps are
// converted from OpenGL to DirectX during import in Tools/textures.py.
const FScan Brick    {TEXT("brick"),     {142,103,80}, 140};
const FScan Limestone{TEXT("limestone"), {197,165,128},300};
const FScan Pavers   {TEXT("pavers"),    {116,64,50},  180};
const FScan Grass    {TEXT("grass"),     {151,131,89}, 200};
const FScan Concrete {TEXT("concrete"),  {118,107,89}, 200};
const FScan Asphalt  {TEXT("asphalt"),   {89,80,70},   208};
const FScan Oak      {TEXT("wood"),      {99,63,40},   100};
const FScan Bark     {TEXT("bark"),      {86,71,60},   150};
const FScan Marble   {TEXT("marble"),    {177,157,122},150};

UTexture2D* Image(const FScan& Scan, const TCHAR* Kind)
{
    const FString Key = FString(Scan.Name) + TEXT("_") + Kind;
    return LoadObject<UTexture2D>(nullptr, *(TEXT("/Game/Golden/Maps/") + Key + TEXT(".") + Key));
}
}

FCampusSurface FCampusSurface::Create(AActor* Owner, const FString& Name, const FColor& Color, bool bDistrict)
{
    FCampusSurface Result;
    const FScan* Scan = nullptr;
    const FString K = Name.ToLower();
    auto Is = [&](const TCHAR* Needle) { return K.Contains(Needle); };
    auto& Leaf = Result.bFoliage;
    auto& Glass = Result.bGlass;
    Leaf = Is(TEXT("leaf")) || Is(TEXT("hedge")) || Is(TEXT("foliage"));
    Glass = Is(TEXT("glass")) || Is(TEXT("reflection")) || Is(TEXT("glazing")) ||
            K == TEXT("water") || Is(TEXT("spandrel"));
    Result.bDamp = K == TEXT("pavers") || K == TEXT("path") || K == TEXT("road");
    Result.bSculpture = Leaf || Is(TEXT("bronze")) || Is(TEXT("copper")) || Is(TEXT("dome")) || Is(TEXT("bark")) || Is(TEXT("column"));
    FLinearColor Pigment = FLinearColor::FromSRGBColor(Color);
    float Rough = .74f, NormalStrength = .78f, Metal = 0, Luminance = 0;
    if (Glass)
    {
        Metal = .43f;
        Rough = K == TEXT("water") ? .14f : .19f;
        Pigment *= K == TEXT("water") ? .62f : .45f;
    }
    else if (Leaf)
    {
        Scan = &Grass;
        Rough = 1.22f;
        NormalStrength = .45f;
        Pigment *= .76f;
    }
    else if (Is(TEXT("bark"))) { Scan=&Bark; Rough=1.10f; }
    else if (Is(TEXT("grass"))) { Scan=&Grass; Rough=1.10f; Pigment *= .82f; }
    else if (Is(TEXT("brick")) || Is(TEXT("burntclay")) || Is(TEXT("terracotta")) || K == TEXT("skyline2"))
    {
        Scan=&Brick;
        Rough=1.04f;
        NormalStrength=1.05f;
        Pigment = Pigment * FLinearColor(.91f, .89f, .90f);
    }
    else if (K == TEXT("pavers") || K == TEXT("path"))
    {
        Scan=&Pavers;
        Rough=.94f;
        NormalStrength=1.09f;
        Pigment = Pigment * FLinearColor(.81f, .89f, .95f);
    }
    else if(Is(TEXT("precast")))
    {
        Scan=&Limestone;
        Rough=.97f;
        NormalStrength=.163f;
        Pigment=Pigment*FLinearColor(1.11,1.083,1.05);
    }
    else if (Is(TEXT("ashlar limestone")) || K == TEXT("limestone") || K == TEXT("skyline") || K == TEXT("skyline3"))
    {
        Scan=&Limestone;
        Pigment *= .90f;
        Rough=1.03f;
        NormalStrength=.54f;
    }
    else if (Is(TEXT("oak")) || Is(TEXT("wood"))) { Scan=&Oak; Rough=.82f; }
    else if (Is(TEXT("road")) || K == TEXT("roof")) { Scan=&Asphalt; Rough=1.06f; }
    else if (Is(TEXT("metal")) || Is(TEXT("steel")) || Is(TEXT("copper")) || Is(TEXT("iron")) ||
             Is(TEXT("bronze")) || Is(TEXT("gilt")) || Is(TEXT("aluminium")))
    {
        Metal=Is(TEXT("gilt")) ? .88f : .57f;
        NormalStrength=.11f;
        Rough=Is(TEXT("copper")) ? .75f : .61f;
        Scan=&Marble;
    }
    else if (Is(TEXT("transom")))
    {
        Pigment *= .76f;
        Luminance = 1.12f;
    }
    else if (Is(TEXT("lamp")) || Is(TEXT("glow")) || Is(TEXT("opal")))
    {
        Luminance = Is(TEXT("glow")) ? 8.6f : 3.15f;
        Pigment = Pigment * FLinearColor(1.,.68,.31);
    }
    else if (K==TEXT("panel") || K==TEXT("floor") || K==TEXT("ivory") || Is(TEXT("marble")) ||
             Is(TEXT("terrazzo")) || Is(TEXT("glazedtile")) || K==TEXT("band") || Is(TEXT("column")) ||
             Is(TEXT("limestone")) || Is(TEXT("connemara")) || K==TEXT("vault"))
    {
        Scan = &Marble;
        NormalStrength=.38f;
        Rough=K == TEXT("floor") ? .73f : 1.12f;
        Pigment *= .91f;
    }
    else if (K != TEXT("lane") && K != TEXT("flag") && K != TEXT("ink"))
    {
        Scan = &Concrete;
        Rough = 1.07f;
        NormalStrength = .52f;
        Pigment *= .89f;
    }
    if (Scan)
    {
        Result.Tile = Leaf ? 290 : (Is(TEXT("precast")) ? 76.f : Scan->Centimeters);
        Result.bWeathered = Scan == &Limestone || Scan == &Brick || Scan == &Concrete || Scan == &Marble;
    }
    const TCHAR* Path = Result.bDamp ? TEXT("/Game/Golden/M_Rain.M_Rain") : Glass ? TEXT("/Game/Golden/M_Window.M_Window") : Leaf ?
        TEXT("/Game/Golden/M_Leaves.M_Leaves") : TEXT("/Game/Golden/M_Stone.M_Stone");
    if(K.StartsWith(TEXT("glass"))||K.StartsWith(TEXT("survey glass"))||K.StartsWith(TEXT("survey 113th glass")))Path=TEXT("/Game/Dusk39/M_Rooms.M_Rooms");
    else if (bDistrict && (K == TEXT("district glazing") || K == TEXT("113th glass") || K==TEXT("113th glass curtain"))) Path=TEXT("/Game/District/M_ClearPane.M_ClearPane");
    else if (bDistrict && Leaf) Path=TEXT("/Game/District/M_LeafCluster.M_LeafCluster");
    else if (bDistrict && !Glass && !Result.bDamp) Path=TEXT("/Game/District/M_StreetFurniture.M_StreetFurniture");
    auto* Base = LoadObject<UMaterialInterface>(nullptr, Path);
    if (!Base)
    {
        auto* Plain = LoadObject<UMaterialInterface>(nullptr,TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
        Result.Shader = UMaterialInstanceDynamic::Create(Plain,Owner);
        Result.Shader->SetVectorParameterValue(TEXT("Color"),FLinearColor::FromSRGBColor(Color));
        return Result;
    }
    Result.Shader = UMaterialInstanceDynamic::Create(Base,Owner);
    auto* Mat = Result.Shader;
    if (Scan)
    {
        FLinearColor Mean = FLinearColor::FromSRGBColor(Scan->Mean);
        auto* Texture = Image(*Scan,TEXT("color"));
        if (Texture)
        {
            Mat->SetTextureParameterValue(TEXT("Albedo"),Texture);
            Pigment.R /= Mean.R;
            Pigment.G /= Mean.G;
            Pigment.B /= Mean.B;
        }
        if (auto* T = Image(*Scan,TEXT("normal"))) Mat->SetTextureParameterValue(TEXT("Relief"),T);
        if (auto* T = Image(*Scan,TEXT("roughness"))) Mat->SetTextureParameterValue(TEXT("Microsurface"),T);
    }
    Mat->SetVectorParameterValue(TEXT("Tint"),Pigment);
    Mat->SetScalarParameterValue(TEXT("Metalness"),Metal);
    Mat->SetScalarParameterValue(TEXT("Specular"),Glass ? .52f : .37f);
    Mat->SetScalarParameterValue(TEXT("Roughness"),Rough);
    if (Glass) Mat->SetScalarParameterValue(TEXT("Reflectance"), K==TEXT("water")?.68f:
        (K==TEXT("113th glass")?1.49f:(K==TEXT("113th glass curtain")?1.98f:(K.Contains(TEXT("113th glass"))?.48f:.27f))));
    else
    {
        Mat->SetVectorParameterValue(TEXT("Strength"),FLinearColor(NormalStrength,NormalStrength,1,1));
        Mat->SetScalarParameterValue(TEXT("Emission"),Luminance);
        if (Result.bDamp) Mat->SetScalarParameterValue(TEXT("Reflectance"),.46f);
        if (Leaf) Mat->SetScalarParameterValue(TEXT("Transmission"),.56f);
    }
    return Result;
}

// Capture all six faces once after level initialization. Glass reflects the
// actual campus environment without incurring six additional views per frame.
void CaptureReflections(AActor* Owner, const TArray<UMaterialInstanceDynamic*>& Glass,int32 Local36)
{
    if (!FApp::CanEverRender() || Glass.IsEmpty()) return;
    auto* Cube = NewObject<UTextureRenderTargetCube>(Owner);
    Cube->bHDR=true;
    Cube->bAutoGenerateMips=false;
    Cube->InitAutoFormat(512);
    Cube->UpdateResourceImmediate(true);
    auto* Camera = NewObject<USceneCaptureComponentCube>(Owner);
    Camera->bCaptureEveryFrame=false;
    Camera->bCaptureOnMovement=false;
    Camera->TextureTarget=Cube;
    Camera->CaptureSource = SCS_SceneColorHDR;
    Camera->SetWorldLocation(Local36==2 ? FVector(-28007,26859,1014) : Local36==1 ? FVector(-25882,24880,272):FVector(2600,-440,1250));
    Camera->RegisterComponent();
    TArray<TWeakObjectPtr<UMaterialInstanceDynamic>> Targets;
    for (auto* M : Glass) Targets.Add(M);
    FTimerHandle Once;
    Owner->GetWorld()->GetTimerManager().SetTimer(Once,
        FTimerDelegate::CreateWeakLambda(Camera,[Camera,Targets]()
        {
            Camera->CaptureScene();
            for (const auto& Target : Targets)
                if (Target.IsValid()) Target->SetTextureParameterValue(TEXT("Environment"), Camera->TextureTarget);
            UE_LOG(LogTemp,Display,TEXT("Campus reflections: 512px cubemap, %d window surfaces"),Targets.Num());
        }),Local36==2?.91f:Local36==1?.63f:.33f,false);
}
