// The coordinates in Avenue50.bin are world centimetres. The source
// terrain consists of grid cells. All patch boundaries follow grid edges.
struct FPaving50
{
    TArray<uint8> Rows;
    UMaterialInterface* Shader=nullptr;
    int Removed=0,Facades=0;
    bool Load(const TCHAR* Packet=TEXT("Broadway50/Avenue50.bin"))
    {
        if(!FFileHelper::LoadFileToArray(Rows,*(FPaths::ProjectContentDir()/Packet)))return false;
        uint32 Count=0;
        if(Rows.Num()<8||FMemory::Memcmp(Rows.GetData(),"AV50",4))return false;
        FMemory::Memcpy(&Count,Rows.GetData()+4,4);
        if(!Count||Count%3||Count>800000u||Rows.Num()!=int32(8+Count*20))return false;
        Shader=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Broadway50/M_Paving50.M_Paving50"));
        return Shader!=nullptr;
    }
    bool Inside(FVector P)
    {
        if(P.X<=-54400.||P.X>=14400.)return false;
        const double East=P.X< -42400.?-9600.:P.X< -16200.?-11800.:P.X<1000.?-12200.:-12000.;
        const double West=P.X< -42400.?-19000.:P.X>=-2000.&&P.X<1400.?-22400.:-16400.;
        const bool In=P.Y>West&&P.Y<East;
        if(In)++Removed;
        return In;
    }
    void Make(AActor* Site,FOpening& Cut,const TCHAR* Area=TEXT("Broadway50"))
    {
        FProcMeshSection Deck,Paint;
        auto Emit=[&](FProcMeshSection& Q,bool Solid)
        {
            if(!Q.ProcIndexBuffer.Num())return;
            auto* M=NewObject<UProceduralMeshComponent>(Site);
            M->SetMobility(EComponentMobility::Static);
            M->SetupAttachment(Site->GetRootComponent());
            M->SetCanEverAffectNavigation(false);
            M->bUseComplexAsSimpleCollision=true;
            M->SetCollisionProfileName(Solid?TEXT("BlockAll"):TEXT("NoCollision"));
            Q.bEnableCollision=Solid;
            M->SetCastShadow(Solid);
            M->SetMaterial(0,Shader);
            M->SetProcMeshSection(0,Q);
            M->RegisterComponent();
            Q.Reset();
        };
        // Surface winding in the packet is CCW (east, north). Exchanging
        // north/east already puts it into Unreal's signed triangle order.
        for(int I=8;I<Rows.Num();I+=60)
        {
            float V[3][5];
            FMemory::Memcpy(V,Rows.GetData()+I,60);
            FVector P[3];
            for(int K=0;K<3;++K)P[K]=FVector(V[K][0],V[K][1],V[K][2]);
            const int Type=FMath::RoundToInt(V[0][4]);
            const bool Solid=Type!=4&&Type!=5;
            auto& Q=Solid?Deck:Paint;
            if(Q.ProcIndexBuffer.Num()>67000)Emit(Q,Solid);
            const FVector N=((P[2]-P[0])^(P[1]-P[0])).GetSafeNormal();
            if(N.IsNearlyZero())continue;
            const FVector U=FVector::VectorPlaneProject(FVector::ForwardVector,N).GetSafeNormal();
            static const FColor Shades[]={FColor(88,86,84),FColor(174,169,158),
                FColor(152,148,141),FColor(87,104,48),FColor(228,224,205),FColor(242,181,53),
                FColor(156,76,52),FColor(105,102,96)};
            for(int K=0;K<3;++K)
            {
                FProcMeshVertex Pt;
                Pt.Position=P[K];
                Pt.Normal=N;
                Pt.Tangent=FProcMeshTangent(U.IsNearlyZero()?FVector::RightVector:U,false);
                Pt.Color=FLinearColor::FromSRGBColor(Shades[Type]).ToFColor(false);
                Pt.UV0=FVector2D(P[K].X,P[K].Y)/208.;
                Pt.UV1=FVector2D(V[K][4],V[K][3]);
                Pt.UV2=FVector2D(P[K].Y,-P[K].X)/1104.;
                Q.ProcIndexBuffer.Add(Q.ProcVertexBuffer.Add(Pt));
                Q.SectionLocalBox+=Pt.Position;
            }
            if(Solid)Cut.Clip(Q);
        }
        Emit(Deck,true); Emit(Paint,false);
        UE_LOG(LogTemp,Display,TEXT("%s grade=%d fronts=%d new=%d"),Area,Removed,Facades,(Rows.Num()-8)/60);
    }
};
