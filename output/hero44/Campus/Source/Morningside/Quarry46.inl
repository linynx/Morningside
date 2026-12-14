#pragma once

// Surface coordinates for the Low axis. All face measurements are in cm,
// all four channels arriving at the material are in metres (except the tag).
namespace
{
struct FQuarry46
{
    enum EFinish { Original, Flight, Granite, Wall, Jura, Ashlar, Urn, Trim, Frame=10, Clay };
    UMaterialInstanceDynamic* Stone=nullptr;
    UMaterialInstanceDynamic* Brick=nullptr;
    EFinish Material=Original, Face=Original;
    FLinearColor Dye, Colour;
    FVector2D Phase;
    FVector Axis, Down;
    double MinX=0.,Left=0.,Right=0.,MaxZ=0.;
    int32 Kind=0, Blocks[4]={},StoneFaces=0,BrickFaces=0;
    bool Plaza=false;

    FQuarry46(AActor* Site,bool Active)
    {
        if(!Active)return;
        auto* A=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Plaza46/M_Mineral46.M_Mineral46"));
        auto* B=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Plaza46/M_Pine46.M_Pine46"));
        if(!A||!B)return;
        Stone=UMaterialInstanceDynamic::Create(A,Site);
        Brick=UMaterialInstanceDynamic::Create(B,Site);
    }

    void Apply(UMaterialInstanceDynamic*& Shader,EFinish Id,FColor Tint)
    {
        Material=Id;
        Dye=FLinearColor::FromSRGBColor(Tint);
        Shader=Id>=Frame?Brick:Stone;
    }

    void Select(const FString& Name,const FString& Key,bool Solid, UMaterialInstanceDynamic*& Shader)
    {
        Material=Original;
        if(!Stone)return;
        if(Name==TEXT("Ground • Low Plaza"))
        {
            Plaza=true;
            if(Key==TEXT("Sand"))Apply(Shader,Jura,{174,165,151});
            else if(Key==TEXT("Granite"))Apply(Shader,Granite,{153,135,119});
            else if(Key==TEXT("Path"))Apply(Shader,Frame,FColor::White);
            else if(Key==TEXT("Pavers"))Apply(Shader,Clay,FColor::White);
        }
        else if(Name==TEXT("Low • Granite flights"))
        {
            if(Key==TEXT("Pavers"))Apply(Shader,Clay,FColor::White);
            if(Key.StartsWith(TEXT("Flight granite ")))
            {
                const bool Bedding=Key==TEXT("Flight granite 104");
                Apply(Shader,(Solid||Bedding)?Granite:Flight,Bedding?FColor(75,67,60):FColor(148,138,124));
            }
        }
        else if(Name==TEXT("Ground • Terraces"))
        {
            if(Key==TEXT("CutStone"))Apply(Shader,Wall,{159,146,132});
            if(Key==TEXT("Pavers")&&Solid)Apply(Shader,Clay,FColor::White);
        }
        else if(Name==TEXT("Low • Rotunda and portico"))
        {
            if(Key==TEXT("Columbia_IndianaLimestone"))Apply(Shader,Ashlar,{186,174,158});
            if(Key==TEXT("Columbia_AgedLimestone"))Apply(Shader,Ashlar,{155,145,132});
            if(Key==TEXT("Columbia_Marble"))Apply(Shader,Trim,{206,196,183});
            if(Key==TEXT("Columbia_Granite"))Apply(Shader,Granite,{145,134,125});
            if(Key==TEXT("Band")||Key==TEXT("Ivory")||Key==TEXT("Sand"))Apply(Shader,Trim,{176,164,151});
        }
        else if(Name==TEXT("Low • Pink urns"))
        {
            Apply(Shader,Urn,Key==TEXT("Urn shadow")?FColor(138,114,100):FColor(189,164,145));
        }
        else if(Name==TEXT("Ground • Granite flights"))
        {
            if(Key==TEXT("Stony rose")||Key==TEXT("CutStone")||Key==TEXT("Sand")||Key==TEXT("Mortar"))
                Apply(Shader,Granite,Key==TEXT("Stony rose")?FColor(156,134,120):FColor(156,144,128));
            if(Key.StartsWith(TEXT("Jura")))Apply(Shader,Trim,{176,162,143});
        }
        else if(Name==TEXT("Low garden • stone benches")||Name==TEXT("Garden • Plaza seating"))
            Apply(Shader,Trim,{182,172,154});
    }

