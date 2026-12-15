#include "Campus.h"

#include "CollisionQueryParams.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "ProceduralMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
// Horizontal octagons form the sill, waist, window belt and roof. Sloping
// the upper contour leaves room for the hood and trunk below the glass.
struct FCarRing
{
    double Back, Front, Half, Z, Bevel;
    FVector Point(int I) const
    {
        const FVector Points[] = {{Front,Bevel-Half,Z},{Front,Half-Bevel,Z},
            {Front-Bevel,Half,Z},{Back+Bevel,Half,Z},{Back,Half-Bevel,Z},
            {Back,Bevel-Half,Z},{Back+Bevel,-Half,Z},{Front-Bevel,-Half,Z}};
        return Points[I%8];
    }
};

void Shell(AActor* Owner, UMaterialInterface* Paint, FColor Color, const TArray<FCarRing>& Rings)
{
    auto* Part = NewObject<UProceduralMeshComponent>(Owner);
    Part->SetupAttachment(Owner->GetRootComponent());
    Part->SetCollisionProfileName(TEXT("NoCollision"));
    Part->SetCanEverAffectNavigation(false);
    FProcMeshSection S;
    auto Triangle = [&](FVector A, FVector B, FVector C)
    {
        FProcMeshVertex V;
        V.Normal = ((C-A)^(B-A)).GetSafeNormal();
        V.Tangent = FProcMeshTangent((C-A).GetSafeNormal(),false);
        for (const FVector& P : {A,B,C})
        {
            V.Position = P;
            S.SectionLocalBox += P;
            S.ProcIndexBuffer.Add(S.ProcVertexBuffer.Add(V));
        }
    };
    for (int J=1; J<Rings.Num(); ++J)
    {
        const auto& L = Rings[J-1];
        const auto& H = Rings[J];
        for (int I=0; I<8; ++I)
        {
            Triangle(L.Point(I),H.Point(I),H.Point(I+1));
            Triangle(L.Point(I),H.Point(I+1),L.Point(I+1));
        }
    }
    for (int I=1; I<7; ++I)
    {
        Triangle(Rings[0].Point(0),Rings[0].Point(I),Rings[0].Point(I+1));
        Triangle(Rings.Last().Point(0),Rings.Last().Point(I+1),Rings.Last().Point(I));
    }
    auto* Mat = UMaterialInstanceDynamic::Create(Paint,Owner);
    Mat->SetVectorParameterValue(TEXT("Color"), FLinearColor::FromSRGBColor(Color));
    Part->SetProcMeshSection(0,S);
    Part->SetMaterial(0,Mat);
    Part->RegisterComponent();
}
// Two continuous loops around the main quadrangle. World +X is uptown,
// +Y is cross-town. Vehicles are decorative; they don't shove pedestrians.
FTransform StreetLoop(bool Outer, double Distance)
{
    const double North = Outer ? 31900. : 31500.;
    const double South = Outer ? -17000. : -16600.;
    const double East = Outer ? 13600. : 13000.;
    const double West = Outer ? -15000. : -13200.;
    const double Radius = 630;
    const FVector Corners[] = {{North,East,0},{North,West,0},{South,West,0},{South,East,0}};
    double Length = 2 * (North - South + East - West) + (2 * UE_DOUBLE_PI - 8.) * Radius;
    double T = FMath::Fmod(Distance, Length);
    if (!Outer) T = Length - T;
    for (int32 I = 0; I < 4; ++I)
    {
        const FVector C = Corners[I], D = Corners[(I+1)%4], E = Corners[(I+2)%4];
        const FVector Along = (D-C).GetSafeNormal();
        const FVector Next = (E-D).GetSafeNormal();
        const double Straight = (D-C).Size() - 2 * Radius;
        if (T <= Straight)
            return FTransform((Along * (Outer ? 1. : -1.)).Rotation(), C + (Radius + T) * Along);
        T -= Straight;
        if (T <= UE_DOUBLE_PI * Radius / 2. || I == 3)
        {
            const double A = T / Radius;
            const FVector Pivot = D - Along * Radius + Next * Radius;
            const FVector Pos = Pivot + Radius * (Along * FMath::Sin(A) - Next * FMath::Cos(A));
            const FVector Dir = Along * FMath::Cos(A) + Next * FMath::Sin(A);
            return FTransform((Dir * (Outer ? 1. : -1.)).Rotation(), Pos);
        }
        T -= UE_DOUBLE_PI * Radius / 2.;
    }
    return FTransform::Identity;
}

// Reuse the four web circuits with a separate tangent radius at each junction.
// (north,east,radius) in cm, ordered in the direction of travel.
struct FDistrictCircuit
{
    FVector Bend[4];
    int32 Count;
    int32 Start;
    double Length() const
    {
        double Sum=0;
        for (int32 J=0;J<4;++J)
            Sum+=FVector::Dist2D(Bend[J],Bend[(J+1)%4])+(UE_DOUBLE_PI*.5-2.)*Bend[J].Z;
        return Sum;
    }
    FTransform At(double D,const FSurveyRoads& Roads) const
    {
        double T=FMath::Fmod(D,Length());
        for (int32 J=0;J<4;++J)
        {
            const auto& A=Bend[J]; const auto& B=Bend[(J+1)%4]; const auto& C=Bend[(J+2)%4];
            const FVector Along=(B-A).GetSafeNormal2D(), Next=(C-B).GetSafeNormal2D();
            const double Line=FVector::Dist2D(A,B)-A.Z-B.Z;
            if (T<=Line) return Roads.Pose(A+Along*(A.Z+T),Along.Rotation().Yaw);
            T-=Line;
            const double Arc=B.Z*UE_DOUBLE_PI*.5;
            if (T<=Arc || J==3)
            {
                const double Angle=T/B.Z;
                const FVector Center=B+(Next-Along)*B.Z;
                const FVector P=Center+B.Z*(Along*FMath::Sin(Angle)-Next*FMath::Cos(Angle));
                const FVector Dir=Along*FMath::Cos(Angle)+Next*FMath::Sin(Angle);
                return Roads.Pose(P,Dir.Rotation().Yaw);
            }
            T-=Arc;
        }
        return FTransform::Identity;
    }
};
const FDistrictCircuit Circuits[]={
    {{{-24800,-13450,800},{31400,-13450,900},{31400,12680,700},{-24800,12680,750}},17,20700},
    {{{-16800,13905,900},{31950,13905,1000},{31950,-14735,1000},{-16800,-14735,850}},16,5900},
    {{{32400,-13450,700},{47900,-13450,800},{47900,12680,750},{32400,12680,590}},7,3900},
    {{{-40800,-13450,800},{-32800,-13450,800},{-32800,12680,800},{-40800,12680,800}},6,1600}
};

bool InStreet(const FVector& P)
{
    const double Cross = P.X * .01, Ave = P.Y * .01;
    if (Cross < -175.5 || Cross > 324.5 || Ave < -157 || Ave > 140) return false;
    return FMath::Abs(Cross - 317) <= 7.5 || FMath::Abs(Cross + 168) <= 7.5 ||
           FMath::Abs(Ave - 133) <= 7.0 || FMath::Abs(Ave + 132) <= 6.9 || FMath::Abs(Ave + 150) <= 6.9;
}
}


#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Misc/FileHelper.h"
#include "Misc/CommandLine.h"
#include "Serialization/MemoryReader.h"
#include "Traffic50.inl"
static_assert([]() constexpr
{
    bool Decision=false;
    return !FBroadway50::MustStop(28.2,310.,810.,Decision)
        && !FBroadway50::MustStop(30.9,32.,0.,Decision)
        && FBroadway50::MustStop(31.,32.,0.,Decision)
        && FBroadway50::MustStop(48.,0.,0.,Decision)
        && !FBroadway50::MustStop(48.,-.1,160.,Decision)
        && !FBroadway50::MustStop(0.,0.,0.,Decision);
}(), "Amber blocked by a queue must not allow entry on red");

