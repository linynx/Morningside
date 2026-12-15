#include "Campus.h"
#include "Surfaces.h"
#include "Misc/Base64.h"

#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/BoxComponent.h"
#include "Line49.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/TextureCube.h"
#include "Engine/StaticMesh.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "Engine/World.h"
#include "GameFramework/PlayerStart.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "ProceduralMeshComponent.h"

THIRD_PARTY_INCLUDES_START
#include "rapidjson/document.h"
THIRD_PARTY_INCLUDES_END

namespace
{
using RValue = rapidjson::Value;
uint8 NumberChannel(const RValue& V) { return V.IsNumber() ? uint8(FMath::Clamp(V.GetDouble(), 0., 255.)) : 0; }

FString Field(const RValue& Object, const char* Name)
{
    return Object.HasMember(Name) && Object[Name].IsString() ? FString(UTF8_TO_TCHAR(Object[Name].GetString())) : FString();
}
double Number(const RValue& Object, const char* Name)
{
    return Object.HasMember(Name) && Object[Name].IsNumber() ? Object[Name].GetDouble() : 0;
}

// Source coordinates are right handed, in metres. The reflection maps CCW
// source triangles to UE's clockwise front faces, including their winding.
FVector ToWorld(double X, double Y, double Z)
{
    return {Y * 100, X * 100, Z * 100};
}
}

#include "DistrictDetails.inl"
#include "Garden46.inl"
#include "LowDoor46.inl"
#include "Quarry46.inl"
#include "Stringer46.inl"
#include "Field47.inl"
#include "Turf47.inl"
#include "Hedge47.inl"
#include "Butler47.inl"
#include "Dial47.inl"
#include "Station48.inl"

void ACampusGameMode::UpdateRail48(double Dt,const FVector& Feet,bool OnFoot)
{
    if(Rail48)
    {
        RailMix48=Rail48->Advance(Dt,Feet-Station48::Origin,OnFoot,Wait49);
        RailSound49=Rail48->Noise;
        Rider49=Rail48->Rider;
        Rail48->SignalFaces.Tick(GetWorld()->GetTimeSeconds());
        Rail48->SignalFaces51.Tick(GetWorld()->GetTimeSeconds());
        if(Hospital52!=INDEX_NONE)Rail48->SignalFaces52.Tick(GetWorld()->GetTimeSeconds());
    }
    Wait49=false;
}

double FFootprint::DistanceSq(const FVector2D& P) const
{
    bool bInside = false;
    double Best = BIG_NUMBER;
    for (int32 I = 0, J = Boundary.Num() - 1; I < Boundary.Num(); J = I++)
    {
        FVector2D A = Boundary[I], B = Boundary[J], D = B - A;
        if ((A.Y > P.Y) != (B.Y > P.Y) && P.X < A.X + (P.Y - A.Y) * D.X / D.Y)
            bInside = !bInside;
        const double Divisor = D.SizeSquared();
        const double T = Divisor > 1.e-8 ? FMath::Clamp(((P - A) | D) / Divisor, 0., 1.) : 0.;
        Best = FMath::Min(Best, (P - A - T * D).SizeSquared());
    }
    return bInside ? 0. : Best;
}

int32 ACampusGameMode::NearestBuilding(const FVector& P, double& Distance) const
{
    double Best = BIG_NUMBER;
    int32 Result = INDEX_NONE;
    for (int32 I = 0; I < Buildings.Num(); ++I)
    {
        const double D = Buildings[I].DistanceSq(FVector2D(P));
        if (D < Best)
        {
            Result = I;
            Best = D;
        }
    }
    Distance = FMath::Sqrt(Best);
    return Result;
}

int32 ACampusGameMode::ClosestFloor(int32 Building, double FeetZ) const
{
    if (!Buildings.IsValidIndex(Building)) return 0;
    const auto& Floors = Buildings[Building].Floors;
    int32 Result = 0;
    double Best = BIG_NUMBER;
    for (int32 I = 0; I < Floors.Num(); ++I)
    {
        const double D = FMath::Abs(Places[Floors[I]].Feet.Z - FeetZ);
        if (D < Best) { Result = I; Best = D; }
    }
    return Result;
}

ACampusGameMode::ACampusGameMode()
{
    DefaultPawnClass = AVisitor::StaticClass();
    HUDClass = ACampusHUD::StaticClass();
}

void ACampusGameMode::InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage)
{
    Super::InitGame(MapName, Options, ErrorMessage);
    FString File;
    if (!FParse::Value(FCommandLine::Get(), TEXT("CampusScene="), File))
        File = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir(), TEXT("../output/scene.json"));
    FString Survey;
    const bool bDistrict=FParse::Value(FCommandLine::Get(),TEXT("District="),Survey);
    if ((bDistrict && !District.Load(Survey)) || !ImportScene(File))
    {
        Problem = TEXT("Unable to load campus. Check output/scene.json and Saved/Logs.");
        UE_LOG(LogTemp, Error, TEXT("Campus: invalid or missing scene %s"), *File);
        Places.Reset();
        Places.AddDefaulted();
    }
    SunAndSky();
    Init39();
    FParse::Value(FCommandLine::Get(), TEXT("CampusSpawn="), FirstPlace);
    if(Metro48!=INDEX_NONE&&FParse::Param(FCommandLine::Get(),TEXT("Subway48")))FirstPlace=Metro48;
    if(Metro49!=INDEX_NONE&&FParse::Param(FCommandLine::Get(),TEXT("Cathedral49")))FirstPlace=Metro49;
    if(Hospital52!=INDEX_NONE&&FParse::Param(FCommandLine::Get(),TEXT("Hospital52")))FirstPlace=Hospital52;
    if (!Places.IsValidIndex(FirstPlace)) FirstPlace = 0;
    const FDestination& S = Places[FirstPlace];
    Start = GetWorld()->SpawnActor<APlayerStart>(S.Feet + FVector(0, 0, 92), FRotator(0, S.Yaw, 0));
}

AActor* ACampusGameMode::ChoosePlayerStart_Implementation(AController* Player)
{
    return Start ? Start.Get() : Super::ChoosePlayerStart_Implementation(Player);
}

