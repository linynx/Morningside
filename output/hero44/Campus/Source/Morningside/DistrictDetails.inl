// Included in Campus.cpp so the RapidJSON implementation stays local to the importer.
// Keep static, non-blocking details in instanced batches to avoid per-tree actors.
namespace
{
bool MallTree50(double N,double E)
{
    return (N>-54400.&&N< -42400.&&E>-17700.&&E< -11100.)||
        (N>-5200.&&N<14400.&&E>-16000.&&E< -12100.);
}
bool AddDistrictDetails(AActor* Site, const RValue& Data, const FSurveyRoads& Roads,
                        const TMap<FString,FCampusSurface>& Materials,ACampusGameMode* World39,bool Broadway,bool Amsterdam52)
{
    if (!Data.IsObject() || !Data.HasMember("trees") || !Data["trees"].IsArray() ||
        !Data.HasMember("objects") || !Data["objects"].IsArray()) return false;
    struct FBatch
    {
        UStaticMesh* Mesh=nullptr;
        UMaterialInterface* Shader=nullptr;
        TArray<FTransform> Instances;
    };
    TMap<FString,FBatch> Sets;
    auto* Plane=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Plane.Plane"));
    auto* Beam=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube"));
    auto* Pipe=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    if (!Plane || !Beam || !Pipe) return false;
    auto Add=[&](UStaticMesh* Shape,const FString& Material,const FVector& P,const FVector& Size,const FRotator& Facing)
    {
        const FString Key=Shape->GetName()+Material;
        auto& Batch=Sets.FindOrAdd(Key);
        Batch.Mesh=Shape;
        Batch.Shader=Materials.FindRef(Material).Shader;
        Batch.Instances.Emplace(Facing,P,Size/100.);
    };
    FRandomStream Random(116120);
    for (const auto& T:Data["trees"].GetArray())
    {
        if (!T.IsArray() || T.Size()!=6) return false;
        for (const auto& Entry:T.GetArray()) if (!Entry.IsNumber()) return false;
        const FVector Foot=ToWorld(T[0].GetDouble(),T[1].GetDouble(),T[2].GetDouble());
    if(FSurveyRoads::Park38(Foot.X,Foot.Y))continue;
        if(Broadway&&MallTree50(Foot.X,Foot.Y))
        {
            // Preserve the established random stream for all other streets.
            for(int32 Skip50=0;Skip50<119;++Skip50)Random.FRand();
            continue;
        }
        const double H=T[3].GetDouble()*100., R=T[4].GetDouble()*100.;
        const double Width=FMath::Clamp(H*.035,14.,61.);
        Add(Pipe,TEXT("Bark"),Foot+FVector(0,0,H*.29-8),{Width,Width,H*.58+16},FRotator::ZeroRotator);
        for (int32 K=0;K<3;++K)
        {
            const double Angle=K*120.+Random.FRandRange(0,58);
            const FVector Start=Foot+FVector(0,0,H*Random.FRandRange(.26f,.38f));
            const FVector End=Foot+FRotator(0,Angle,0).Vector()*R*.48+FVector(0,0,H*.64);
            Add(Beam,TEXT("Bark"),(Start+End)*.5,{(End-Start).Size(),Width*.45,Width*.45},(End-Start).Rotation());
        }
        const int32 Tone=FMath::Clamp(int32(T[5].GetDouble()),0,6);
        const FString Leaf=FString::Printf(TEXT("Leaf%d"),Tone);
        const FVector Crown=Foot+FVector(0,0,H*.7);
        for (int32 K=0;K<22;++K)
        {
            const double Az=K*137.508+Random.FRandRange(-9,9);
            const double Vertical=(K+.5)/11.-1.;
            const double Radius=R*FMath::Sqrt(1.-Vertical*Vertical)*Random.FRandRange(.25f,.7f);
            const FVector Center=Crown+FRotator(0,Az,0).Vector()*Radius+FVector(0,0,H*.20*Vertical);
            const double D=R*Random.FRandRange(.9f,1.48f);
            Add(Plane,Leaf,Center,{D,D,100.},FRotator(Random.FRandRange(20,86),Az,Random.FRandRange(-30,30)));
        }
    }
    for (const auto& Obj:Data["objects"].GetArray())
    {
        if (!Obj.IsArray() || Obj.Size()!=4 || !Obj[0].IsString() || !Obj[1].IsNumber() ||
            !Obj[2].IsNumber() || !Obj[3].IsNumber()) return false;
        const FString Tag=UTF8_TO_TCHAR(Obj[0].GetString());
        FVector P=ToWorld(Obj[1].GetDouble(),Obj[2].GetDouble(),0.);
        if(Broadway&&P.X>=-53000.&&P.X<=-44900.&&P.Y>=-16500.&&P.Y<=-11000.&&
           (Tag==TEXT("bus_stop")||Tag==TEXT("post_box")))continue;
        if(Broadway&&P.X>=-50900.&&P.X<=-47100.&&P.Y>=-16600.&&P.Y<=-11800.&&
            (Tag==TEXT("street_lamp")||Tag==TEXT("signal")))continue;
        if(Broadway&&P.Y>=-16500.&&P.Y<=-12000.&&
           (((P.X>=-2300.&&P.X<=1750.)||(P.X>=9650.&&P.X<=10750.))&&
            (Tag==TEXT("street_lamp")||Tag==TEXT("signal"))))continue;
        if(Broadway&&P.X>=-4100.&&P.X<=-1800.&&P.Y>=-16500.&&P.Y<=-12000.&&Tag==TEXT("bus_stop"))continue;
        if(Amsterdam52&&P.X>=-18200.&&P.X<=-15500.&&P.Y>=11620.&&P.Y<=14900.&&
           (Tag==TEXT("street_lamp")||Tag==TEXT("signal")))continue;
        if(Tag==TEXT("bench")&&FSurveyRoads::Park38(P.X,P.Y))continue;
        P.Z=Roads.Height(P.X,P.Y);
        const FRotator Rot(0,90.-FMath::RadiansToDegrees(Obj[3].GetDouble()),0);
        auto Part=[&](FVector Offset,FVector Size,const TCHAR* Surface,bool Round=false)
        {
            Add(Round?Pipe:Beam,Surface,P+Rot.RotateVector(Offset),Size,Rot);
        };
        if (Tag==TEXT("bench"))
        {
            for (int Sign:{-1,1}) Part({71.*Sign,0,22},{8,46,45},TEXT("Steel"));
            for (int K=-2;K<=2;++K) Part({0,K*10.,45},{180,8,5},TEXT("Oak"));
            for (int K=0;K<3;++K) Part({0,24.,56.+12*K},{180,4,10},TEXT("Oak"));
            for (int Sign:{-1,1}) Part({71.*Sign,25,51},{5,6,64},TEXT("Steel"));
        }
        else if (Tag==TEXT("bicycle_parking"))
        {
            for (double A:{-56.,0.,56.})
            {
                for (double B:{-34.,34.}) Part({A,B,39},{5,5,80},TEXT("Metal"),true);
                Part({A,0,78},{5,72,5},TEXT("Metal"));
            }
        }
        else if (Tag==TEXT("post_box") || Tag==TEXT("waste_basket"))
        {
            const bool Mail=Tag==TEXT("post_box");
            Part({0,0,52},{54,51,104},Mail?TEXT("Indigo"):TEXT("Steel"),!Mail);
            Part({0,0,95},{57,54,9},TEXT("Ink"),!Mail);
            if (Mail) Part({0,26,77},{35,2,16},TEXT("Ivory"));
        }
        else
        {
            const bool Lamp=Tag==TEXT("street_lamp"), Light=Tag==TEXT("signal");
            const double H=Lamp?680.:Light?370.:318.;
            Part({0,0,H/2},{12,12,H},TEXT("Steel"),true);
            Part({0,0,26},{22,22,55},TEXT("Metal"),true);
            if (Lamp)
            {
                Part({0,72,H},{8,152,9},TEXT("Steel"));
                Part({0,138,H-5},{43,67,14},TEXT("Metal"));
                Part({0,138,H-14},{38,59,6},TEXT("Lamp"));
                World39->Register39(P+Rot.RotateVector(FVector(0,138,H-24)),0);
            }
            else if (Light)
            {
                Part({0,17,H-45},{36,30,95},TEXT("Columbia_Gilt"));
                for (int I=0;I<3;++I) Part({0,34,H-17-I*27},{24,6,24},I?TEXT("Ink"):TEXT("BrickRed"));
            }
            else
            {
                Part({0,7,H-35},{51,4,73},TEXT("Ivory"));
                Part({0,10,H-18},{47,3,32},TEXT("Indigo"));
            }
        }
    }
    // Primary avenue paint in survey coordinates. Stations and lane widths
    // mirror web/dist/terrain.js, with short pieces following the road grade.
    const double Stops[]={-334.9,-320.2,-255.3,-240.5,-175.2,-160.6,-95.4,-81.5,
        -13.95,9.92,155.4,170.,304.8,329.4,394.86,409.6,472.5};
    int32 Markings=0;
    auto Stripe=[&](double East,double North,double W,double L,const TCHAR* Paint)
    {
        const double U=North*100., V=East*100.;
        if(Broadway&&U<14400.&&V<0.)return;
        if(Amsterdam52&&U>-23600.&&U< -7900.&&V>11800.&&V<15800.)return;
        if (!Roads.Paved(U,V) || !Roads.Paved(U+50.*L,V) || !Roads.Paved(U-50.*L,V)) return;
        const double Front=Roads.Height(U+50.*L,V), Back=Roads.Height(U-50.*L,V);
        const double Left=Roads.Height(U,V-50.*W), Right=Roads.Height(U,V+50.*W);
        const double Base=Roads.Height(U,V);
        if (FMath::Abs(Front-Back)>18*L || FMath::Abs(Right-Left)>18*W) return;
        Add(Beam,Paint,FVector(U,V,Base+1.9),{L*100.,W*100.,1.},
            FRotator(FMath::RadiansToDegrees(FMath::Atan2(Front-Back,100.*L)),0.,
            FMath::RadiansToDegrees(FMath::Atan2(Left-Right,100.*W))));
        ++Markings;
    };
    for (double East:{-150.,-132.,133.})
    {
        const bool Amsterdam=East>0.;
        TArray<double> Stations;
        Stations.Append(Stops,UE_ARRAY_COUNT(Stops));
        if (Amsterdam) Stations.Append({95.56,233.66,249.88});
        else Stations.Append({103.1,236.8,250.1});
        for (double Crossing:Stations)
        {
            const int32 Count=Amsterdam?7:5;
            for (int32 I=-Count;I<=Count;++I)
                for (int32 J=-1;J<=1;++J)
                    Stripe(East+1.08*I,Crossing+1.04*J,.572,1.04,TEXT("RoadPaint"));
        }
        for (int32 K=-360;K<500;++K)
        {
            const double Y=K+.5;
            bool Clear=true;
            for (double Cross:Stations) if (FMath::Abs(Y-Cross)<2.1) Clear=false;
            for (double J:{-328.3,-248.4,-168.2,317.4,401.8,-88.1})
                if (FMath::Abs(Y-J)<8.5) Clear=false;
            if (Amsterdam && (FMath::Abs(Y+2)<8.5 || FMath::Abs(Y-162.6)<8.5 || FMath::Abs(Y-242.4)<8.5)) Clear=false;
            if (!Clear) continue;
            for (int S:{-1,1})
            {
                Stripe(East+S*(Amsterdam?7.84:5.5),Y,.128,1.,TEXT("RoadPaint"));
                if (Amsterdam) Stripe(East+S*.16,Y,.096,1.,TEXT("Columbia_Gilt"));
            }
            if (!Amsterdam && (K+360)%9==2) Stripe(East,Y,.15,3.46,TEXT("RoadPaint"));
        }
    }
    UE_LOG(LogTemp,Display,TEXT("District: %d road paint instances aligned to the avenues"),Markings);
    int32 Total=0;
    for (const auto& Pair:Sets)
    {
        const auto& Batch=Pair.Value;
        if (!Batch.Shader) return false;
        auto* Parts=NewObject<UInstancedStaticMeshComponent>(Site);
        Parts->SetupAttachment(Site->GetRootComponent());
        Parts->SetMobility(EComponentMobility::Static);
        Parts->SetStaticMesh(Batch.Mesh);
        Parts->SetMaterial(0,Batch.Shader);
        Parts->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Parts->SetCanEverAffectNavigation(false);
        Parts->AddInstances(Batch.Instances,false,false,false);
        Parts->RegisterComponent();
        Total+=Batch.Instances.Num();
    }
    UE_LOG(LogTemp,Display,TEXT("District: %u trees, %u objects | %d instances in %d batches"),
           Data["trees"].Size(),Data["objects"].Size(),Total,Sets.Num());
    return true;
}
}