// Each of the four shared meshes has its own paint, glass, rough and bright
// sections plus four wheels. No runtime dependency on Three or the live site.
void AVisitor::Fleet36()
{
    FString Path36;
    TArray<uint8> Bytes;
    if(!FParse::Value(FCommandLine::Get(),TEXT("Driver37="),Path36) ||
        !FFileHelper::LoadFileToArray(Bytes,*(Path36/TEXT("fleet.dat"))))return;
    FMemoryReader Input(Bytes);
    uint32 Signature=0,Types=0,Count36=0;
    Input<<Signature<<Types<<Count36;
    if(Signature!=0x33313146 || Types!=4 || Count36!=18)return;
    struct FSpace36 { float X,Y,Angle; uint32 Kind,Hue; };
    TArray<FSpace36> Spaces;Spaces.SetNum(Count36);
    for(auto& S: Spaces)
    {
        Input<<S.X<<S.Y<<S.Angle<<S.Kind<<S.Hue;
        if(Input.IsError()||S.Kind>=4)return;
    }
    struct FSection36
    {
        FVector Origin;
        TArray<FVector> V,N;
        TArray<int32> Id;
        TArray<FColor> C;
        TArray<FProcMeshTangent> T;
    };
    TArray<FSection36> Geo36;
    Geo36.SetNum(56);
    for(int32 Body=0;Body<4;Body++)
    {
        int32 Parts=0;Input<<Parts;if(Parts!=14)return;
        for(int32 Part=0;Part<14;Part++)
        {
            uint32 Layer=0,Nv=0,Ni=0;
            float X=0,Y=0,Z=0;
            Input<<Layer<<Nv<<Ni<<X<<Y<<Z;
            if(Layer>=14 || !Nv || Nv>200000 || !Ni || Ni>700000 || Ni%3 ||
                Input.Tell()+36*Nv+4*Ni>Input.TotalSize())return;
            auto& A=Geo36[Body*14+Layer];
            if(A.V.Num())return;
            A.Origin=FVector(X,Y,Z);
            A.V.Reserve(Nv);A.N.Reserve(Nv);A.C.Reserve(Nv);A.T.Reserve(Nv);
            for(uint32 I=0;I<Nv;++I)
            {
                float F[9];Input.Serialize(F,36);
                A.V.Emplace(F[0],F[1],F[2]);
                auto Normal=FVector(F[3],F[4],F[5]).GetSafeNormal();
                if(Normal.IsNearlyZero())Normal=FVector::UpVector;
                A.N.Add(Normal);
                A.C.Add(FLinearColor(F[6],F[7],F[8]).ToFColor(false));
                FVector Tangent,Bitangent;
                Normal.FindBestAxisVectors(Tangent,Bitangent);
                A.T.Emplace(Tangent,false);
            }
            A.Id.SetNumUninitialized(Ni);
            Input.Serialize(A.Id.GetData(),Ni*4);
            for(auto I:A.Id)if(I<0 || uint32(I)>=Nv)return;
            // One rubber strip in the sedan source extends 46 m along the
            // road. Reject the disconnected tail before building either LOD.
            if(Body==2&&Layer==0)
            {
                int32 Count=0;
                for(int32 J=0;J<A.Id.Num();J+=3)
                {
                    if(A.V[A.Id[J]].X>252.||A.V[A.Id[J+1]].X>252.||A.V[A.Id[J+2]].X>252.)continue;
                    for(int32 K=0;K<3;++K)A.Id[Count++]=A.Id[J+K];
                }
                A.Id.SetNum(Count);
                for(auto& V:A.V)if(V.X>252.)V=FVector::ZeroVector;
            }
        }
    }
    if(Input.IsError() || Input.Tell()!=Input.TotalSize())return;
    auto* Glass36=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/District/M_ClearPane.M_ClearPane"));
    auto* Shell36=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Golden/M_Window.M_Window"));
    if(!Glass36 || !Shell36)return;
    auto* Lenses50=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Golden/M_Stone.M_Stone"));
    if(!Lenses50)return;
    Broadway50=MakeShared<FBroadway50>();
    auto& Service=*Broadway50;
    Service.Legacy=Cars.Num()-1;
    Service.Trace=FParse::Param(FCommandLine::Get(),TEXT("Traffic50"));
    FBroadway50::FShape Models[3];
    for(int32 J=0;J<3;++J)for(int32 K=0;K<14;++K)Models[J].Read(Geo36[J*14+K],K);
    auto Spawn=[&](const FTransform& Pose,bool Detail=false)
    {
        auto* Vehicle=GetWorld()->SpawnActor<AActor>();
        auto* Base=NewObject<USceneComponent>(Vehicle);
        Vehicle->SetRootComponent(Base);
        Base->RegisterComponent();
        Vehicle->SetActorTransform(Pose);
        if(!Detail)Cars.Add(Vehicle);
        return Vehicle;
    };
    for(int32 Model=0;Model<3;++Model)
    {
        FBroadway50::FShape Exact;
        for(int32 K=0;K<14;++K)Exact.Read(Geo36[Model*14+K],K,true);
        for(int32 K=0;K<FBroadway50::NearPerShape;++K)
            Service.Skin(Spawn(FTransform::Identity,true),Exact,0,false,Shell36,Lenses50,&Service.Pool[Model][K]);
    }
    const auto& Roads=Game->District;
    auto Equip=[&](AActor* Vehicle,int32 Seq,bool Parked)
    {
        const int32 Type=(Seq*13+Seq/4)%3;
        Service.Skin(Vehicle,Models[Type],(Seq*17+Seq/3)%15,Parked,Shell36,Lenses50);
        Service.Units.Last().Kind=Type;
        Service.Animate(Service.Units.Last(),Roads,Vehicle->GetActorTransform(),0.,0.,Parked?0.:Game->Lit39,false,true);
    };
    // Keep the old four loops and their odometers, with the new bodywork.
    for(int32 I=1;I<=Service.Legacy;++I)Equip(Cars[I],I,false);
    int32 Samples=0,Missed=0;
    for(double S:{1.,-1.})
    {
        constexpr int32 N=FBroadway50::PerWay;
        for(int32 K=0;K<N;++K)
        {
            // A staggered stream rather than opposing cars in lockstep.
            const double Step=FBroadway50::Run/N;
            const double D=Step*(K+(S>0.?.128:.625)+.074*FMath::Sin(2.37*K));
            const auto Pose=FBroadway50::At(Roads,S,D);
            const int32 Seq=Cars.Num()+K;
            Equip(Spawn(Pose),Seq,false);
            auto& U=Service.Units.Last();
            U.Phase=D;
            U.Speed=810.;
        }
        for(double D=0;D<=FBroadway50::Run;D+=25.)
        {
            const auto Pose=FBroadway50::At(Roads,S,D);
            ++Samples;
            if(!Roads.Room(Pose.GetLocation(),Pose.Rotator().Yaw))++Missed;
        }
    }
    // Background parking only, away from station lips, the crosswalks and
    // the two M104 stops. Only the original 18 have rigged entry points.
    for(double S:{1.,-1.})
    {
        const double East=S>0.?-12855.:-15570.;
        for(double X:{-55490.,-54770.,-53950.,-53170.,-52260.,-51460.,-46390.,
                      -45620.,-44730.,-43840.,-43180.,-42510.,-38810.,-38120.,-37240.})
        {
            if(FMath::Abs(X-(S>0.?-45540.:-52510.))<1480.)continue;
            if(S>0.?X>-52000.&&X<-51000.:X>-46500.&&X<-46000.)continue;
            const FVector Park(X,East+7.*FMath::Sin(X*.1),0.);
            const double Yaw=(S>0.?0.:180.)+.8*FMath::Sin(X*.03);
            if(!Roads.Room(Park,Yaw)||!TrafficClear(-1,Park,Yaw))continue;
            const int32 Seq=Cars.Num()+int32(S*3);
            Equip(Spawn(Roads.Pose(Park,Yaw)),Seq,true);
        }
    }
    UE_LOG(LogTemp,Display,TEXT("Traffic50 legacy=%d through=%d parked=%d meshes=%d triangles=%d road=%d/%d"),
        Service.Legacy,2*FBroadway50::PerWay,Service.Parked,Service.Units.Num(),Service.Tris,Samples-Missed,Samples);
    if(bTesting&&Missed)++TestFailures;
    if(Game->Hospital52!=INDEX_NONE)
    {
        // Keep both doorways and their drop-offs clear. Reserve a rigged
        // car on the north curb just beyond the glazed bridge.
        const int Prior=Service.Parked;
        for(const auto Point:{FVector2D(-16567,15242),FVector2D(-16584,15910),
                              FVector2D(-17259,15420),FVector2D(-17257,18125),
                              FVector2D(-17258,20331),FVector2D(-17258,21020),
                              FVector2D(-16568,21300),FVector2D(-16562,22048),
                              FVector2D(-16562,22735),FVector2D(-17248,23675)})
        {
            const FVector At(Point,0.);
            if(!Roads.Room(At,90.)||!TrafficClear(-1,At,90.))continue;
            const int Seq=Cars.Num()+23;
            Equip(Spawn(Roads.Pose(At,90.)),Seq,true);
        }
        Spaces.Add(FSpace36{186.60f,-165.81f,90.f,0,0x293f58});
        UE_LOG(LogTemp,Display,TEXT("Fleet52 standing=%d driveable=%d"),Service.Parked-Prior,Spaces.Num());
    }
    FirstCar36=Cars.Num();
    int32 Tris36=0,Safe36=0;
    for(const auto& S:Spaces)
    {
        const FVector Park(S.Y*100.,S.X*100.,0.);
        const auto Spot36=Game->District.Pose(Park,S.Angle);
        auto* Unit=GetWorld()->SpawnActor<AActor>();
        auto* Root36=NewObject<USceneComponent>(Unit);
        Unit->SetRootComponent(Root36);
        Root36->RegisterComponent();
        Unit->SetActorTransform(Spot36);
        auto* Block36=NewObject<UBoxComponent>(Unit);
        Block36->SetupAttachment(Root36);
        Block36->SetBoxExtent(FVector(231.,95.,71.));
        Block36->SetRelativeLocation(FVector(0.,0.,73.));
        Block36->SetCollisionProfileName(TEXT("BlockAllDynamic"));
        Block36->SetCollisionResponseToChannel(ECC_Camera,ECR_Ignore);
        Block36->SetCanEverAffectNavigation(false);
        Block36->RegisterComponent();
        const auto Hue36=FLinearColor::FromSRGBColor(FColor(S.Hue>>16,S.Hue>>8,S.Hue,255));
        Body37.Add(FMath::Min(uint32(2),S.Kind));
        auto* Hinge=NewObject<USceneComponent>(Unit);
        Hinge->SetupAttachment(Root36);
        Hinge->SetRelativeLocation(FVector(91,-90,66.5));
        Hinge->RegisterComponent();
        auto* Dome37=NewObject<UPointLightComponent>(Unit);
        Dome37->SetMobility(EComponentMobility::Movable);
        Dome37->SetupAttachment(Root36);
        Dome37->SetRelativeLocation(FVector(25.,-20.,126.));
        Dome37->SetLightColor(FLinearColor(.90,.92,1.));
        Dome37->SetIntensity(12.f);
        Dome37->SetAttenuationRadius(135.f);
        Dome37->SetSourceRadius(18.f);
        Dome37->SetCastShadows(false);
        Dome37->RegisterComponent();
        Hinge37.Add(Hinge);
        for(double Side:{-1.,1.}){
            auto* Beam39=NewObject<USpotLightComponent>(Unit);
            Beam39->SetMobility(EComponentMobility::Movable);
            Beam39->SetupAttachment(Root36);
            Beam39->SetRelativeLocationAndRotation(FVector(242.,Side*64.,S.Kind==1?81.:68.),FRotator(-4.83,Side*4.2,0));
            Beam39->SetIntensityUnits(ELightUnits::Candelas);
            Beam39->SetIntensity(0.);
            Beam39->SetAttenuationRadius(3100.);
            Beam39->SetLightColor(FLinearColor(.885,.951,1.));
            Beam39->SetSourceRadius(6.);Beam39->SetInnerConeAngle(10.f);Beam39->SetOuterConeAngle(26.f);
            Beam39->SetCastShadows(true);Beam39->SetShadowBias(.4f);
            Beam39->RegisterComponent();
            Beams39.Add(Beam39);
        }

        auto* Panel=NewObject<UBoxComponent>(Unit);
        Panel->SetupAttachment(Hinge);
        Panel->SetRelativeLocation(FVector(-54.,-3.,9.));
        Panel->SetBoxExtent(FVector(56.,6.,49.));
        Panel->SetCanEverAffectNavigation(false);
        Panel->SetCollisionProfileName(TEXT("BlockAllDynamic"));
        Panel->SetCollisionResponseToChannel(ECC_Camera,ECR_Ignore);
        Panel->RegisterComponent();
        for(int32 Layer=0;Layer<14;Layer++)
        {
            const auto& A=Geo36[S.Kind*14+Layer];
            auto* Part=NewObject<UProceduralMeshComponent>(Unit);
            const bool DoorPanel=Layer>=8&&Layer<12;
            const int32 Finish=DoorPanel?Layer-8:Layer;
            Part->SetupAttachment(DoorPanel?Hinge:Root36);
            Part->SetRelativeLocation(DoorPanel?FVector::ZeroVector:A.Origin);
            if(Layer==12)Steering37.Add(Part);
            Part->SetCanEverAffectNavigation(false);
            Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Part->SetCastShadow(Finish!=3);

            if(!Layer){
                TArray<int32> Scatter39,Body39;
                for(int32 J=0;J<A.Id.Num();J+=3){
                    const int32 I=A.Id[J];const auto& P=A.V[I];const auto& C=A.C[I];
                    const bool GlassLens=P.X>167.&&FMath::Abs(P.Y)>20.&&P.Z>32.&&P.Z<101.&&C.R>150&&C.G>174&&C.B>201;
                    (GlassLens?Scatter39:Body39).Append(A.Id.GetData()+J,3);
                }
                Part->CreateMeshSection(0,A.V,Body39,A.N,TArray<FVector2D>(),A.C,A.T,false);
                FProcMeshSection Strips;
                TMap<int32,int32> Corners;
                for(int32 I:Scatter39){
                    if(!Corners.Contains(I)){
                        FProcMeshVertex V;V.Position=A.V[I];V.Normal=A.N[I];V.Color=A.C[I];V.Tangent=A.T[I];
                        Corners.Add(I,Strips.ProcVertexBuffer.Add(V));Strips.SectionLocalBox+=V.Position;
                    }
                    Strips.ProcIndexBuffer.Add(Corners[I]);
                }
                auto* White=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Golden/M_Stone.M_Stone"));
                auto* Lens39=UMaterialInstanceDynamic::Create(White,Unit);
                Lens39->SetVectorParameterValue(TEXT("Tint"),FLinearColor::White);
                Lens39->SetScalarParameterValue(TEXT("Emission"),.025);
                Lens39->SetScalarParameterValue(TEXT("Roughness"),.119);
                Part->SetProcMeshSection(1,Strips);
                Part->SetMaterial(1,Lens39);
                Head39.Add(Lens39);
                UE_LOG(LogTemp,Display,TEXT("Dusk39 lenses %d triangles"),Scatter39.Num()/3);
            }else{
                Part->CreateMeshSection(0,A.V,A.Id,A.N,TArray<FVector2D>(),A.C,A.T,false);
            }

            auto* Lens=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Golden/M_Stone.M_Stone"));
            auto* M=UMaterialInstanceDynamic::Create(Finish==13?Lens:(Finish==3?Glass36:Shell36),Unit);
            auto Tint36=Finish==2?Hue36*1.8f:FLinearColor::White;
            Tint36.A=1.f;
            M->SetVectorParameterValue(TEXT("Tint"),Tint36);
            M->SetScalarParameterValue(TEXT("Metalness"),Finish==1?.70f:(Finish==2?.17f:.04f));
            M->SetScalarParameterValue(TEXT("Roughness"),Finish==1?.21f:(Finish==2?.24f:(Finish==3?.075f:.54f)));
            M->SetScalarParameterValue(TEXT("Reflectance"),Finish==3?1.6f:(Finish==1?.46f:(Finish==2?.35f:.035f)));
            M->SetScalarParameterValue(TEXT("Specular"),.45f);
            if(Finish==13){Lamps37.Add(M);M->SetScalarParameterValue(TEXT("Emission"),.08f);}
            Part->SetMaterial(0,M);
            Part->RegisterComponent();
            Tris36+=A.Id.Num()/3;
            if(Layer>=4 && Layer<8)Wheels36.Add(Part);
        }
        if(Game->District.Room(Park,S.Angle) && TrafficClear(-1,Park,S.Angle))Safe36++;
        Cars.Add(Unit);
    }
    UE_LOG(LogTemp,Display,TEXT("113th fleet %d cars, %d triangles, %d clear, %d independent wheels"),
        Cars.Num()-FirstCar36,Tris36,Safe36,Wheels36.Num());
    if(bTesting && Safe36!=Spaces.Num())TestFailures++;
}