void ACampusGameMode::SunAndSky()
{
    UWorld* World = GetWorld();
    auto* Sun = CastChecked<UDirectionalLightComponent>(World->SpawnActor<ADirectionalLight>(
        FVector(0, 0, 10000), FRotator(-21.5, 53, 0))->GetLightComponent());
    Sun->SetMobility(EComponentMobility::Movable);
    Sun->SetLightColor(FLinearColor(1, .765, .543));
    Sun->SetIntensity(7.61f);
    Sun->SetAtmosphereSunLight(false);
    Sun->SetLightSourceAngle(1.25f);
    Sun->SetDynamicShadowDistanceMovableLight(26500);
    Sun->SetDynamicShadowCascades(4);
    Sun->SetCascadeDistributionExponent(2.3f);
    Sun->SetShadowBias(.34f);
    Sun->SetShadowSlopeBias(.48f);
    Sun->ContactShadowLength=.028f;
    Sun->ContactShadowCastingIntensity=.62f;

    auto* DomeMaterial = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Dusk39/M_Horizon.M_Horizon"));
    if(!FParse::Param(FCommandLine::Get(),TEXT("Classic46")))
        if(auto* Day=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Plaza46/M_Air46.M_Air46")))
        {
            DomeMaterial=Day;
            UE_LOG(LogTemp,Display,TEXT("Plaza46 sky registered"));
        }
    if (DomeMaterial)
    {
        auto* Dome = World->SpawnActor<AStaticMeshActor>()->GetStaticMeshComponent();
        Dome->SetMobility(EComponentMobility::Movable);
        Dome->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Dome->SetCastShadow(false);
        Dome->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Sphere.Sphere")));
        Dome->SetWorldScale3D(FVector(29000.));
        auto* Horizon = UMaterialInstanceDynamic::Create(DomeMaterial,Dome);
        Horizon->SetScalarParameterValue(TEXT("Azimuth"),2.45f);
        Horizon->SetVectorParameterValue(TEXT("SunsetColor"),FLinearColor(.91,.98,1.08));
        Dome->SetMaterial(0,Horizon);
        Hue39=Horizon;
    }
    else
    {
        Sun->SetAtmosphereSunLight(true);
        World->SpawnActor<ASkyAtmosphere>();
    }
    auto* Sky = World->SpawnActor<ASkyLight>()->GetLightComponent();
    Sky->SetMobility(EComponentMobility::Movable);
    if (auto* HDR = LoadObject<UTextureCube>(nullptr,TEXT("/Game/Golden/Maps/sky.sky")))
    {
        Sky->SourceType=SLS_SpecifiedCubemap;
        Sky->SetCubemap(HDR);
        Sky->SetSourceCubemapAngle(-140.375f);
    }
    Sky->SetIntensity(1.53f);
    Sky->SetLightColor(FLinearColor(.935,.951,1.));
    Sky->SetLowerHemisphereColor(FLinearColor(.185,.162,.133));
    Sky->RecaptureSky();

    auto* Haze = World->SpawnActor<AExponentialHeightFog>()->GetComponent();
    Haze->SetFogDensity(.044f);
    Haze->SetStartDistance(1900.f);
    Haze->SetFogHeightFalloff(.21f);
    Haze->SetFogInscatteringColor(FLinearColor(.64,.56,.48));
    Haze->SetDirectionalInscatteringColor(FLinearColor(1.18,.625,.27));
    Haze->SetDirectionalInscatteringExponent(7.f);
    Haze->SetDirectionalInscatteringStartDistance(1800.f);
    Haze->SetFogCutoffDistance(245000);

    auto* Grade = World->SpawnActor<APostProcessVolume>();
    Grade->bUnbound=true;
    Sun39=Sun;Sky39=Sky;Air39=Haze;FilmGrade39=Grade;
    auto& P=Grade->Settings;
    P.bOverride_AmbientOcclusionIntensity=true; P.AmbientOcclusionIntensity=1.f;
    P.bOverride_AmbientOcclusionPower=true; P.AmbientOcclusionPower=2.3f;
    P.bOverride_AmbientOcclusionRadius=true; P.AmbientOcclusionRadius=135.f;
    P.bOverride_AmbientOcclusionRadiusInWS=true; P.AmbientOcclusionRadiusInWS=true;
    P.bOverride_AmbientOcclusionBias=true; P.AmbientOcclusionBias=1.15f;
    P.bOverride_AmbientOcclusionQuality=true; P.AmbientOcclusionQuality=86;
    P.bOverride_AmbientOcclusionFadeDistance=true; P.AmbientOcclusionFadeDistance=14000.f;
    P.bOverride_ScreenSpaceReflectionIntensity=true; P.ScreenSpaceReflectionIntensity=70;
    P.bOverride_ScreenSpaceReflectionQuality=true; P.ScreenSpaceReflectionQuality=66;
    P.bOverride_ScreenSpaceReflectionMaxRoughness=true; P.ScreenSpaceReflectionMaxRoughness=.51;
    P.bOverride_ColorSaturation=true; P.ColorSaturation=FVector4(.96,.94,.95,.92);
    P.bOverride_ColorContrast=true; P.ColorContrast=FVector4(1,1,1,1.05);
    P.bOverride_ColorGainShadows=true; P.ColorGainShadows=FVector4(1.,1.,1.035,1.06);
    P.bOverride_VignetteIntensity=true; P.VignetteIntensity=.17f;
    P.bOverride_BloomIntensity=true; P.BloomIntensity=.48f;
    P.bOverride_BloomThreshold=true; P.BloomThreshold=1.25f;
    P.bOverride_AutoExposureBias=true; P.AutoExposureBias=-.03f;
    if (Site)
    {
        auto AddAccent = [this](FVector Origin,float Intensity,float Radius)
        {
            auto* Accent=NewObject<UPointLightComponent>(Site);
            Accent->SetMobility(EComponentMobility::Movable);
            Accent->SetWorldLocation(Origin);
            Accent->SetLightColor(FLinearColor(1.,.584,.248));
            Accent->SetIntensity(Intensity);
            Accent->SetAttenuationRadius(Radius);
            Accent->SetSourceRadius(37.f);
            Accent->SetCastShadows(false);
            Accent->RegisterComponent();
        };
        for (int I=-3; I<=3; ++I)
            if (I) for (double S: {-1.,1.}) AddAccent(FVector(-200.+S*458.,I*1600.,514.),4200,1070);
        AddAccent(FVector(4600,-225,650),4400,605);
        AddAccent(FVector(-26167,24880,103),830.,277.);
        AddAccent(FVector(-26544,24670,180),5170.,493.);
        AddAccent(FVector(-26544,25195,180),4490.,478.);
        auto* Vault=NewObject<UPointLightComponent>(Site);
        Vault->SetMobility(EComponentMobility::Movable);
        Vault->SetWorldLocation(FVector(10200,0,2840));
        Vault->SetLightColor(FLinearColor(1.,.706,.436));
        Vault->SetIntensity(20500.f);
        Vault->SetAttenuationRadius(1900.f);
        Vault->SetSourceRadius(250.f);
        Vault->SetCastShadows(false);
        Vault->RegisterComponent();
    }
    // The six warm pendant lights in Butler's reference room.
    if (Site)
        for (double Side : {-1.,1.})
            for (double X : {580.,1300.,2020.})
            {
                auto* Fixture=NewObject<UPointLightComponent>(Site);
                Fixture->SetMobility(EComponentMobility::Movable);
                Fixture->SetWorldLocation(FVector(-11440.,Side*X,841.));
                Fixture->SetLightColor(FLinearColor(1.,.615,.306));
                Fixture->SetIntensity(2450.f);
                Fixture->SetAttenuationRadius(770.f);
                Fixture->SetSourceRadius(62.f);
                Fixture->SetCastShadows(false);
                Fixture->RegisterComponent();
            }
}

bool ACampusGameMode::ImportScene(const FString& File)
{
    const double StartTime = FPlatformTime::Seconds();
    TArray<uint8> Buffer;
    if (!FFileHelper::LoadFileToArray(Buffer, *File)) return false;
    Buffer.Add(0);
    rapidjson::Document Doc;
    Doc.ParseInsitu(reinterpret_cast<char*>(Buffer.GetData()));
    if (Doc.HasParseError() || !Doc.IsObject() ||
        !Doc.HasMember("materials") || !Doc["materials"].IsObject() ||
        !Doc.HasMember("meshes") || !Doc["meshes"].IsArray() ||
        !Doc.HasMember("spawns") || !Doc["spawns"].IsArray()) return false;

    // Move the revised meshes into the original document without a second
    // copy of the base scene. Keep both in-situ string buffers alive.
    auto Merge=[&](const FString& PatchPath39,TArray<uint8>& ExtraBytes39,rapidjson::Document& Extras39,const TCHAR* Label)
    {
        if(!FFileHelper::LoadFileToArray(ExtraBytes39,*PatchPath39))return false;
        ExtraBytes39.Add(0);
        Extras39.ParseInsitu(reinterpret_cast<char*>(ExtraBytes39.GetData()));
        if(Extras39.HasParseError() || !Extras39.IsObject() || !Extras39.HasMember("omit") ||
           !Extras39.HasMember("meshes") || !Extras39.HasMember("materials"))return false;
        TSet<FString> Replaced;
        for(auto& Entry:Extras39["omit"].GetArray()) Replaced.Add(UTF8_TO_TCHAR(Entry.GetString()));
        RValue Merged(rapidjson::kArrayType);
        auto& Pool=Doc.GetAllocator();
        int32 Rejected=0,Total=0,Solid=0;
        for(auto& Entry:Doc["meshes"].GetArray()){
            if(Replaced.Contains(Field(Entry,"name"))){++Rejected;continue;}
            Merged.PushBack(Entry,Pool);
        }
        if(!Rejected)return false;
        for(auto It=Extras39["materials"].MemberBegin();It!=Extras39["materials"].MemberEnd();++It){
            if(!Doc["materials"].HasMember(It->name.GetString()))Doc["materials"].AddMember(It->name,It->value,Pool);
        }
        for(auto& Entry:Extras39["meshes"].GetArray()){
            const int Count=Entry["indices"].Size()/3;
            Total+=Count;
            if(Entry["collision"].GetBool())Solid+=Count;
            Merged.PushBack(Entry,Pool);
        }
        Doc["meshes"].Swap(Merged);
        UE_LOG(LogTemp,Display,TEXT("%s removed=%d groups=%u faces=%d solid=%d"),
            Label,Rejected,Extras39["meshes"].Size(),Total,Solid);
        return true;
    };
    TArray<uint8> ExtraBytes39,ExtraBytes51;
    rapidjson::Document Extras39,Extras51;
    FString PatchPath39;
    if(FParse::Value(FCommandLine::Get(),TEXT("Close39="),PatchPath39)&&
       !Merge(PatchPath39,ExtraBytes39,Extras39,TEXT("Close39")))return false;
    const FString GatesPath=FPaths::ProjectContentDir()/TEXT("College51/Gates51.json");
    if(Doc.HasMember("district")&&FPaths::FileExists(GatesPath)&&
       !Merge(GatesPath,ExtraBytes51,Extras51,TEXT("Gates51")))return false;

    for (const auto& Point : Doc["spawns"].GetArray())
    {
        if (!Point.IsObject()) continue;
        auto& S = Places.AddDefaulted_GetRef();
        S.Name = Field(Point, "name");
        S.Building = Field(Point, "building");
        S.Level = Field(Point, "level");
        S.Feet = ToWorld(Number(Point, "x"), Number(Point, "y"), Number(Point, "z"));
        S.Yaw = Number(Point, "yaw");
        if (S.Building.IsEmpty()) Landmarks.Add(Places.Num() - 1);
        MapBounds += FVector2D(S.Feet);
    }
    if (Places.IsEmpty()) return false;
    if (Doc.HasMember("buildings") && Doc["buildings"].IsArray())
    {
        for (const auto& Building : Doc["buildings"].GetArray())
        {
            if (!Building.IsObject() || !Building.HasMember("polygon") || !Building["polygon"].IsArray()) continue;
            auto& B = Buildings.AddDefaulted_GetRef();
            B.Name = Field(Building, "name");
            for (const auto& V : Building["polygon"].GetArray())
            {
                if (V.IsArray() && V.Size() >= 2 && V[0].IsNumber() && V[1].IsNumber())
                {
                    B.Boundary.Emplace(V[1].GetDouble() * 100, V[0].GetDouble() * 100);
                    MapBounds += B.Boundary.Last();
                }
            }
            for (int32 I = 0; I < Places.Num(); ++I)
                if (Places[I].Building == B.Name) B.Floors.Add(I);
            B.Floors.Sort([this](int32 A, int32 C) { return Places[A].Feet.Z < Places[C].Feet.Z; });
            const FString Entrance = Field(Building, "entry");
            for (int32 I=0; I<B.Floors.Num(); ++I)
                if (Places[B.Floors[I]].Level == Entrance) B.Entrance = I;
            if (Building.HasMember("confirmed_levels") && Building["confirmed_levels"].IsArray())
                for (const auto& L : Building["confirmed_levels"].GetArray())
                    if (L.IsString()) B.PublishedLabels.Add(UTF8_TO_TCHAR(L.GetString()));
        }
        Buildings.Sort([](const FFootprint& A, const FFootprint& B) { return A.Name < B.Name; });
    }

    auto* Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
    if (!Base) return false;
    Site = GetWorld()->SpawnActor<AActor>();
    auto* Root = NewObject<USceneComponent>(Site);
    Root->SetMobility(EComponentMobility::Static);
    Site->SetRootComponent(Root);
    Root->RegisterComponent();
    TMap<FString, FCampusSurface> Materials;
    TArray<UMaterialInstanceDynamic*> Windows, StreetWindows, ArchWindows;
    for (auto It = Doc["materials"].MemberBegin(); It != Doc["materials"].MemberEnd(); ++It)
    {
        const auto& RGB = It->value;
        if (!RGB.IsArray() || RGB.Size() < 3) continue;
        const FColor Color(NumberChannel(RGB[0]), NumberChannel(RGB[1]), NumberChannel(RGB[2]));
        const FString Key(UTF8_TO_TCHAR(It->name.GetString()));
        const FCampusSurface Style=FCampusSurface::Create(Site,Key,Color,District.Enabled());
        Materials.Add(Key,Style);
        if(Key.StartsWith(TEXT("Glass")))Style.Shader->SetScalarParameterValue(TEXT("RoomScale"),.297);
        if(Key.StartsWith(TEXT("Survey lamp"))||Key==TEXT("Lamp")||Key==TEXT("Glow")||Key==TEXT("Columbia_Opal")) Bulbs39.Add(Style.Shader);
        if(Style.bGlass || Style.bDamp){
            Glass39.Add(Style.Shader);
            Strength39.Add(Style.bDamp?.46f:Key==TEXT("Water")?.68f:Key==TEXT("113th glass")?1.49f:Key==TEXT("113th glass curtain")?1.98f:Key.Contains(TEXT("113th glass"))?.48f:.27f);
        }

        if(Key==TEXT("113th glass curtain")) ArchWindows.Add(Style.Shader);
        else if(Key.Contains(TEXT("113th glass"))) StreetWindows.Add(Style.Shader);
        else if (Style.bGlass || Style.bDamp) Windows.Add(Style.Shader);
    }

    if (District.Enabled()) Materials.Add(TEXT("RoadPaint"),FCampusSurface::Create(Site,TEXT("RoadPaint"),FColor(189,186,175),true));
    Materials.Add(TEXT("WalnutWood"),FCampusSurface::Create(Site,TEXT("WalnutWood"),FColor(116,66,40)));
    Materials.Add(TEXT("Vault"),FCampusSurface::Create(Site,TEXT("Vault"),FColor(64,103,144)));
    // One component per material, collision group and spatial tile. Per-face
    // vertices preserve hard cornices. Limit the size of each physics cook.
    // Separate the movable brass and glass from the drum in source space.
    // Match the three-fold star in the browser, keeping the surveyed shell
    // for exterior-only collision, including its two non-rendered openings.
    const FVector Spindle36(-26305.7,24880.6,-160.);
    Hub36=NewObject<USceneComponent>(Site);
    Hub36->SetMobility(EComponentMobility::Movable);
    Hub36->SetupAttachment(Root);
    Hub36->SetRelativeLocation(Spindle36);
    Hub36->RegisterComponent();
    auto StarVertex36 = [&](const FVector& V)
    {
        const FVector D=(V-Spindle36)*.01;
        const double R=D.Size2D();
        if(R<.030 || R>1.101 || D.Z<.165 || D.Z>2.634) return false;
        for (int J=0;J<3;++J)
        {
            const double A=J*(2.*UE_DOUBLE_PI/3.)-.474;
            const double X=-D.Y,Z=-D.X;
            const double S=X*FMath::Cos(A)+Z*FMath::Sin(A);
            const double Q=Z*FMath::Cos(A)-X*FMath::Sin(A);
            if(S>=.020 && FMath::Abs(Q)<.073) return true;
        }
        return false;
    };
    int32 SurveyValues36=0;
    TMap<FString, FProcMeshSection> Batches;
    TMap<FString, UMaterialInterface*> BatchMaterials;
    int32 Chunks = 0, Triangles = 0, SolidTriangles = 0;
    auto Flush = [&](const FString& Key, FProcMeshSection& Section)
    {
        if (!Section.ProcIndexBuffer.Num()) return;
        auto* Mesh = NewObject<UProceduralMeshComponent>(Site);
        const bool bRotate=Key.StartsWith(TEXT("36R_"));
        Mesh->SetMobility(bRotate?EComponentMobility::Movable:EComponentMobility::Static);
        Mesh->SetupAttachment(bRotate?Hub36.Get():Root);
        if(Key.StartsWith(TEXT("36H_")))
        {
            Mesh->SetHiddenInGame(true);
            Mesh->SetCastShadow(false);
        }
        Mesh->bUseComplexAsSimpleCollision = true;
        Mesh->bUseAsyncCooking = false;
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetCollisionProfileName(Section.bEnableCollision ? TEXT("BlockAll") : TEXT("NoCollision"));
        Mesh->SetMaterial(0, BatchMaterials.FindRef(Key));
        Mesh->SetProcMeshSection(0, Section);
        Mesh->RegisterComponent();
        ++Chunks;
        Section.Reset();
    };
    TArray<FVector> Positions;
    TArray<FVector> Normals;
    PlazaFinish45.Reset();
    bool HasGranite45=false;
    int32 Cheeks45[2]={};
    const bool bPlaza46=!FParse::Param(FCommandLine::Get(),TEXT("Classic46"));
    FGarden46 Garden(Site,bPlaza46);
    FQuarry46 Quarry(Site,bPlaza46);
    TArray<FVector> PlazaBase46;
    int32 StringerCount46=0;
    FLowDoor46 Door(Site,bPlaza46,Doc["meshes"]);
    const bool bField47=!FParse::Param(FCommandLine::Get(),TEXT("Classic47"));
    FFieldLayout47 FieldLayout(Site,bField47,FieldSeats47);
    FTurf47 Turf(Site,bField47,FieldLayout.Blade);
    FHedge47 Hedge(Site,bField47,Materials);
    FButler47 Butler(Site,bField47);
    FDial47 Dial(Site,bField47,Materials,Doc["meshes"]);
    Station48::FOpening SubwayCuts;
    UMaterialInterface* RailMat=nullptr;
    if(District.Enabled()&&!FParse::Param(FCommandLine::Get(),TEXT("Classic48")) &&
       FPaths::FileExists(FPaths::ProjectContentDir()/TEXT("Station48/M_Station48.uasset")))
        RailMat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Station48/M_Station48.M_Station48"));
    Station48::FBuilder Rail(Site,RailMat);
    const bool Subway=RailMat&&Rail.LoadType();
    const bool Write52=FParse::Param(FCommandLine::Get(),TEXT("WriteStreet52"));
    Station48::FPaving50 Avenue;
    int NorthFaces=0,SouthFaces=0;
    const bool Broadway=Subway&&Avenue.Load();
    Station48::FStreet52 West114;
    const bool Amsterdam52=Broadway&&!FParse::Param(FCommandLine::Get(),TEXT("Classic52"));
    if(Amsterdam52&&(!West114.Load()||!District.Correct114()))
    {
        UE_LOG(LogTemp,Error,TEXT("Amsterdam52 missing or incompatible grade and building records"));
        return false;
    }
    if(Amsterdam52)Garden.Paving52=&District;
    for (const auto& M : Doc["meshes"].GetArray())
    {
        if (!M.IsObject() || !M.HasMember("vertices") || !M.HasMember("indices") ||
            !M["vertices"].IsArray() || !M["indices"].IsArray()) return false;
        const auto& V = M["vertices"];
        const auto& I = M["indices"];
        if (V.Size() % 3 || I.Size() % 3) return false;
        FString Mat = Field(M, "material");
        const FString ObjectName = Field(M, "name");
        HasGranite45|=ObjectName==TEXT("Low • Granite flights");
        if (Mat==TEXT("BrickBrown") && ObjectName.Contains(TEXT("Butler")) && ObjectName.Contains(TEXT("Level")))
            Mat=TEXT("WalnutWood");
        if (!bPlaza46 && Mat==TEXT("Columbia_LeadGlass") && ObjectName.Contains(TEXT("Rotunda")))
            Mat=TEXT("Vault");
        const auto Style=Materials.FindRef(Mat);
        auto* Shader = Style.Shader;
        if (!Shader)
        {
            UE_LOG(LogTemp, Error, TEXT("Campus: undefined material '%s'"), *Mat);
            return false;
        }
        const bool bSolid = (M.HasMember("collision") && M["collision"].IsBool() && M["collision"].GetBool())
            || (District.Enabled() && Mat==TEXT("District glazing") && !ObjectName.EndsWith(TEXT("Entry glass")));
        const auto* Remove52=Amsterdam52&&ObjectName==TEXT("District • Blocks / 0,-1")
            ? West114.Cuts.Find(Station48::FStreet52::Key(Mat,bSolid)):nullptr;
        if(Remove52&&Remove52->Num!=int(I.Size()/3))return false;
        const bool Plaza45=!bSolid&&ObjectName==TEXT("Ground • Low Plaza") &&
            (Mat==TEXT("Path")||Mat==TEXT("Pavers"));
        const bool Terrace45=bSolid&&ObjectName==TEXT("Ground • Terraces")&&Mat==TEXT("CutStone");
        Positions.Reset(V.Size() / 3);
        for (unsigned J = 0; J < V.Size(); J += 3)
        {
            if (!V[J].IsNumber() || !V[J+1].IsNumber() || !V[J+2].IsNumber()) return false;
            Positions.Add(ToWorld(V[J].GetDouble(), V[J+1].GetDouble(), V[J+2].GetDouble()));
        }

        // The west edge of the legacy East Campus pad crossed the public
        // sidewalk on Amsterdam. Pull it behind the hospital wall. The
        // adjacent district cells use the corrected 115th Street grid.
        if(Amsterdam52&&ObjectName==TEXT("Ground • Terraces")&&Mat==TEXT("Sidewalk")&&bSolid)
            for(auto& Point52:Positions)
                if(FMath::Abs(Point52.Y-14400.)<.2&&
                   (FMath::Abs(Point52.X+13200.)<.2||FMath::Abs(Point52.X+9600.)<.2))
                    Point52.Y=15800.;
        if(Dial.Select(ObjectName,Mat,bSolid,Shader))continue;
        FieldLayout.Select(ObjectName,Mat,Positions);
        Turf.Consider(ObjectName,Mat,Positions,M,bSolid);
        Door.Set(ObjectName,Mat,Positions,M,bSolid);
        Quarry.Select(ObjectName,Mat,bSolid,Shader);
        Butler.Select(ObjectName,Mat,bSolid,Shader);
        const bool Refinish=Quarry.Material!=FQuarry46::Original;
        if(Garden.Prepare(ObjectName,Mat,Positions,M,Shader))continue;
        FIntPoint Tile(MAX_int32, MAX_int32);
        if(Mat.StartsWith(TEXT("Survey lamp"))||Mat==TEXT("Columbia_Opal")|| (Mat==TEXT("Glow")&&!ObjectName.Contains(TEXT("Level")))){
            const int32 LampType=Mat.StartsWith(TEXT("Survey"))?2:1;
            FVector Cluster=FVector::ZeroVector;int32 Count=0;
            auto FlushLight=[&](){
                if(Count>=6){
                    const auto P=Cluster/Count;
                    if(P.Z<1740.&&(LampType==2||P.Z>105.||ObjectName.Contains(TEXT("Broadway"))))
                        Register39(P,LampType);
                }
                Cluster=FVector::ZeroVector;Count=0;
            };
            for(const auto& At:Positions){
                if(Count>0&&FVector::DistSquared(At,Cluster/Count)>(LampType==2?22000.:12300.))FlushLight();
                Cluster+=At;++Count;
            }
            FlushLight();
        }
        const bool Mosaic=ObjectName.StartsWith(TEXT("Cathedral"))&&Mat.StartsWith(TEXT("Survey glass"));
        const bool Ordinary=Mat.StartsWith(TEXT("Glass"))&&(ObjectName.StartsWith(TEXT("District"))||ObjectName.EndsWith(TEXT("Facade")));
        const bool Residence=Ordinary||Mat.StartsWith(TEXT("Survey 113th glass"))|| (Mat.StartsWith(TEXT("Survey glass"))&&ObjectName.StartsWith(TEXT("Morningside Drive")));
        if(Mosaic)Colors39+=I.Size()/3;

        if (!Garden.ReplacedSprays && M.HasMember("anchors") && M["anchors"].IsArray())
        {
            FRandomStream Spray(1754);
            int32 Fans = 0;
            for (const auto& Anchor : M["anchors"].GetArray())
            {
                if (!Anchor.IsArray() || Anchor.Size()!=5) continue;
                const FVector Center = ToWorld(Anchor[0].GetDouble(),Anchor[1].GetDouble(),Anchor[2].GetDouble());
                const double R = Anchor[3].GetDouble() * 100.;
                const int32 Detail = FMath::Abs(Center.X) < 14000 && FMath::Abs(Center.Y) < 16000 ? 8 : 3;
                const int32 Tone = FMath::Clamp(Anchor[4].GetInt(),0,6);
                const FString LeafID = FString::Printf(TEXT("Leaf%d"),Tone);
                const auto Foliage = Materials.FindRef(LeafID);
                if (!Foliage.Shader) continue;
                const FString Area = FString::Printf(TEXT("Spray_%d_%d_%d"), FMath::FloorToInt(Center.X/9500),FMath::FloorToInt(Center.Y/9500),Tone);
                auto& Patch=Batches.FindOrAdd(Area);
                BatchMaterials.Add(Area,Foliage.Shader);
                for (int32 F=0; F<Detail; ++F)
                {
                    if (Patch.ProcVertexBuffer.Num()>89000) Flush(Area,Patch);
                    const FVector Ray=Spray.VRand();
                    const FVector Mid=Center+R*Ray*.80;
                    const FVector Face=(Ray+FVector::UpVector*.45).GetSafeNormal();
                    const FVector Long=(Ray^FVector::UpVector).GetSafeNormal();
                    const FVector Side=(Face^Long).GetSafeNormal();
                    const double Extent=R*Spray.FRandRange(.26f,.59f);
                    const int First=Patch.ProcVertexBuffer.Num();
                    for(int I0=0;I0<4;++I0)
                    {
                        const FVector2D UV(I0==0 || I0==3?0:1,I0<2?0:1);
                        FProcMeshVertex Vtx;
                        Vtx.Position=Mid+Extent*(Long*(2*UV.X-1)+Side*(2*UV.Y-1));
                        Vtx.Normal=Face;
                        Vtx.Tangent=FProcMeshTangent(Long,false);
                        Vtx.UV0=FVector2D(Mid.Y,Mid.X)/290.+UV*(2*Extent/290.);
                        Vtx.Color=FColor(245,242,212);
                        Patch.ProcVertexBuffer.Add(Vtx);
                        Patch.SectionLocalBox+=Vtx.Position;
                    }
                    for(int D : {0,2,1,0,3,2}) Patch.ProcIndexBuffer.Add(First+D);
                    ++Fans;
                }
            }
            UE_LOG(LogTemp,Display,TEXT("Campus canopy: %d additional leaf sprays"),Fans);
        }
        if (Style.bSculpture)
        {
            Normals.Reset(Positions.Num());
            Normals.AddZeroed(Positions.Num());
            for (unsigned J=0;J<I.Size();J+=3)
            {
                for (unsigned K = 0; K < 3; ++K)
                    if (!I[J+K].IsInt() || !Positions.IsValidIndex(I[J+K].GetInt())) return false;
                const int A=I[J].GetInt(),B=I[J+1].GetInt(),C=I[J+2].GetInt();
                const FVector N=((Positions[C]-Positions[A])^(Positions[B]-Positions[A])).GetSafeNormal();
                Normals[A]+=N;
                Normals[B]+=N;
                Normals[C]+=N;
            }
            for (auto& N : Normals) N.Normalize();
        }
        // The web uses two-sided sheets for thin, open, non-walkable roof trim.
        const bool Grade38=ObjectName.StartsWith(TEXT("District • Terrain / "));
        const bool Cut48=Subway&&Grade38&&bSolid&&Mat==TEXT("Sidewalk");
        const bool Stringer=bPlaza46 && ObjectName==TEXT("Low • Granite flights") &&
            (Mat==TEXT("Flight granite 176")||Mat==TEXT("Flight granite 200"));
        const bool bRoofLayer35 = !bSolid && ObjectName.EndsWith(TEXT("30 pavilions"));
        const bool bDoorGlass36=ObjectName.EndsWith(TEXT("Entry glass"));
        const bool bDoor36=bDoorGlass36 || ObjectName.EndsWith(TEXT("400 West 113th"));
        int PrevLayer36=0;
        int32 PreviousFinish47=0;
        TArray<uint8> Exposure36,Paint39;
        if(M.HasMember("paint39")&&(!FBase64::Decode(Field(M,"paint39"),Paint39)
          ||Paint39.Num()!=Positions.Num()*3))return false;
        if(M.HasMember("sky36"))
        {
            if(!FBase64::Decode(Field(M,"sky36"),Exposure36)||Exposure36.Num()!=Positions.Num()) return false;
            SurveyValues36+=Exposure36.Num();
        }
        FString Key;
        FProcMeshSection* Section = nullptr;
        for (unsigned J = 0; J < I.Size(); J += 3)
        {
            for (unsigned K = 0; K < 3; ++K)
                if (!I[J+K].IsInt() || !Positions.IsValidIndex(I[J+K].GetInt())) return false;
            const FVector A=Positions[I[J].GetInt()];
            FVector B=Positions[I[J+1].GetInt()], C=Positions[I[J+2].GetInt()];
            if(Remove52&&Remove52->Drop[J/3]){++West114.Hidden;continue;}
            if(Amsterdam52&&Grade38&&West114.Inside((A+B+C)/3.))continue;
            const bool Flip=Stringer && ReverseStringer46(A,B,C);
            if(Flip){Swap(B,C);++StringerCount46;}
            if(Grade38&&FSurveyRoads::Park38((A.X+B.X+C.X)/3.,(A.Y+B.Y+C.Y)/3.)){++Retired38;continue;}
            if(Broadway&&Grade38&&Avenue.Inside((A+B+C)/3.))continue;
            if(Broadway&&ObjectName==TEXT("City • Streets")&&Mat==TEXT("Hedge"))
            {
                const FVector Mid51=(A+B+C)/3.;
                if(Mid51.X> -54400.&&Mid51.X<14400.&&Mid51.Y> -14600.&&Mid51.Y< -13500.)continue;
            }
            if(Broadway&&ObjectName.StartsWith(TEXT("District • Blocks / "))&&Station48::ReplaceCorner50(A,B,C))
            {++Avenue.Facades;continue;}
            if(Broadway&&ObjectName.StartsWith(TEXT("District • Blocks / ")))
            {
                if(Station48::ReplaceBarnard51(A,B,C)){++NorthFaces;continue;}
                if(Station48::ReplaceWestBank51(A,B,C)){++SouthFaces;continue;}
            }
            const FVector Normal = ((C - A) ^ (B - A)).GetSafeNormal();
            if (Normal.IsNearlyZero()) continue;
            const int32 Finish47=FieldLayout.Classify((A+B+C)/3.,Normal);
            if(Hedge.Skip(ObjectName,Mat,(A+B+C)/3.))continue;
            if(Finish47<0)continue;
            if(Quarry.Material==FQuarry46::Jura && Normal.Z>.94)
            {
                PlazaBase46.Add(A);
                PlazaBase46.Add(B);
                PlazaBase46.Add(C);
            }
            if(Plaza45 && FMath::Abs(Normal.Z)>.94)
            {
                PlazaFinish45.Add(A);
                PlazaFinish45.Add(B);
                PlazaFinish45.Add(C);
            }
            if(Terrace45 && FMath::Abs(Normal.Y)>.999 &&
               FMath::Abs(FMath::Abs(A.Y)-2110.)<.1 && FMath::Abs(A.Y-B.Y)<.1 && FMath::Abs(A.Y-C.Y)<.1 &&
               FMath::Min3(A.X,B.X,C.X)>3999. && FMath::Max3(A.X,B.X,C.X)<5401. &&
               FMath::Max3(A.Z,B.Z,C.Z)-FMath::Min3(A.Z,B.Z,C.Z)>20.)
                ++Cheeks45[A.Y>0.?1:0];
            const FIntPoint T(FMath::FloorToInt(A.X / 12500), FMath::FloorToInt(A.Y / 12500));
            int Layer36=0;
            if(bDoor36)
            {
                if(StarVertex36(A)&&StarVertex36(B)&&StarVertex36(C))
                {
                    Layer36=1;
                    if(bDoorGlass36) ++Pane36; else ++Metal36;
                }
                else if(bDoorGlass36)
                {
                    const FVector Mid=(A+B+C)/3.-Spindle36;
                    const double Distance=Mid.Size2D();
                    if(Distance>110.5 && Distance<112. && FMath::Abs(Mid.Y)<73.8)
                    {
                        Layer36=2;
                        ++Gap36;
                    }
                }
            }
            if (!Section || Tile != T || PrevLayer36!=Layer36 || PreviousFinish47!=Finish47)
            {
                Tile = T;
                Key = FString::Printf(TEXT("%d_%d_%d_%s"), T.X, T.Y, int(bSolid), *Mat);
                if(Refinish)Key=FString::Printf(TEXT("46_%d_"),int(Quarry.Material))+Key;
                if(Butler.Active)Key=FString::Printf(TEXT("47Butler_%d_"),int(Butler.Mode))+Key;
                if(Finish47)Key=FString::Printf(TEXT("47_%d_"),Finish47)+Key;
                PreviousFinish47=Finish47;
                if(Layer36==1)Key=TEXT("36R_")+Key;
                if(Layer36==2)Key=TEXT("36H_")+Key;
                PrevLayer36=Layer36;
                Section = &Batches.FindOrAdd(Key);
                auto* Applied=Shader;
                if(Finish47==1)Applied=FieldLayout.Lawn;
                if(Finish47==2||Finish47==4)Applied=FieldLayout.Hex;
                if((Finish47==3||Finish47==5)&&Quarry.Stone)Applied=Quarry.Stone;
                BatchMaterials.Add(Key, Applied);
            }
            if (Section->ProcVertexBuffer.Num() >= 90000) Flush(Key, *Section);
            Section->bEnableCollision = bSolid || Finish47==1 || Finish47==2;
            FProcMeshVertex Vertex;
            const FVector U = (Normal ^ (FMath::Abs(Normal.Z) < .79 ? FVector::UpVector : FVector::ForwardVector)).GetSafeNormal();
            const FVector Down = Normal ^ U;
            if(Refinish)Quarry.Begin(A,B,C,Normal,U);
            if(Butler.Active)Butler.Begin(A,B,C,Normal,U);
            auto Corner=[](const FVector& P,int Axis)->double{return Axis==1?P.Y:P.X;};
            const int Axis=FMath::Abs(Normal.X)>FMath::Abs(Normal.Y)?1:2;
            const auto L=FMath::Min3(Corner(A,Axis),Corner(B,Axis),Corner(C,Axis));
            const auto BaseZ=FMath::Min3(A.Z,B.Z,C.Z);
            const auto W=FMath::Max3(Corner(A,Axis),Corner(B,Axis),Corner(C,Axis))-L;
            const auto H=FMath::Max3(A.Z,B.Z,C.Z)-BaseZ;
            const bool Pane=Residence&&W>30.&&H>44.&&H<490.&&W<495.&&FMath::Abs(Normal.Z)<.05;
            const auto Seed=FMath::Frac(FMath::Abs(FMath::Sin(FMath::RoundToDouble(L*.1)*4.53+FMath::RoundToDouble(BaseZ*.1)*.718+Axis*1.4)*963.155));
            if(Pane){if(Ordinary)++City39;else ++Windows39;}

            for (unsigned K=0; K<3; ++K)
            {
                const int32 Index=I[J+(Flip && K?3-K:K)].GetInt();
                const FVector& P=Positions[Index];
                Vertex.Normal = Style.bSculpture && (Normals[Index]|Normal) > .52 ? Normals[Index] : Normal;
                Vertex.Tangent = FProcMeshTangent(U, false);
                Vertex.UV0=FVector2D(P|U,P|Down)/Style.Tile;
                Vertex.UV1=Pane?FVector2D((Corner(P,Axis)-L)/W,(P.Z-BaseZ)/H):FVector2D::ZeroVector;
                Vertex.UV2=FVector2D(Seed,Mosaic?4:Pane?Axis:0);

                if (Style.bFoliage)
                {
                    const double Factor = FMath::Clamp(.77+.17*Vertex.Normal.Z+.055*FMath::Sin(P.Z*.021+P.Y*.0065),.45,1.);
                    Vertex.Color = FColor(uint8(255*Factor),uint8(248*Factor),uint8(235*Factor));
                }
                else if (Style.bWeathered && FMath::Abs(Normal.Z) < .35)
                {
                    const float D=FMath::Min(FMath::Abs(P.Z),FMath::Abs(P.Z-600));
                    const uint8 VShade=uint8(254.-38.*FMath::Max(0.f,1.f-D/175.f));
                    Vertex.Color=FColor(VShade,VShade,VShade);
                }
                else Vertex.Color=FColor::White;
                if(!Exposure36.IsEmpty() && !Style.bGlass && !Style.bFoliage && Layer36!=1)
                {
                    const double Open=Exposure36[Index]/63.;
                    const double Factor=.74+.26*FMath::Sqrt(Open);
                    Vertex.Color=FColor(uint8(255.*Factor),uint8(254.*Factor),uint8(252.*Factor));
                }
                if(Paint39.Num()){
                    const int32 Start39=3*Index;
                    const FColor Tint39(Paint39[Start39],Paint39[Start39+1],Paint39[Start39+2],255);
                    Vertex.Color=FLinearColor::FromSRGBColor(Tint39).ToFColor(false);
                }
                Vertex.Position = Layer36==1?P-Spindle36:P;
                Garden.Vertex(Vertex,Index);
                if(Refinish)Quarry.Paint(Vertex);
                if(Butler.Active)Butler.Vertex(Vertex);
                if(Finish47)FieldLayout.Vertex(Finish47,Vertex);
                Section->SectionLocalBox += Vertex.Position;
                Section->ProcIndexBuffer.Add(Section->ProcVertexBuffer.Add(Vertex));
            }
            if(Cut48)SubwayCuts.Clip(*Section);
            if ((!bSolid && M.HasMember("back39")) || (Butler.Active && Butler.Mode==FButler47::Overlight) ||
                (bRoofLayer35 && A.Z>2400 && B.Z>2400 && C.Z>2400) ||
                (!bSolid && !Style.bGlass && Layer36==0 &&
                    (ObjectName.EndsWith(TEXT("400 West 113th")) || ObjectName.EndsWith(TEXT("Crossing and north transept"))
                    || ObjectName.EndsWith(TEXT("Amsterdam")) || ObjectName.EndsWith(TEXT("Morningside")))))
            {
                const int32 LastCorner = Section->ProcVertexBuffer.Num()-1;
                for (int32 Q = 0; Q < 3; ++Q)
                {
                    FProcMeshVertex Reverse = Section->ProcVertexBuffer[LastCorner-Q];
                    Reverse.Normal *= -1.;
                    Reverse.Tangent = FProcMeshTangent(U,true);
                    Section->ProcIndexBuffer.Add(Section->ProcVertexBuffer.Add(Reverse));
                }
                ++Triangles;
            }
            ++Triangles;
            if (bSolid) ++SolidTriangles;
        }
    }
    if(Broadway&&Doc.HasMember("district")&&Doc["district"].HasMember("trees"))
    {
        Rail.StaticOffset=-Station48::Origin;
        Station48::Mall50(Rail,District,Garden,Doc["district"],MallSeats50);
        if(Write52)Rail.Batch52=1;
        if(Amsterdam52)Station48::Trees52(Rail,District,Garden);
        Rail.Batch52=-1;
        Station48::Students51::Gate(Rail,District,Garden);
        Station48::Furniture50(Rail,District);
        Rail.Flush();
        Rail.StaticOffset=FVector::ZeroVector;
    }
    Garden.Finish();
    FieldLayout.Finish();
    if(FieldSeats47.Num()==8)
        for(auto& Place:Places)
            if(Place.Name==TEXT("South Field"))Place.Feet.Z+=4.2;
    Dial.Finish();
    Turf.Finish();
    Hedge.Finish();
    Butler.Finish(Glass39,Strength39);
    UE_LOG(LogTemp,Display,TEXT("Plaza46 inward stringer faces=%d"),StringerCount46);
    Door.Finish(Materials);
    Quarry.Inscription(Site,Materials.FindRef(TEXT("Columbia_Bronze")).Shader,PlazaBase46);
    // Older stair exports removed both inside faces of the raised terraces.
    // Rejoin the existing edges from the source mesh, only on missing sides.
    if(HasGranite45&&Materials.Contains(TEXT("CutStone")))
    {
        const auto Surface=Materials.FindRef(TEXT("CutStone"));
        constexpr double X[]={4000.,4400.,4800.,5050.,5400.};
        constexpr double Z[]={686.,677.,635.2,635.2,600.};
        const FString Name45=TEXT("Terrace returns");
        auto* ReturnShader=Surface.Shader;
        Quarry.Select(TEXT("Ground • Terraces"),TEXT("CutStone"),true,ReturnShader);
        BatchMaterials.Add(Name45,ReturnShader);
        FProcMeshSection Returns;
        Returns.bEnableCollision=true;
        for(int Side=0;Side<2;++Side)
        {
            if(Cheeks45[Side])continue;
            const double Sign=Side?1.:-1.;
            for(int K=0;K<4;++K)
            {
                const int FirstVertex=Returns.ProcVertexBuffer.Num();
                for(int J=0;J<4;++J)
                {
                    const int I=K+int(J>1);
                    FProcMeshVertex V;
                    V.Position=FVector(X[I],Sign*2110.,Z[I]-(J==0||J==3?404.:0.));
                    V.Normal=FVector(0.,-Sign,0.);
                    V.Tangent=FProcMeshTangent(FVector::XAxisVector,false);
                    V.UV0=FVector2D(V.Position.X,Sign*V.Position.Z)/Surface.Tile;
                    V.Color=FColor::White;
                    if(Quarry.Material==FQuarry46::Wall)
                    {
                        Quarry.Begin(V.Position,V.Position,V.Position,V.Normal,FVector::XAxisVector);
                        Quarry.Paint(V);
                    }
                    Returns.SectionLocalBox+=V.Position;
                    Returns.ProcVertexBuffer.Add(V);
                }
                for(int J:{0,1,2,0,2,3})Returns.ProcIndexBuffer.Add(FirstVertex+(Side?J:3-J));
                Triangles+=2;
                SolidTriangles+=2;
            }
        }
        UE_LOG(LogTemp,Display,TEXT("Terraces45 source sides=%d,%d restored triangles=%d plaza finish=%d"),
            Cheeks45[0],Cheeks45[1],Returns.ProcIndexBuffer.Num()/3,PlazaFinish45.Num()/3);
        Flush(Name45,Returns);
    }
    for (auto& Pair : Batches) Flush(Pair.Key, Pair.Value);
    if(Subway)
    {
        Rail48=MakeShared<Station48::FTransit>();
        if(Broadway)
        {
            Avenue.Make(Site,SubwayCuts);
            Rail.StaticOffset=-Station48::Origin;
            Station48::Corners50(Rail,District,Materials.FindRef(TEXT("Glass1")).Shader);
            Rail.Flush();
            auto* ViewGlass=Materials.FindRef(TEXT("Glass1")).Shader;
            Station48::Students51::Hall(Rail,District,ViewGlass);
            Station48::Barnard51(Rail,District,ViewGlass);
            Rail.Flush();
            Station48::WestBank51(Rail,District,ViewGlass);
            Rail.Flush();
            UE_LOG(LogTemp,Display,TEXT("College51 removed north=%d south=%d"),NorthFaces,SouthFaces);
            if(Amsterdam52)
            {
                if(West114.Hidden!=West114.Target)return false;
                West114.Street.Make(Site,SubwayCuts,TEXT("Amsterdam52"));
                const int Count52=Rail.Triangles;
                if(Write52)Rail.Batch52=2;
                Station48::Babcock52::Build(Rail,District);
                if(Write52)Rail.Batch52=3;
                Station48::South52(Rail,District);
                Rail.Batch52=-1;
                Rail.Flush();
                UE_LOG(LogTemp,Display,TEXT("Hospital52 retired=%d faces=%d grade144=%.1f"),
                    West114.Hidden,Rail.Triangles-Count52,District.Height(-16500,14400));
            }
            Station48::Signals50(Rail,District,this,Rail48->SignalFaces);
            Station48::Signals51(Rail,District,this,Rail48->SignalFaces51);
            if(Write52)Rail.Batch52=4;
            if(Amsterdam52)Station48::Signals52(Rail,District,this,Rail48->SignalFaces52);
            Rail.Batch52=-1;
            Rail.SaveStreet52();
            if(Places.IsValidIndex(6)&&Places[6].Name==TEXT("Broadway"))
            {
                Places[6].Feet=FVector(4450.,-12260.,District.Height(4450.,-12260.)+9.);
                Places[6].Yaw=-90.;
            }
            Rail.Flush();
            Rail.StaticOffset=FVector::ZeroVector;
        }
        Rail48->Build(Rail,SubwayCuts);
        Metro48=Places.Num();
        FDestination& D=Places.AddDefaulted_GetRef();
        D.Name=TEXT("116 St - Columbia University   /   1");
        D.Feet=Station48::Origin+Station48::Gates[0].Lip+FVector(-620.,45.,0.);
        D.Feet.Z=District.Height(D.Feet.X,D.Feet.Y);
        D.Yaw=-4.;
        Metro49=Places.Num();
        FDestination& Direct=Places.AddDefaulted_GetRef();
        Direct.Name=TEXT("Cathedral Parkway - 110 St   /   1");
        Direct.Feet=Station48::Origin+Station48::Gates[6].Lip+FVector(355.,42.,0.);
        Direct.Feet.Z=District.Height(Direct.Feet.X,Direct.Feet.Y);Direct.Yaw=-173.;
        if(FParse::Param(FCommandLine::Get(),TEXT("SouthEast49")))
        {
            Direct.Feet=Station48::Origin+Station48::Gates[7].Lip+FVector(-355.,42.,0.);
            Direct.Feet.Z=District.Height(Direct.Feet.X,Direct.Feet.Y);Direct.Yaw=-7.;
        }
    }
    if(Amsterdam52)
    {
        Hospital52=Places.Num();
        auto& Entry=Places.AddDefaulted_GetRef();
        Entry.Name=TEXT("Mount Sinai Morningside   /   W 114 St");
        Entry.Feet={-15320.,14555.,District.Height(-15320.,14555.)+10.};
        Entry.Yaw=147.;
    }
    if(!Glen38())return false;
    if (District.Enabled() && (!Doc.HasMember("district") ||
        !AddDistrictDetails(Site,Doc["district"],District,Materials,this,Broadway,Amsterdam52))) return false;
    UE_LOG(LogTemp,Display,TEXT("113th geometry %d hardware triangles, %d glass triangles, %d hidden arc triangles, %d baked samples"),
        Metal36,Pane36,Gap36,SurveyValues36);
    CaptureReflections(Site, Windows);
    CaptureReflections(Site, StreetWindows,1);
    CaptureReflections(Site, ArchWindows,2);
    UE_LOG(LogTemp, Display, TEXT("Campus: %d meshes, %d triangles (%d solid), %d render chunks, %d buildings, %d destinations, %d landmarks in %.2fs"),
        int32(Doc["meshes"].Size()), Triangles, SolidTriangles, Chunks, Buildings.Num(), Places.Num(), Landmarks.Num(),
        FPlatformTime::Seconds() - StartTime);
    return Triangles > 0;
}

void ACampusGameMode::ValidateScene()
{
    if(FParse::Param(FCommandLine::Get(),TEXT("CampusTest"))){
        int32 Choir=0,Wall=0,Floor=0,Room=0;
        for(double Y : {-354.,-347.,-339.,-329.,-319.,-311.,-304.}){
            FHitResult Hit;
            if(GetWorld()->LineTraceSingleByChannel(Hit,ToWorld(347.,Y,4.),ToWorld(291.,Y,4.),ECC_Visibility)){
                ++Choir;
                UE_LOG(LogTemp,Display,TEXT("Close39 east wall y=%.1f x=%.3f"),Y,Hit.ImpactPoint.Y*.01);
            }
        }
        for(double Y : {-236.,-228.,-220.,-197.,-190.,-183.}){
            FHitResult Hit;
            if(GetWorld()->LineTraceSingleByChannel(Hit,ToWorld(313.,Y,4.),ToWorld(300.,Y,4.),ECC_Visibility))++Wall;
        }
        for(double X:{309.,310.,311.,312.,313.,314.,315.,316.,317.,318.}){
            FHitResult Hit;
            if(GetWorld()->LineTraceSingleByChannel(Hit,ToWorld(X,-208.72,-1.),ToWorld(X,-208.72,-5.),ECC_Visibility)){
                ++Floor;
                // Seat the capsule against the highest tread under the foot,
                // within CharacterMovement's 43 cm step. A center ray may land
                // below a neighbouring nosing on the 30 Morningside stairs.
                const auto Body=FCollisionShape::MakeCapsule(30,86);
                const auto Foot=Hit.ImpactPoint;
                FHitResult Seat;
                bool Found=GetWorld()->SweepSingleByChannel(Seat,Foot+FVector(0,0,133),Foot+FVector(0,0,80),
                    FQuat::Identity,ECC_Visibility,Body);
                double Rise=Found?Seat.Location.Z-86.-Foot.Z:100.;
                if(Found&&Rise<43.&&Rise> -2.&& !GetWorld()->OverlapBlockingTestByChannel(
                    Seat.Location+FVector(0,0,3),FQuat::Identity,ECC_Visibility,Body))++Room;
                UE_LOG(LogTemp,Display,TEXT("Close39 foot x=%.1f z=%.3f stepCm=%.3f"),X,Foot.Z*.01,Rise);
            }
        }
        UE_LOG(LogTemp,Display,TEXT("Close39 collision choir=%d/7 wings=%d/6 walk=%d/10 clear=%d/10"),Choir,Wall,Floor,Room);
    }
    int32 Supported = 0, Clear = 0;
    for (int32 I = 0; I < Places.Num(); ++I)
    {
        const auto& P = Places[I];
        FHitResult Hit;
        const FVector Up(0, 0, 1);
        const bool bFloor = GetWorld()->LineTraceSingleByChannel(Hit, P.Feet + Up * 38, P.Feet - Up * 65, ECC_Visibility);
        const bool bRoom = !GetWorld()->OverlapBlockingTestByChannel(P.Feet + Up * 93, FQuat::Identity,
            ECC_Visibility, FCollisionShape::MakeCapsule(30, 87));
        if (bFloor) ++Supported;
        if (bRoom) ++Clear;
        if (!bFloor || !bRoom) UE_LOG(LogTemp, Warning, TEXT("Campus check %d [%s] floor=%d clear=%d"),
            I, *P.Name, int(bFloor), int(bRoom));
    }
    UE_LOG(LogTemp, Display, TEXT("Campus check: %d destinations; %d supported, %d clear."), Places.Num(), Supported, Clear);
}

// Static import. One indexed PMC per material and tile. The original road
// deck remains authoritative west of the park cut. Units here are UE cm.
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTargetCube.h"
#include "Components/SceneCaptureComponentCube.h"
#include "TimerManager.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"

bool ACampusGameMode::Glen38()
{
    FString Dir;
    if(!FParse::Value(FCommandLine::Get(),TEXT("Forest38="),Dir)) return false;
    TArray<uint8> Input;
    if(!FFileHelper::LoadFileToArray(Input,*(Dir/TEXT("forest.dat")))||Input.Num()<12000000) return false;
    const uint8* Ptr=Input.GetData();
    const uint8* End38=Ptr+Input.Num();
    auto Int38=[&](){uint32 Value=0;FMemory::Memcpy(&Value,Ptr,4);Ptr+=4;return Value;};
    if(Int38()!=0x384e4c47) return false;
    const uint32 Sections38=Int38();
    if(Sections38>5000)return false;
    constexpr int32 W=906,H=3150;
    UTexture2D* Map38=nullptr;
    if(FApp::CanEverRender()){
        Map38=UTexture2D::CreateTransient(W,H,PF_R8G8B8A8);
        if(!Map38)return false;
        auto& Bulk=Map38->GetPlatformData()->Mips[0].BulkData;
        FMemory::Memcpy(Bulk.Lock(LOCK_READ_WRITE),Ptr,W*H*4);Bulk.Unlock();
        Map38->SRGB=true;Map38->NeverStream=true;
        Map38->Filter=TF_Bilinear;
        Map38->AddressX=TA_Clamp;Map38->AddressY=TA_Clamp;Map38->UpdateResource();
    }
    Ptr+=W*H*4;
    District.Heights38.SetNumUninitialized(303*1051);
    FMemory::Memcpy(District.Heights38.GetData(),Ptr,District.Heights38.Num()*4);
    Ptr+=District.Heights38.Num()*4;
    const uint32 Nodes=Int38(),Stops=Int38();
    if(Nodes<2||Nodes>2000||(Stops!=15&&Stops!=19))return false;
    for(uint32 I=0;I<Nodes;I++){
        float P[3];FMemory::Memcpy(P,Ptr,12);Ptr+=12;
        District.Route38.Add(ToWorld(P[0],P[1],P[2]));
    }
    for(uint32 I=0;I<Stops;I++){
        float P[5];FMemory::Memcpy(P,Ptr,20);Ptr+=20;
        District.Stops38.Add(ToWorld(P[0],P[1],P[2]));
        District.Look38.Add(ToWorld(P[3],P[4],P[2]));
    }
    UMaterialInstanceDynamic* Ocean38=nullptr;
    TMap<uint64,UMaterialInstanceDynamic*> Tints;
    int32 Count38=0,Solid38=0,Nv38=0;
    for(uint32 Q=0;Q<Sections38;Q++){
        if(End38-Ptr<20)return false;
        const uint32 Kind=Int38(),Flags=Int38(),Rgb=Int38(),N=Int38(),Ni=Int38();
        if(Kind>12||N>1200000||Ni>5000000||Ni%3||End38-Ptr<44*N+4*Ni)return false;
        const bool Solid=(Flags&1)!=0,Hide=(Flags&2)!=0;
        const uint64 Key=Kind*0x100000000ULL+Rgb;
        UMaterialInstanceDynamic*& Shader=Tints.FindOrAdd(Key);
        if(!Shader){
            if(Kind<=2||Kind==4||Kind==7||Kind==12){
                const TCHAR* Assets[]={TEXT("/Game/Glen38/M_Glen.M_Glen"),TEXT("/Game/Dusk39/M_Reservoir.M_Reservoir"),TEXT("/Game/Dusk39/M_Torrent.M_Torrent"),nullptr,TEXT("/Game/Glen38/M_Outcrop.M_Outcrop"),nullptr,nullptr,TEXT("/Game/Glen38/M_Frond.M_Frond"),nullptr,nullptr,nullptr,nullptr,TEXT("/Game/Dusk39/M_Spray.M_Spray")};
                auto* Material=LoadObject<UMaterialInterface>(nullptr,Assets[Kind]);
                if(!Material)return false;
                Shader=UMaterialInstanceDynamic::Create(Material,Site);
                if(!Kind&&Map38)Shader->SetTextureParameterValue(TEXT("CoverMap"),Map38);
                if(Kind==1) Ocean38=Shader;
                if(Kind==2||Kind==12)Flow39.Add(Shader);
                if(Kind==7)Shader->SetVectorParameterValue(TEXT("Tint"), FLinearColor::FromSRGBColor(FColor(uint8(Rgb),uint8(Rgb>>8),uint8(Rgb>>16))));
            }else{
                const TCHAR* Labels[]={TEXT(""),TEXT(""),TEXT(""),TEXT("Rock"),TEXT("Schist"),TEXT("Iron"),TEXT("Bark"),TEXT("Leaf"),
                    TEXT("Ink"),TEXT("Lamp"),TEXT("Oak"),TEXT("Ink")};
                const auto Style=FCampusSurface::Create(Site,Labels[Kind],FColor(uint8(Rgb),uint8(Rgb>>8),uint8(Rgb>>16)),true);
                Shader=Style.Shader;
                if(Kind==9)Bulbs39.Add(Shader);
                if(Kind==3){
                    Shader->SetScalarParameterValue(TEXT("Roughness"),1.22f);
                    Shader->SetScalarParameterValue(TEXT("Specular"),.23f);
                    Shader->SetVectorParameterValue(TEXT("Strength"),FLinearColor(.19,.19,1.,1.));
                }

            }
        }
        FProcMeshSection S;S.bEnableCollision=Solid;
        S.ProcVertexBuffer.SetNumUninitialized(N);
        for(uint32 J=0;J<N;++J){
            float V[11];FMemory::Memcpy(V,Ptr,44);Ptr+=44;
            auto& It=S.ProcVertexBuffer[J];
            It.Position=ToWorld(V[0],V[1],V[2]);
            It.Normal=FVector(V[4],V[3],V[5]).GetSafeNormal(UE_DOUBLE_SMALL_NUMBER,FVector::UpVector);
            const auto Cross=FMath::Abs(It.Normal.Z)<.72?FVector::UpVector:FVector::ForwardVector;
            It.Tangent=FProcMeshTangent((It.Normal^Cross).GetSafeNormal(),false);
            It.UV0={V[6],V[7]};It.UV1={V[8],V[9]};
            It.UV2=Kind==12?FVector2D(V[3],0):FVector2D::ZeroVector;It.UV3=FVector2D::ZeroVector;
            uint32 C=uint32(V[10]);
            It.Color=FColor(uint8(C),uint8(C>>8),uint8(C>>16));
            S.SectionLocalBox+=It.Position;
        }
        S.ProcIndexBuffer.SetNumUninitialized(Ni);
        if(Kind==9){
            FVector Center=FVector::ZeroVector;int32 Ct=0;
            for(const auto& It:S.ProcVertexBuffer){
                if(Ct&&FVector::DistSquared(Center/Ct,It.Position)>10000.){
                    Register39(Center/Ct,3);Center=FVector::ZeroVector;Ct=0;
                }
                Center+=It.Position;Ct++;
            }
            if(Ct)Register39(Center/Ct,3);
        }

        FMemory::Memcpy(S.ProcIndexBuffer.GetData(),Ptr,4*Ni);Ptr+=4*Ni;
        for(uint32 J:S.ProcIndexBuffer)if(J>=N)return false;
        auto* Part=NewObject<UProceduralMeshComponent>(Site);
        Part->SetMobility(EComponentMobility::Static);
        Part->SetupAttachment(Site->GetRootComponent());
        Part->SetCanEverAffectNavigation(false);
        Part->bUseComplexAsSimpleCollision=true;Part->bUseAsyncCooking=false;
        Part->SetCollisionProfileName(Solid?TEXT("BlockAll"):TEXT("NoCollision"));
        if(Hide){Part->SetHiddenInGame(true);Part->SetCollisionResponseToChannel(ECC_Camera,ECR_Ignore);}
        if(Hide||Kind==1||Kind==2||Kind==8||Kind==12)Part->SetCastShadow(false);
        if(Kind==12){Part->SetBoundsScale(2.2f);Part->SetTranslucentSortPriority(4);}
        if(Kind==2)Part->SetTranslucentSortPriority(3);
        if(Kind==8&&!Solid)Part->SetCullDistance(14800.);
        Part->SetMaterial(0,Shader);Part->SetProcMeshSection(0,S);
        Part->RegisterComponent();
        if(Kind==1||Kind==2)Water38.Add(Part);
        if(Kind==1||Kind==0)Bed38.Add(Part);
        Nv38+=N;Count38+=Ni/3;if(Solid) Solid38+=Ni/3;
    }
    if(Ptr!=End38||!Ocean38)return false;
    if(FApp::CanEverRender()){
        WaterMID38=Ocean38;
        auto* Surface=NewObject<UTextureRenderTarget2D>(Site);
        Surface->RenderTargetFormat=RTF_RGBA16f;
        Surface->bAutoGenerateMips=false;
        Surface->InitAutoFormat(896,896);
        Surface->UpdateResourceImmediate(true);
        Reflection38=NewObject<USceneCaptureComponent2D>(Site);
        Reflection38->bCaptureEveryFrame=false;
        Reflection38->bCaptureOnMovement=false;
        Reflection38->bAlwaysPersistRenderingState=true;
        Reflection38->CaptureSource=SCS_SceneColorHDR;
        Reflection38->TextureTarget=Surface;
        Reflection38->FOVAngle=102.;
        Reflection38->MaxViewDistanceOverride=30000.;
        for(auto* Part:Bed38)Reflection38->HideComponent(Part);
        Reflection38->RegisterComponent();
        Ocean38->SetTextureParameterValue(TEXT("River"),Surface);
        auto* Cube=NewObject<UTextureRenderTargetCube>(Site);
        Cube->bHDR=true;Cube->InitAutoFormat(768);Cube->UpdateResourceImmediate(true);
        auto* Eye=NewObject<USceneCaptureComponentCube>(Site);Eye->bCaptureEveryFrame=false;
        Eye->bCaptureOnMovement=false;Eye->CaptureSource=SCS_SceneColorHDR;Eye->TextureTarget=Cube;
        Eye->SetWorldLocation(ToWorld(443.4,-208.3,-30.69));
        for(auto* Part:Water38)Eye->HideComponent(Part);
        Eye->RegisterComponent();
        FTimerHandle Timer;
        GetWorld()->GetTimerManager().SetTimer(Timer,FTimerDelegate::CreateWeakLambda(Eye,[Eye,Ocean38](){
            Eye->CaptureScene();Ocean38->SetTextureParameterValue(TEXT("Environment"),Eye->TextureTarget);
            UE_LOG(LogTemp,Display,TEXT("Glen38 environment 768"));
        }),1.17f,false);
    }
    UE_LOG(LogTemp,Display,TEXT("Glen38 mesh=%u vertices=%d triangles=%d collision=%d heights=%d retired=%d"),
        Sections38,Nv38,Count38,Solid38,District.Heights38.Num(),Retired38);
    return true;
}

void ACampusGameMode::Mirror38(const FMinimalViewInfo& Shot)
{
    if(!Reflection38||FVector::DistSquared(Shot.Location,FVector(-21800.,44400.,-3070.))>7600.*7600.)return;
    FVector E=Shot.Location;E.Z= -6304.2-E.Z;
    if(E.Z>=-3150.)return;
    const FRotator Aim(-Shot.Rotation.Pitch,Shot.Rotation.Yaw,0.);
    const double Now=GetWorld()->GetTimeSeconds();
    if(Now-RenderStamp38<.038 && FVector::DistSquared(LastEye38,E)<4.&&LastAim38.Equals(Aim,.13))return;
    LastEye38=E;LastAim38=Aim;RenderStamp38=Now;
    const double Focal=1./FMath::Tan(FMath::DegreesToRadians(.5*Reflection38->FOVAngle));
    auto Set=[&](const TCHAR* Name,const FVector& V){
        WaterMID38->SetVectorParameterValue(Name,FLinearColor(V.X,V.Y,V.Z,1.));
    };
    Set(TEXT("Eye38"),E*.01);
    Set(TEXT("Forward38"),Aim.Vector());
    Set(TEXT("Right38"),Aim.RotateVector(FVector::RightVector)*Focal);
    Set(TEXT("Up38"),Aim.RotateVector(FVector::UpVector)*Focal);
    Reflection38->SetWorldLocationAndRotation(E,Aim);
    Reflection38->CaptureScene();
}