    void Begin(const FVector& A,const FVector& B,const FVector& C,const FVector& N,const FVector& U)
    {
        Face=Material;
        Colour=Dye;
        Kind=0;
        if(Face>=Frame)++BrickFaces; else ++StoneFaces;
        const bool Flat=FMath::Abs(N.Z)>.94;
        Axis=Flat?FVector::YAxisVector:U;
        Down=Flat?-FVector::XAxisVector:N^U;
        if(Face==Wall && FMath::Abs(N.Z)>.10)Face=Granite;
        if(Face==Ashlar && (FMath::Abs(N.Z)>.05 || (A.X<7320. && A.Z<1980.)))Face=Trim;
        if(Face!=Flight)return;
        MinX=FMath::Min3(A.X,B.X,C.X);
        Left=FMath::Min3(A.Y,B.Y,C.Y);
        Right=FMath::Max3(A.Y,B.Y,C.Y);
        MaxZ=FMath::Max3(A.Z,B.Z,C.Z);
        const double Dx=FMath::Max3(A.X,B.X,C.X)-MinX;
        const double Dz=MaxZ-FMath::Min3(A.Z,B.Z,C.Z);
        if(Right-Left>30. && Right-Left<250.)
        {
            if(Dx<.001 && Dz>12. && Dz<13.)Kind=1;
            else if(FMath::Abs(Dx-.8)<.002 && FMath::Abs(Dz-.9)<.002)Kind=2;
            else if(Dz<.001 && Dx>45. && Dx<46.)Kind=3;
        }
        if(!Kind){Face=Granite;return;}
        ++Blocks[Kind];
        // The independent triangle batches share no source vertex indices.
        // Back out the 8 mm chamfer to recover a common physical block ID.
        const int32 Front=FMath::RoundToInt(MinX-(Kind==3?.8:0.));
        FRandomStream R(int32(GetTypeHash(FIntVector(Front,FMath::RoundToInt(Left),FMath::RoundToInt(Right)))));
        Phase={R.FRand()*2.29,R.FRand()*1.87};
        const float Warm=R.FRandRange(-.043f,.043f);
        Colour=FLinearColor::FromSRGBColor(Front>=5820?FColor(158,155,150):FColor(152,144,133));
        Colour*=FLinearColor(1.f+Warm,1.f,1.f-Warm);
        Colour*=R.FRandRange(.857f,1.13f)*(Kind==2?1.115f:Kind==1?.91f:1.f);
        Axis=FVector::YAxisVector;
    }

    void Paint(FProcMeshVertex& V) const
    {
        const FVector& P=V.Position;
        V.Color=Colour.ToFColor(false);
        V.Tangent=FProcMeshTangent((Axis-(V.Normal|Axis)*V.Normal).GetSafeNormal(),false);
        V.UV0=FVector2D(P|Axis,P|Down)*.01;
        V.UV1=V.UV0;
        V.UV2=FVector2D(double(Face),P.Z*.01);
        if(Kind)
        {
            // A single strip across the riser, nosing, and tread. Positive
            // along east, decreasing V towards the rear of the tread.
            const double Y=Kind==1?MaxZ-P.Z:Kind==2?-(P.X-MinX)*1.50519932:MinX-P.X-1.20415946;
            V.UV1={P.Y*.01,Y*.01};
            V.UV0=V.UV1+Phase;
            V.UV3=FVector2D(P.Y-Left,Right-Left)*.01;
        }
        else if(Face==Ashlar||Face==Trim)
        {
            // Place the sheltered columns and back wall in the portico's
            // local skylight occlusion region, independent of the sun.
            const double Recess=FMath::SmoothStep(7090.,7650.,P.X)*(1.-FMath::SmoothStep(7790.,8000.,P.X))*
                FMath::SmoothStep(870.,935.,P.Z)*(1.-FMath::SmoothStep(1900.,2120.,P.Z))*
                (1.-FMath::SmoothStep(1300.,1650.,FMath::Abs(P.Y)));
            V.Color=(Colour*float(1.-.285*Recess)).ToFColor(false);
        }
    }