int32 AVisitor::Near36()const
{
    if(bDrone || bDriving || FirstCar36<0)return INDEX_NONE;
    double Best=720.;
    int32 Id=INDEX_NONE;
    for(int32 I=FirstCar36;I<Cars.Num();++I)
    {
        const double D=FVector::Dist(Cars[I]->GetActorLocation(),GetActorLocation());
        if(D<Best){Id=I;Best=D;}
    }
    return Id;
}

void AVisitor::Park36()
{
    if(Borrowed36==INDEX_NONE)return;
    Cars.Swap(0,Borrowed36);Borrowed36=INDEX_NONE;
    bFirstPerson=PrevView36;
}

void AVisitor::Spin36(double Meters36)
{
    if(Borrowed36==INDEX_NONE)return;
    for(int32 W=0;W<4;W++)
    {
        auto* Hub=Wheels36[4*(Borrowed36-FirstCar36)+W];
        const double R=FMath::Max(.20,Hub->GetRelativeLocation().Z*.01);
        const double Pitch=-FMath::RadiansToDegrees(Meters36/R);
        const double Steer=Hub->GetRelativeLocation().X>0 ? FMath::RadiansToDegrees(double(WheelAngle)) : 0.;
        const double Roll=FMath::Atan2(Hub->GetRelativeRotation().RotateVector(FVector::ForwardVector).Z,
            Hub->GetRelativeRotation().RotateVector(FVector::UpVector).Z);
        Hub->SetRelativeRotation(FRotator(FMath::RadiansToDegrees(Roll)+Pitch,Steer,0.));
    }
}


#include "Engine/Texture2D.h"

// Six textured rigs sampled offline in joint space from the native Walk clips.
// Reuse pose arrays by cast member. Compute only nearby morph streams each frame.
struct FStroll36
{
    struct FVertex36 { FVector3f P,N; };
    struct FPart36
    {
        TArray<FVertex36> Frames;
        TArray<FVector2D> UV;
        TArray<int32> Tri;
        UTexture2D* Map=nullptr;
    };
    struct FRoute36
    {
        int32 Count=0;
        float Length=0.f;
        TArray<FVector4f> Points;
        bool Crossing51=false;
    };
    struct FActor36
    {
        UProceduralMeshComponent* Model=nullptr;
        TArray<FPart36>* Garment=nullptr;
        FRoute36* Route=nullptr;
        double Stride=0.,Pace=0.,D=0.,Phase=0.,Since=0.,Size=1.,Yield=0.;
    };
    TArray<FRoute36> Routes;
    bool Survey51=false;
    TArray<FPart36> Rig[6];
    float Strides[6]{};
    TArray<FActor36> Crowd;
    TArray<FVector> V,N;
    TArray<FProcMeshTangent> T;
    TArray<FColor> C;
    int32 NumFrames=0;
    static double StreetHeight51(const FSurveyRoads& Roads,double N,double E)
    {
        // Match avenue50.py's east limit. Inside the old interpolation gap
        // the district grid slopes up to campus level through the sidewalk.
        if(N> -9900.&&N<1000.&&E> -12200.&&E< -11950.)E=-12200.;
        return Roads.Height(N,E);
    }
    void Pose(FActor36& Person,bool Init)
    {
        const double F=Person.Phase*NumFrames;
        const int32 I=int32(F)%NumFrames;
        const float K=F-int32(F);
        int32 Section=0;
        for(const auto& Part:*Person.Garment)
        {
            const int32 M=Part.UV.Num();
            V.SetNumUninitialized(M);N.SetNumUninitialized(M);
            const auto* A=Part.Frames.GetData()+I*M;
            const auto* B=Part.Frames.GetData()+((I+1)%NumFrames)*M;
            for(int J=0;J<M;J++)
            {
                V[J]=FVector(A[J].P+(B[J].P-A[J].P)*K);
                N[J]=FVector(A[J].N+(B[J].N-A[J].N)*K).GetSafeNormal();
            }
            if(Init)
            {
                C.Init(FColor::White,M);T.Reset(M);
                for(const auto& Normal:N)
                {
                    FVector U,W;
                    Normal.FindBestAxisVectors(U,W);
                    T.Emplace(U,false);
                }
                Person.Model->CreateMeshSection(Section,V,Part.Tri,N,Part.UV,C,T,false);
                auto* Base36=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Golden/M_Stone.M_Stone"));
                auto* Mat=UMaterialInstanceDynamic::Create(Base36,Person.Model);
                Mat->SetTextureParameterValue(TEXT("Albedo"),Part.Map);
                const FLinearColor Cloth[]={{.73f,.84f,1.f},{1.f,.74f,.68f},{.69f,1.f,.79f},{.96f,.97f,.98f}};
                Mat->SetVectorParameterValue(TEXT("Tint"),Section+2==Person.Garment->Num() ? Cloth[(Crowd.Num()/6)%4] : FLinearColor::White);
                Mat->SetScalarParameterValue(TEXT("Roughness"),.72f);
                Person.Model->SetMaterial(Section,Mat);
            }
            else Person.Model->UpdateMeshSection(Section,V,N,TArray<FVector2D>(),TArray<FColor>(),TArray<FProcMeshTangent>());
            ++Section;
        }
    }
};

void AVisitor::Cast36()
{
    FString Path36;
    TArray<uint8> Bytes;
    if(!FParse::Value(FCommandLine::Get(),TEXT("District="),Path36) ||
        !FFileHelper::LoadFileToArray(Bytes,*(Path36+TEXT(".cast"))))return;
    FMemoryReader Input(Bytes);
    auto Data=MakeShared<FStroll36>();
    uint32 Signature=0,Nr=0,Np=0;
    Input<<Signature<<Nr<<Data->NumFrames<<Np;
    if(Signature!=0x33313143 || Nr!=6 || Data->NumFrames!=30 || Np!=3)return;
    Data->Routes.SetNum(Np);
    for(auto& Path:Data->Routes)
    {
        int32 M=0;
        Input<<Path.Count<<M<<Path.Length;
        if(Path.Count<=0 || Path.Count>16 || M<200 || M>=4000 || Path.Length<9000.)return;
        Path.Points.SetNumUninitialized(M);
        Input.Serialize(Path.Points.GetData(),M*sizeof(FVector4f));
    }
    for(int32 I=0;I<6;++I)
    {
        uint32 Layers=0;Input<<Layers<<Data->Strides[I];
        if(Layers<3 || Layers>4 || Data->Strides[I]<90.f)return;
        Data->Rig[I].SetNum(Layers);
        for(auto& Layer:Data->Rig[I])
        {
            int32 M=0,Indices=0,W=0,H=0;
            Input<<M<<Indices<<W<<H;
            if(M<=0 || M>5000 || Indices<=0 || Indices>35000 || Indices%3 ||
               W<1 || W>512 || H<1 || H>512 || Input.Tell()+W*H*4+8*M+4*Indices+24*M*30>Input.TotalSize())return;
            const TConstArrayView64<uint8> Pixels(Bytes.GetData()+Input.Tell(),W*H*4);
            Input.Seek(Input.Tell()+W*H*4);
            Layer.Map=UTexture2D::CreateTransient(W,H,PF_B8G8R8A8,NAME_None,Pixels);
            Layer.Map->SRGB=true;
            Layer.Map->UpdateResource();
            Layer.UV.Reserve(M);
            for(int32 J=0;J<M;J++){float U=0,V=0; Input<<U<<V; Layer.UV.Emplace(U,V);}
            Layer.Tri.SetNumUninitialized(Indices);
            Input.Serialize(Layer.Tri.GetData(),4*Indices);
            for(auto Id:Layer.Tri)if(Id<0 || Id>=M)return;
            Layer.Frames.SetNumUninitialized(M*30);
            static_assert(sizeof(FStroll36::FVertex36)==24);
            Input.Serialize(Layer.Frames.GetData(),24*M*30);
        }
    }
    if(Input.IsError() || Input.Tell()!=Input.TotalSize())return;
    if(Game->Rail48)
    {
        #include "Pedestrians50.inl"
        #include "Pedestrians51.inl"
    }
    for(auto& Path:Data->Routes)
    {
        for(int32 I=0;I<Path.Count;I++)
        {
            auto* Unit=GetWorld()->SpawnActor<AActor>();
            auto* Part=NewObject<UProceduralMeshComponent>(Unit);
            Unit->SetRootComponent(Part);
            Part->SetCanEverAffectNavigation(false);
            Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Part->RegisterComponent();
            const int32 Id=Data->Crowd.Num();
            const int32 Skin=(Id*5+2)%6;
            auto& Walker=Data->Crowd.AddDefaulted_GetRef();
            Walker.Garment=&Data->Rig[Skin];
            Walker.Route=&Path;
            Walker.Model=Part;
            Walker.Size=.934+.017*((Id*7)%6);
            Walker.Stride=Data->Strides[Skin]*Walker.Size;
            Walker.Pace=109.+((Id*29)%38);
            if(Id>=25)Walker.Pace=119.+((Id-25)/5)*4.;
            if(Id>=45)Walker.Pace=130.+4.*((Id-45)/6);
            if(Path.Crossing51)Walker.Pace=Path.Length/120.;
            Walker.Phase=FMath::Fmod(Id*.27683,1.);
            Walker.D=Path.Length*(I+.27+.17*FMath::Sin(Id*2.53))/Path.Count;
            if(Path.Crossing51)
                Walker.D=Walker.Pace*FMath::Fmod(GetWorld()->GetTimeSeconds()+120.-32.45+60.*I,120.);
            Unit->SetActorScale3D(FVector(Walker.Size));
            Data->Pose(Walker,true);
        }
    }
    Stroll36=Data;
    CrowdSize36=Data->Crowd.Num();
    const bool Audit52=Game->Hospital52!=INDEX_NONE&&FParse::Param(FCommandLine::Get(),TEXT("Walk52"));
    if(Game->Rail48&&(Audit52||FParse::Param(FCommandLine::Get(),TEXT("Walk51"))))
    {
        // Probe the four centre lines against the loaded collision world.
        Data->Survey51=true;
        FCollisionQueryParams Params(SCENE_QUERY_STAT(Crowd51),true,this);
        // Vehicles can occupy any point on green at spawn. Test the moving
        // lanes below at the actual instant of crossing, not at start-up.
        if(Broadway50)
            for(int32 J=1;J<=Broadway50->Legacy+2*FBroadway50::PerWay;++J)
                Params.AddIgnoredActor(Cars[J].Get());
        const int32 End51=Data->Routes.Num()-(Game->Hospital52!=INDEX_NONE?3:0);
        for(int32 K=Audit52?End51:End51-4;K<(Audit52?Data->Routes.Num():End51);++K)
        {
            int Bad=0,Missing=0;
            double Drop=0.;
            for(const auto& V:Data->Routes[K].Points)
            {
                const FVector P(V.X,V.Y,FStroll36::StreetHeight51(Game->District,V.X,V.Y));
                FHitResult Hit;
                FVector Base=P;
                if(GetWorld()->LineTraceSingleByChannel(Hit,P+FVector(0,0,32.),P-FVector(0,0,48.),
                    ECC_Visibility,Params)&&Hit.ImpactNormal.Z>.65)
                {
                    Base.Z=Hit.ImpactPoint.Z;
                    Drop=FMath::Max(Drop,P.Z-Base.Z);
                }
                else
                {
                    if(++Missing<3)UE_LOG(LogTemp,Display,TEXT("Path51 unsupported %s"),*P.ToCompactString());
                }
                if(GetWorld()->SweepSingleByChannel(Hit,Base+FVector(0,0,58.),Base+FVector(0,0,149.),
                    FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(23.f),Params))
                {
                    if(Bad++%10==0)UE_LOG(LogTemp,Display,TEXT("Path51 route=%d blocked=%.0f %.0f %.0f actor=%s"),
                        K,V.X,V.Y,P.Z,*GetNameSafe(Hit.GetActor()));
                }
            }
            UE_LOG(LogTemp,Display,TEXT("Path51 route=%d samples=%d contacts=%d missing=%d drop=%.1f"),
                K,Data->Routes[K].Points.Num(),Bad,Missing,Drop);
        }
    }
    MoveCast36(0.f);
    UE_LOG(LogTemp,Display,TEXT("113th pedestrians %d on %d routes, 6 Rocketbox rigs, 30 phases"),CrowdSize36,Data->Routes.Num());
}