    // Position letters on the exported triangle underneath their centre
    // instead of using an approximate level plane on the sloping plaza.
    void Inscription(AActor* Site,UMaterialInstanceDynamic* Bronze,const TArray<FVector>& Foundation)
    {
        UE_LOG(LogTemp,Display,TEXT("Plaza46 rock=%d brick=%d risers=%d bevels=%d treads=%d"),
               StoneFaces,BrickFaces,Blocks[1]/2,Blocks[2]/2,Blocks[3]/2);
        if(!Plaza||!Bronze||Foundation.IsEmpty())return;
        TArray<uint8> Data;
        if(!FFileHelper::LoadFileToArray(Data,*(FPaths::ProjectContentDir()/TEXT("Plaza46/Inlay46.bin")))||
           Data.Num()<28||Data.Num()>1024*1024||(Data.Num()-4)%24||FMemory::Memcmp(Data.GetData(),"PL46",4))return;
        auto* Type=NewObject<UProceduralMeshComponent>(Site);
        FProcMeshSection Section;
        for(int32 Pos=4;Pos<Data.Num();Pos+=24)
        {
            const int32 Start=Section.ProcVertexBuffer.Num();
            FVector Points[3];
            for(int J=0;J<3;++J)
            {
                FVector2f Raw;
                FMemory::Memcpy(&Raw,Data.GetData()+Pos+8*J,8);
                FVector P(3495.+100.*Raw.Y,100.*Raw.X,0.);
                bool Inside=false;
                for(int32 K=0;K<Foundation.Num();K+=3)
                {
                    const FVector A=Foundation[K],U=Foundation[K+1]-A,V=Foundation[K+2]-A;
                    const double D=U.X*V.Y-V.X*U.Y;
                    if(FMath::Abs(D)<.001)continue;
                    const double S=((P.X-A.X)*V.Y-(P.Y-A.Y)*V.X)/D;
                    const double T=((P.Y-A.Y)*U.X-(P.X-A.X)*U.Y)/D;
                    if(S<-.00001||T<-.00001||S+T>1.00001)continue;
                    P.Z=A.Z+S*U.Z+T*V.Z+.19;
                    Inside=true;
                    break;
                }
                if(!Inside)return;
                Points[J]=P;
            }
            if(((Points[2]-Points[0])^(Points[1]-Points[0])).Z<0)Swap(Points[1],Points[2]);
            for(const auto& P:Points)
            {
                FProcMeshVertex V;
                V.Position=P;
                V.Normal=FVector(-.0155,0.,1.).GetSafeNormal();
                V.Tangent=FProcMeshTangent(FVector::YAxisVector,false);
                V.Color={140,113,76};
                V.UV0=FVector2D(P.Y,-P.X)*.01;
                Section.SectionLocalBox+=P;
                Section.ProcVertexBuffer.Add(V);
            }
            for(int J:{0,1,2})Section.ProcIndexBuffer.Add(Start+J);
        }
        Type->SetMobility(EComponentMobility::Static);
        Type->SetupAttachment(Site->GetRootComponent());
        Type->SetCanEverAffectNavigation(false);
        Type->SetCollisionProfileName(TEXT("NoCollision"));
        Type->SetCastShadow(false);
        Type->SetMaterial(0,Bronze);
        Type->SetProcMeshSection(0,Section);
        Type->RegisterComponent();
        UE_LOG(LogTemp,Display,TEXT("Plaza46 McKim inlay triangles=%d"),Section.ProcIndexBuffer.Num()/3);
    }
};
}