void AVisitor::MoveCast36(float Dt)
{
    if(!Stroll36)return;
    const FVector Here=GetActorLocation();
    for(auto& Person:Stroll36->Crowd)
    {
        const auto& P=*Person.Route;
        // Do not let a long frame move pedestrians out of their walk phase.
        const double Travel=(P.Crossing51?double(Dt):FMath::Min(.09f,Dt))*Person.Pace;
        Person.D=FMath::Fmod(Person.D+Travel,P.Length);
        Person.Phase=FMath::Fmod(Person.Phase+Travel/Person.Stride,1.);
        const double J=Person.D/P.Length*P.Points.Num();
        const int32 L=int32(J)%P.Points.Num();
        const auto V=P.Points[L]+(P.Points[(L+1)%P.Points.Num()]-P.Points[L])*float(J-int32(J));
        FVector Foot(V.X,V.Y,0.);
        const double Distance=FVector::Dist2D(Here,Foot);
        const FVector Side36(-V.W,V.Z,0.);
        const double Gap=(Foot-Here)|Side36;
        const double Out=(!bDrone && Distance<180. && FMath::Abs(Gap)<76.) ?
            (Gap<0?-1.:1.)*(76.-FMath::Abs(Gap))*FMath::Clamp((180.-Distance)/95.,0.,1.) :0.;
        Person.Yield=FMath::FInterpTo(Person.Yield,Out,Dt,8.);
        const bool Gates51=Foot.X> -9900.&&Foot.X<11400.&&Foot.Y< -11950.;
        const bool Clinic52=Game->Hospital52!=INDEX_NONE&&Foot.X>-21800.&&Foot.X< -15500.&&Foot.Y>14200.&&Foot.Y<23000.;
        const bool AtMarket=Clinic52||(Foot.X< -42400.&&Foot.Y< -9200.)||Gates51;
        if(AtMarket)Person.Yield=FMath::Clamp(Person.Yield,-30.,30.);
        Foot+=Side36*Person.Yield;
        Foot.Z=FStroll36::StreetHeight51(Game->District,Foot.X,Foot.Y)+1.4;
        if(AtMarket)
        {
            FHitResult Contact;
            // The coarse district surface bridges two different levels on
            // College Walk. Follow the cut pedestrian pavement underneath it.
            const FVector Base(Foot.X,Foot.Y,Foot.Z-1.4);
            if(GetWorld()->LineTraceSingleByChannel(Contact,Base+FVector(0,0,Gates51?32.:23.4),
                Base-FVector(0,0,Gates51?48.:12.6),ECC_Visibility,
                FCollisionQueryParams(SCENE_QUERY_STAT(Broadway50Ground),true,this))&&Contact.ImpactNormal.Z>.65)
                Foot.Z=Contact.ImpactPoint.Z+(Gates51?.4:1.4);
        }
        if(Stroll36->Survey51&&P.Crossing51&&Foot.Y< -12500.&&Foot.Y> -15600.)
        {
            FHitResult Hit;
            const double T=FMath::Fmod(GetWorld()->GetTimeSeconds(),60.);
            if(T<32.||T>=56.||GetWorld()->SweepSingleByChannel(Hit,
                Foot+FVector(0,0,52.),Foot+FVector(0,0,149.),FQuat::Identity,
                ECC_Visibility,FCollisionShape::MakeSphere(23.f),FCollisionQueryParams(SCENE_QUERY_STAT(Walk51),true,this)))
                UE_LOG(LogTemp,Error,TEXT("Walk51 crosswalk t=%.2f pos=%s actor=%s"),
                    T,*Foot.ToCompactString(),*GetNameSafe(Hit.GetActor()));
            if(FMath::Abs(Foot.Y+14050.)<2.9)
                UE_LOG(LogTemp,Display,TEXT("Walk51 median dir=%d phase=%.2f"),V.W>0?1:-1,T);
        }
        Person.Model->SetWorldLocationAndRotation(Foot,FVector(V.Z,V.W,0.).Rotation());
        Person.Since+=Dt;
        if(Person.Since>(Distance<2450.?0.:(Distance<6200.?.052:.126)))
        {
            if(Distance<18200. && !bTesting)Stroll36->Pose(Person,false);
            Person.Since=0.;
        }
    }
}

void AVisitor::CreateStreetLife()
{
    auto* Box = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
    auto* Wheel = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    auto* Paint = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
    if (!Box || !Wheel || !Paint) return;
    const FColor Colors[] = {{245,158,14}, {43,72,103}, {187,63,49}, {211,216,210}, {29,35,47}, {84,113,98}};
    TMap<FColor, UMaterialInstanceDynamic*> Palette;
    int32 VehicleCount=19;
    if (Game->District.Enabled())
    {
        VehicleCount=1;
        for (const auto& Road:Circuits)
        {
            VehicleCount+=Road.Count;
            for (int32 I=0;I<Road.Count;++I) Odometers.Add(Road.Start+Road.Length()*I/Road.Count);
        }
    }
    for (int32 I=0; I<VehicleCount; ++I)
    {
        auto* Car = GetWorld()->SpawnActor<AActor>();
        auto* Root = NewObject<USceneComponent>(Car);
        Car->SetRootComponent(Root);
        Root->RegisterComponent();
        Cars.Add(Car);
    }
    auto BuildBasic=[&](int32 I)
    {
        auto* Car=Cars[I].Get();
        auto* Root=Car->GetRootComponent();
        const FColor Body = Colors[(I == 0) ? 0 : 1 + I % 5];
        const FColor Tire(24,28,32), Glass(54,87,109), Alloy(161,175,186);
        auto Part = [&](FVector Pos, FVector Size, FColor Tint, bool Round = false)
        {
            auto* Mesh = NewObject<UStaticMeshComponent>(Car);
            Mesh->SetupAttachment(Root);
            Mesh->SetCollisionProfileName(TEXT("NoCollision"));
            Mesh->SetCanEverAffectNavigation(false);
            Mesh->SetStaticMesh(Round ? Wheel : Box);
            Mesh->SetRelativeLocation(Pos);
            Mesh->SetRelativeScale3D(Size * .01);
            if (Round) Mesh->SetRelativeRotation(FRotator(0,0,90));
            auto*& Material = Palette.FindOrAdd(Tint);
            if (!Material)
            {
                Material = UMaterialInstanceDynamic::Create(Paint, this);
                Material->SetVectorParameterValue(TEXT("Color"), FLinearColor::FromSRGBColor(Tint));
            }
            Mesh->SetMaterial(0, Material);
            Mesh->RegisterComponent();
            return Mesh;
        };
        Shell(Car,Paint,Body,{{-211,211,84,22,15},{-225,225,92,38,13},{-225,225,93,72,15},
                              {-213,211,88,86,17},{-191,195,85,91,18}});
        Shell(Car,Paint,Glass,{{-170,133,85,90,11},{-111,70,72,138,10}});
        Shell(Car,Paint,Body,{{-114,72,74,137,9},{-107,66,70,144,14}});
        Part({224,0,56},{4,90,34},Tire);
        for (double Side : {-1., 1.})
        {
            Part({225,Side*66,66},{6,36,19},FColor(255,244,211));
            Part({-225,Side*65,63},{6,41,23},FColor(196,25,33));
            for (double Axle : {-140.,140.})
            {
                Part({Axle,Side*85,33},{66,66,23},Tire,true);
                Part({Axle,Side*97,33},{39,39,3},Alloy,true);
            }
        }
        if (I==0)
        {
            Part({0,0,155},{50,75,22},FColor(255,245,203));
            Part({0,0,145},{55,80,5},Tire);
            Part({-225,0,34},{13,169,17},Tire);
            Part({-226,0,43},{8,172,4},Alloy);
            Part({-226,0,55},{7,48,20},FColor(41,51,60));
            Part({-230,0,55},{3,39,15},FColor(232,202,137));
            Part({-226,0,76},{5,18,5},Alloy);
            Part({-164,0,97},{10,53,4},FColor(186,16,23));
            Part({-211,0,87},{3,136,2},FColor(100,63,15));
            Part({-203,0,89},{4,133,1.5},Alloy);
            Part({-154,0,104},{3,119,1.7},FColor(114,149,162));
            auto Letter = [&](const TCHAR* Text, FVector P, float Size)
            {
                auto* Sign = NewObject<UTextRenderComponent>(Car);
                Sign->SetupAttachment(Root);
                Sign->SetCollisionProfileName(TEXT("NoCollision"));
                Sign->SetRelativeLocation(P);
                Sign->SetRelativeRotation(FRotator(0,180,0));
                Sign->SetText(FText::FromString(Text));
                Sign->SetTextRenderColor(Tire);
                Sign->SetWorldSize(Size);
                Sign->SetVerticalAlignment(EVRTA_TextCenter);
                Sign->SetHorizontalAlignment(EHTA_Center);
                Sign->RegisterComponent();
            };
            Letter(TEXT("TAXI"),{-25.5,0,156},17);
            Letter(TEXT("MS 1754"),{-232,0,55},8);
            for (double S : {-1.,1.})
            {
                Part({-227,S*66,55},{6,36,6},FColor(255,217,125));
                Part({-229,S*60,65},{2,7,13},FColor(247,106,51));
                auto Bar = [&](FVector A, FVector B, double Width, FColor Color)
                {
                    Part((A+B)*.5, {(B-A).Size()+1,Width,Width}, Color)->SetRelativeRotation((B-A).Rotation());
                };
                Bar({-167,76*S,92},{-108,62*S,138},10,Body);
                Bar({129,76*S,92},{69,62*S,138},7,Body);
                Bar({-17,85*S,90},{-17,72*S,139},8,Tire);
                Part({88,S*96,99},{17,29,9},Tire);
                Part({88,S*102,104},{16,21,9},Body);
                Part({79,S*102,103},{1,19,7},Glass);
                Part({0,S*92,74},{411,3,4},Tire);
                Part({0,S*92,34},{204,5,6},Tire);
                Part({-18,93*S,59},{1.4,1.4,57},FColor(142,85,15));
                Part({-84,94*S,68},{16,3,3},Alloy);
                Part({12,94*S,68},{16,3,3},Alloy);
                Part({-228,58*S,27},{11,18,7},Alloy);
                Part({-234,58*S,27},{2,14,5},Tire);
                for (double Axle : {-140.,140.})
                {
                    Part({Axle-39,90*S,25},{5,16,22},Tire);
                    for (int J=0; J<9; ++J)
                    {
                        auto Lip = [&](double A)
                        {
                            return FVector(Axle+36*FMath::Cos(A),93*S,33+36*FMath::Sin(A));
                        };
                        Bar(Lip(J*UE_DOUBLE_PI/9), Lip((J+1)*UE_DOUBLE_PI/9),5,Tire);
                    }
                }
            }
            if (Game->District.Enabled()) Car->SetActorTransform(Game->District.Pose({4450,-12670,0},0));
            else Car->SetActorLocation(FVector(-200,-12800,0));
        }
    };
    BuildBasic(0);
    UpdateTraffic(0);
    if (Game->District.Enabled() && FParse::Param(FCommandLine::Get(),TEXT("CampusTest")))
    {
        int32 Samples=0, Missed=0;
        for (const auto& Road:Circuits)
            for (double S=0;S<Road.Length();S+=25.)
            {
                const auto Transform=Road.At(S,Game->District);
                if (!Game->District.Room(Transform.GetLocation(),Transform.Rotator().Yaw)) ++Missed;
                ++Samples;
            }
        UE_LOG(LogTemp,Display,TEXT("District: %d/%d traffic poses clear over four circuits"),Samples-Missed,Samples);
        TestFailures+=Missed;
    }

    if(Game->District.Enabled()){Fleet36(); Cast36();}
    // Keep all cars visible if the local fleet or its materials are missing.
    if(!Broadway50)for(int32 I=1;I<VehicleCount;++I)BuildBasic(I);
    const FVector Routes[][2] = {
        {{-65,-10900,90}, {-65,10900,90}}, {{-345,-11100,90}, {-345,11100,90}},
        {{-1500,-8700,90}, {-1500,8700,90}}, {{-9600,640,90}, {-1750,640,90}},
        {{-9600,-640,90}, {-1750,-640,90}}, {{-9600,4800,90}, {-1750,4800,90}},
        {{-9600,-4800,90}, {-1750,-4800,90}}
    };
    for (int32 I=0; I<14; ++I)
    {
        const FVector A = Routes[I%7][0], B = Routes[I%7][1];
        const float T = FMath::Fmod(.243f + .217f*I, 1.f);
        const FVector Lane = (B-A).GetSafeNormal().Cross(FVector::UpVector) * (I < 7 ? 42 : -42);
        const FTransform Start((I<7 ? B-A : A-B).Rotation(), FMath::Lerp(A,B,I<7 ? T : 1.f-T)+Lane,
            FVector(.91f + .032f*(I%5)));
        auto* Student = GetWorld()->SpawnActorDeferred<AVisitor>(StaticClass(), Start, nullptr, nullptr,
            ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
        if (!Student) continue;
        Student->StudentIndex = I;
        Student->PathA = A + Lane;
        Student->PathB = B + Lane;
        Student->Pace = 105 + (I % 4) * 14;
        Student->Progress = T + (I < 7 ? 0 : 1);
        Student->FinishSpawning(Start);
        Student->FollowPath(0.f);
    }
    UE_LOG(LogTemp, Display, TEXT("Campus street life: %d vehicles, %d walkers."), Cars.Num(),14+CrowdSize36);
}

void AVisitor::FollowPath(float Dt)
{
    Progress = FMath::Fmod(Progress + Dt * Pace / (PathB-PathA).Size(), 2.);
    const double T = 1. - FMath::Abs(Progress - 1.f);
    const FVector Dir = Progress < 1 ? PathB-PathA : PathA-PathB;
    const FRotator Facing = FMath::RInterpTo(GetActorRotation(), Dir.Rotation(), Dt, 7);
    FVector At = FMath::Lerp(PathA, PathB, T);
    At.Z = 0.;

    // The campus is a separate set of collision meshes. District.Height is
    // zero even on the plaza and the six granite risers below the sundial.
    const FCollisionObjectQueryParams StaticOnly(ECC_WorldStatic);
    const FCollisionQueryParams Params(SCENE_QUERY_STAT(Crowd44), false, this);
    auto Surface = [&](const FVector& P, double Top, double Bottom, double& Z)
    {
        FHitResult Hit;
        if (!GetWorld()->LineTraceSingleByObjectType(Hit, FVector(P.X,P.Y,Top),
            FVector(P.X,P.Y,Bottom), StaticOnly, Params) || Hit.ImpactNormal.Z < .7) return false;
        Z = Hit.ImpactPoint.Z;
        return true;
    };
    // Surveyed centerlines span -58 to +212 cm. A missed triangle seam
    // keeps the last elevation instead of dropping the walker to datum.
    double Ground = 0.;
    const bool bFound = Surface(At, 270., -130., Ground);
    double RootZ = GetActorLocation().Z;
    if (bFound && Knees.Num() == 2)
    {
        const FTransform Next(Facing, At, GetActorScale3D());
        RootZ = -1000.;
        for (const USceneComponent* Knee : Knees)
        {
            // Use the current swing pose and each student's actual scale.
            // CreateFigure puts a 23 x 13 x 3 outsole at (4, 0, -45).
            const FTransform Leg = Knee->GetComponentTransform().GetRelativeTransform(GetActorTransform()) * Next;
            for (double X : {-7.5, 15.5})
            {
                const FVector Edge = Leg.TransformPosition(FVector(X, 0., -46.5));
                double Support = Ground;
                // One tread is 14.5 cm. Reject taller props and other levels.
                Surface(Edge, Ground + 23., Ground - 23., Support);
                RootZ = FMath::Max(RootZ, Support - Edge.Z);
            }
        }
    }
    At.Z = RootZ;
    SetActorLocationAndRotation(At, Facing);
    static const bool bTrace = FParse::Param(FCommandLine::Get(), TEXT("CrowdTrace44"));
    if (bTrace && (!bFound || Dt == 0.f || GFrameCounter % 45 == 0))
        UE_LOG(LogTemp, Display, TEXT("Crowd44 i=%d hit=%d x=%.1f y=%.1f ground=%.2f root=%.2f"),
            StudentIndex, int32(bFound), At.X, At.Y, Ground, RootZ);
}

bool AVisitor::TrafficClear(int32 Id,const FVector& P,double Yaw) const
{
    const FVector F=FRotator(0,Yaw,0).Vector(), R(-F.Y,F.X,0);
    for (int32 J=0;J<Cars.Num();++J)
    {
        if (Id==J) continue;
        const FVector D=Cars[J]->GetActorLocation()-P;
        if (D.SizeSquared2D()>575.*575.) continue;
        const FVector G=FRotator(0,Cars[J]->GetActorRotation().Yaw,0).Vector(), H(-G.Y,G.X,0);
        const double C=FMath::Abs(F|G), S=FMath::Abs(R|G);
        const double Width=101.*(1+C)+249.*S, Length=249.*(1+C)+101.*S;
        if (FMath::Abs(D|F)<Length && FMath::Abs(D|R)<Width &&
            FMath::Abs(D|G)<Length && FMath::Abs(D|H)<Width) return false;
    }
    return true;
}

void AVisitor::UpdateTraffic(float Dt)
{
    if (Game && Game->District.Enabled())
    {
        const double Phase50=FMath::Fmod(GetWorld()->GetTimeSeconds(),60.);
        const double Step=FMath::Min(.1f,Dt);
        int32 Id=0;
        for (const auto& Road:Circuits)
            for (int32 I=0;I<Road.Count;++I)
            {
                const int32 J=++Id;
                auto& S=Odometers[J-1];
                const double Free=Road.Count==16?830.:720.;
                const FVector Current=Cars[J]->GetActorLocation();
                const bool LongLoop=Road.Count==17||Road.Count==16;
                double Advance=Free*Step,Speed=Free;
                FBroadway50::FGate51 Gate;
                double TravelAxis=Current.X;
                if(Broadway50&&LongLoop)
                {
                    auto& Unit=Broadway50->Units[J-1];
                    if(Unit.Glow<0.)Unit.Speed=Free;
                    // Project distance to the nearest controlled intersection
                    // along the current straight. Follow by arc length in bends.
                    const double Lane=Road.Count==17?-13450.:-14735.;
                    const double Dir=FMath::Abs(Current.Y-Lane)<.01?(Road.Count==17?1.:-1.):0.;
                    const bool East52=Game->Hospital52!=INDEX_NONE&&Road.Count==16&&FMath::Abs(Current.X+16800.)<.01&&Current.Y>5000.;
                    const bool Down52=Game->Hospital52!=INDEX_NONE&&Road.Count==17&&FMath::Abs(Current.Y-12680.)<.01&&Current.X< -8000.;
                    if(East52)TravelAxis=Current.Y;
                    Gate=East52||Down52?FBroadway50::Approach52(Unit,TravelAxis,East52,Phase50)
                        :FBroadway50::Signal51(Unit,Current.X,Dir,Phase50,true);
                    const double Length=Road.Length();
                    const int32 Leader=J-1-I+(I+1)%Road.Count;
                    double Ahead=FMath::Fmod(Odometers[Leader]-S,Length);
                    if(Ahead<0.)Ahead+=Length;
                    double Gap=FMath::Max(0.,Ahead-673.);
                    if(Gate.Red)Gap=FMath::Min(Gap,Gate.Gap);
                    if(Dir!=0.||East52||Down52)
                    {
                        auto Yield=[&](const FVector& At,double Buffer,double Width)
                        {
                            const double Along=East52?At.Y-Current.Y:(At.X-Current.X)*(Down52?-1.:Dir);
                            const double Side52=East52?At.X-Current.X:At.Y-Current.Y;
                            if(Along>0.&&Along<2600.&&FMath::Abs(Side52)<Width&&FMath::Abs(At.Z-Current.Z)<215.)
                                Gap=FMath::Min(Gap,FMath::Max(0.,Along-Buffer));
                        };
                        if(!bDriving&&!bDrone)Yield(GetActorLocation(),449.,183.);
                        if(Cars.Num())Yield(Cars[0]->GetActorLocation(),681.,228.);
                        if(Mode37&&Mode37!=3&&Active37())Yield(Active37()->GetActorLocation(),762.,311.);
                    }
                    Advance=FBroadway50::Move51(Unit.Speed,Free,Gap,Step,Speed);
                }
                auto Next=Road.At(S+Advance,Game->District);
                const FVector P=Next.GetLocation();
                bool Blocked=Dt>0&&((Mode37&&Mode37!=3&&Active37()&&FVector::Dist2D(P,Active37()->GetActorLocation())<590.)||
                    !TrafficClear(J,P,Next.Rotator().Yaw)||(!bDriving&&!bDrone&&FVector::Dist(P,GetActorLocation())<320.));
                if(Broadway50)
                {
                    // Yield before swinging across the through lane. Waiting
                    // until bumper overlap can strand both cars in the bend.
                    auto Margin=[](const FTransform& At)
                    {
                        const FVector Where=At.GetLocation();
                        return FMath::Abs(Where.Y-FBroadway50::UpLane(Where.X))
                            -250.-152.*FMath::Abs(At.GetUnitAxis(EAxis::X).Y);
                    };
                    if(!Blocked&&Margin(Cars[J]->GetActorTransform())>=0.&&Margin(Next)<0.)
                    {
                        for(int32 K=1;K<=FBroadway50::PerWay;++K)
                        {
                            const double D=Cars[Broadway50->Legacy+K]->GetActorLocation().X-P.X;
                            if(D>=-2200.&&D<630.){Blocked=true;break;}
                        }
                    }
                    if(Blocked)
                    {
                        Advance=Speed=0.;
                        Next=Cars[J]->GetActorTransform();
                    }
                    auto& Vehicle=Broadway50->Units[J-1];
                    const double Turn=FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(
                        Cars[J]->GetActorRotation().Yaw,Next.Rotator().Yaw));
                    const double Steer=Advance>0.?FMath::Atan(291.*Turn/Advance):0.;
                    Broadway50->Report51(Vehicle,Gate,J,TravelAxis,Phase50,Advance,Speed,true);
                    Broadway50->Animate(Vehicle,Game->District,Next,Advance,Steer,Game->Lit39,
                        Speed<5.||Speed<Vehicle.Speed-.1,FVector::DistSquared(P,GetActorLocation())<15000.*15000.);
                    Vehicle.Speed=Speed;
                }
                if(Blocked)continue;
                S+=Advance;
                Cars[J]->SetActorTransform(Next);
            }
        if(Broadway50)
        {
            auto& Service=*Broadway50;
            for(int32 K=0;K<2*FBroadway50::PerWay;++K)
            {
                const int32 J=Service.Legacy+1+K;
                auto& U=Service.Units[J-1];
                AActor* Vehicle=Cars[J];
                const double S=K<FBroadway50::PerWay?1.:-1.;
                const FVector Current=Vehicle->GetActorLocation();
                const auto Gate=FBroadway50::Signal51(U,Current.X,S,Phase50,false);
                double Gap=Gate.Red?Gate.Gap:1.e6;
                auto Ahead=[&](const FVector& P,double Buffer,double Width)
                {
                    const double Along=(P.X-Current.X)*S;
                    if(Along>0.&&Along<2600.&&FMath::Abs(P.Y-Current.Y)<Width&&FMath::Abs(P.Z-Current.Z)<215.)
                        Gap=FMath::Min(Gap,FMath::Max(0.,Along-Buffer));
                };
                for(const auto& Other:Cars)
                {
                    if(Other==Vehicle)continue;
                    const FVector P=Other->GetActorLocation();
                    if(FMath::Abs(P.X-Current.X)>2600.||FMath::Abs(P.Y-Current.Y)>460.)continue;
                    const double Crossing=FMath::Abs(Other->GetActorForwardVector().Y);
                    Ahead(P,678.-128.*Crossing,219.+153.*Crossing);
                }
                if(!bDriving&&!bDrone)Ahead(GetActorLocation(),449.,183.);
                if(Mode37&&Mode37!=3&&Active37())Ahead(Active37()->GetActorLocation(),762.,311.);
                const double Free=825.+21.*(K%5);
                double Speed=0.;
                double Advance=FBroadway50::Move51(U.Speed,Free,Gap,Step,Speed);
                double D=U.Phase+Advance;
                if(D>=FBroadway50::Run)D-=FBroadway50::Run;
                auto Next=FBroadway50::At(Game->District,S,D);
                if(!TrafficClear(J,Next.GetLocation(),Next.Rotator().Yaw)||
                    (!bDriving&&!bDrone&&FVector::Dist(Next.GetLocation(),GetActorLocation())<317.))
                {
                    Advance=Speed=0.;
                    D=U.Phase;
                    Next=Vehicle->GetActorTransform();
                }
                Service.Report51(U,Gate,J,Current.X,Phase50,Advance,Speed,false);
                Service.Animate(U,Game->District,Next,Advance,0.,Game->Lit39,Speed<5.||Speed<U.Speed-.1,
                    FVector::DistSquared(Current,GetActorLocation())<15000.*15000.);
                if(Advance>.0)Vehicle->SetActorTransform(Next);
                U.Speed=Speed;
                U.Phase=D;
            }
            Service.DetailCars(CineLens38>0.f?CineEye38:GetActorLocation());
        }
        return;
    }
    const double Seconds = GetWorld()->GetTimeSeconds();
    for (int32 I = 1; I < Cars.Num(); ++I)
    {
        const bool Outer = (I % 2) != 0;
        const double Distance = (I-1)/2 * (Outer ? 17000. : 16400.) + (Outer ? 3000 : 31000);
        Cars[I]->SetActorTransform(StreetLoop(Outer, Distance + Seconds * (Outer ? 830. : 720.)));
    }
}

FVector AVisitor::TaxiPoint() const
{
    return Cars.Num() ? Cars[0]->GetActorLocation() : FVector::ZeroVector;
}

bool AVisitor::NearTaxi() const
{
    return Cars.Num() && !bDrone && !bDriving && FVector::Dist(GetActorLocation(), TaxiPoint()) < 1050;
}

void AVisitor::ToggleTaxi()
{
    if (!bDriving && !NearTaxi()) { Announce(TEXT("Find the yellow taxi at Broadway  [7]")); return; }
    auto* Car = Cars[0].Get();
    DriveSpeed = 0;
    WheelAngle = 0;
    if (!bDriving)
    {
        bDriving = true;
        GetCharacterMovement()->StopMovementImmediately();
        GetCharacterMovement()->DisableMovement();
        SetActorEnableCollision(false);
        SetActorLocationAndRotation(TaxiPoint()+FVector(0,0,90), Car->GetActorRotation());
        GetController()->SetControlRotation(FRotator(-13,GetActorRotation().Yaw,0));
        SetView();
        Announce(Borrowed36==INDEX_NONE ? TEXT("Broadway cab   /   W to accelerate") :
            TEXT("West 113th    /    W to accelerate    T to exit"));
    }
    else
    {
        FVector Door = TaxiPoint() + Car->GetActorRightVector() * 198;
        if (Game->District.Enabled()) Door.Z=Game->District.Height(Door.X,Door.Y);
        SetActorLocation(Door + FVector(0,0,112));
        bDriving = false;
        Park36();
        SetDrone(false);
        Announce(TEXT("Parked"));
    }
}

#include "Chassis53.inl"

void AVisitor::Drive(APlayerController* PC, float Dt)
{
    auto* Car = Cars[0].Get();
    auto Axis = [&](FKey Positive, FKey Negative)
    {
        return float(PC->IsInputKeyDown(Positive)) - float(PC->IsInputKeyDown(Negative));
    };
    float DX=0, DY=0;
    PC->GetInputMouseDelta(DX,DY);
    const bool Brake = Mode37==4 || PC->IsInputKeyDown(EKeys::SpaceBar);
    const float Throttle = Mode37==4 ? 0.f : Axis(EKeys::W, EKeys::S);
    Brake37=Brake || Throttle*DriveSpeed< -10.;
    const float Steer = Mode37==4 ? 0.f : Axis(EKeys::D, EKeys::A);
    FRotator Heading = Car->GetActorRotation();
    if(Game->District.Enabled()&&!Classic53&&(Mode37==3||Mode37==4)){
        Wheels53(Dt,Throttle,Steer,Brake);
        Pilot53(PC,Dt,DX,DY);
        return;
    }
    if (Game->District.Enabled())
    {
        // Integrate about the rear axle in small steps, including at low frame rates.
        for (double Remaining=FMath::Min(.1f,Dt);Remaining>1.e-6;Remaining-=1./60.)
        {
            const double Step=FMath::Min(Remaining,1./60.);
            const double V=DriveSpeed*.01;
            const bool Stop=Brake || Throttle*V<-.05;
            const double Drag=.31+.029*FMath::Abs(V)+.005*V*V;
            const double A=Stop ? -FMath::Sign(V)*(Brake?10.5:7.7) : Throttle*(Throttle>0?4.25:3.3)-FMath::Sign(V)*Drag;
            double Speed=FMath::Clamp(V+A*Step,-5.1,18.3);
            if ((Stop || Throttle==0) && Speed*V<=0) Speed=0;
            const double Lock=.575/(1+.0047*Speed*Speed);
            WheelAngle+=(Steer*Lock-WheelAngle)*FMath::Min(1.,Step*(Steer==0?10.:6.8));
            const double Turn=FMath::RadiansToDegrees(Speed*FMath::Tan(double(WheelAngle))*Step/2.91);
            const auto Forward=[](double Yaw){ return FRotator(0,Yaw,0).Vector(); };
            const double Yaw=Heading.Yaw+Turn;
            const FVector P=TaxiPoint()+Forward(Heading.Yaw+Turn*.5)*Speed*100.*Step+
                            143.*(Forward(Yaw)-Forward(Heading.Yaw));
            if (!Game->District.Room(P,Yaw) || !TrafficClear(0,P,Yaw)) { DriveSpeed=0; break; }
            DriveSpeed=Speed*100.;
            Spin36(Speed*Step);
            const auto Pose=Game->District.Pose(P,Yaw);
            Car->SetActorTransform(Pose);
            Heading=Pose.Rotator();
            SetActorLocationAndRotation(Pose.GetLocation()+FVector(0,0,90),FRotator(0,Yaw,0));
        }
    }
    else
    {
    const float Target = Brake ? 0 : Throttle * (Throttle > 0 ? 1650 : 530);
    DriveSpeed = FMath::FInterpConstantTo(DriveSpeed, Target, Dt, Brake ? 1550 : Throttle == 0 ? 230 : 520);
    const float AngularSpeed = 115 * FMath::Clamp(DriveSpeed/660.f,-1.f,1.f);
    Heading.Yaw += Steer * Dt * AngularSpeed;
    const FVector Pos = TaxiPoint() + Heading.Vector() * DriveSpeed * Dt;
    bool Allowed = true;
    for (double X : {-211.,211.})
        for (double Y : {-85.,85.})
            Allowed &= InStreet(Pos + Heading.RotateVector(FVector(X,Y,0)));
    if (Allowed)
    {
        Car->SetActorLocationAndRotation(Pos,Heading);
        SetActorLocationAndRotation(Pos+FVector(0,0,90),Heading);
    }
    else DriveSpeed = 0;
    }
    auto Look = PC->GetControlRotation();
    if (FMath::Abs(DX)+FMath::Abs(DY) > .02)
    {
        Look.Yaw += DX * .18;
        Look.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch) + DY*.18, -65., 15.);
    }
    else Look = FMath::RInterpTo(Look, FRotator(bFirstPerson ? Heading.Pitch-3. : -13., Heading.Yaw, 0), Dt, 4);
    PC->SetControlRotation(Look);
}

#include "Gauges53.inl"
