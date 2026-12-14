#pragma once
#include "Components/SceneCaptureComponentCube.h"
#include "Engine/TextureRenderTargetCube.h"
#include "TimerManager.h"

namespace
{
// Butler's north elevation. The metre model in butler_exterior.py has already
// been transformed by butler_axis.py and the reading-room reveal pass. X here
// points up campus and all distances are centimetres in the native game.
struct FButler47
{
    AActor* Owner;
    UMaterialInstanceDynamic* Rock=nullptr;
    UMaterialInstanceDynamic* Sash=nullptr;
    UMaterialInstanceDynamic* Lights=nullptr;
    UMaterialInstanceDynamic* Screen=nullptr;
    UMaterialInstanceDynamic* Ink=nullptr;
    UMaterialInstanceDynamic* Brass=nullptr;
    enum ESurface { Off, Stone, Aged, Trim, Foot, Iron, Gold, Opening, Overlight, Clear, Entry };
    ESurface Mode=Off;
    bool Active=false, Front=false, Flute=false, Plinth=false;
    int32 Shafts=0, Bays=0, Blocks=0, Dressed=0;
    double Station=0.;
    FVector Along=FVector::YAxisVector, Down=FVector::UpVector;
    FLinearColor Base=FLinearColor::White;
    struct FEdge { FVector P,Q; };
    using FContour=TMap<uint64,FEdge>;
    FContour Frieze, Transom;

    FButler47(AActor* Site,bool Enabled) : Owner(Site)
    {
        if(!Enabled)return;
        auto* StoneMaterial=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Plaza46/M_Mineral46.M_Mineral46"));
        if(!StoneMaterial)return;
        Rock=UMaterialInstanceDynamic::Create(StoneMaterial,Site);
    }

    void Select(const FString& Name,const FString& Mat,bool Solid,UMaterialInstanceDynamic*& Shader)
    {
        Active=false;
        if(!Rock)return;
        Front=Name==TEXT("Butler • Colonnade");
        // Ray tests through the entry resolve to the backs and spines of
        // the existing stacks. Some reused window material labels, causing
        // them to reflect the plaza sky even well inside the building.
        const bool Lobby=Name==TEXT("Butler Library • Level 2");
        if(Lobby && (Mat==TEXT("Glass0") || Mat==TEXT("GlassGold")))
        {
            Shader=FCampusSurface::Create(Owner,TEXT("Columbia_LeadGlass"),
                Mat==TEXT("Glass0")?FColor(53,81,97):FColor(163,136,105),true).Shader;
            Shader->SetScalarParameterValue(TEXT("Roughness"),.66f);
            Shader->SetScalarParameterValue(TEXT("Metalness"),.023f);
            Shader->SetScalarParameterValue(TEXT("Reflectance"),0.f);
            Mode=Entry;
            Active=true;
            return;
        }
        if((Lobby&&(Mat==TEXT("Terrazzo")||Mat==TEXT("Panel")||Mat==TEXT("Limestone")||
               Mat==TEXT("Oak")||Mat==TEXT("Ivory")||Mat==TEXT("WalnutWood")||
               Mat==TEXT("BrickClaret")||Mat==TEXT("Bark")||Mat==TEXT("CopperDark")))||
           (Name==TEXT("Butler Library • Level 3")&&Mat==TEXT("Floor")))
        {
            Mode=Entry;
            Active=true;
            return;
        }
        const bool Reveal=Name==TEXT("Butler Library • Reveals");
        const bool ClearBay=Name==TEXT("Butler Library • Through glass");
        if(!Front&&!Reveal&&!ClearBay&&Name!=TEXT("Butler Library • Facade"))return;
        if(Mat==TEXT("Columbia_IndianaLimestone")||Mat==TEXT("Limestone"))Mode=Stone;
        else if(Mat==TEXT("Columbia_AgedLimestone"))Mode=Aged;
        else if(Mat==TEXT("Columbia_Marble"))Mode=Trim;
        else if(Mat==TEXT("Columbia_Granite"))Mode=Foot;
        else if(ClearBay && Mat==TEXT("District glazing"))
        {
            // Keep the clear material and the actual room behind all 15 bays.
            if(!Screen)
            {
                if(auto* GlassBase=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Field47/M_Butler47.M_Butler47")))
                    Screen=UMaterialInstanceDynamic::Create(GlassBase,Owner);
                else Screen=FCampusSurface::Create(Owner,Mat,FColor(81,97,110),true).Shader;
            }
            Mode=Clear;
            Shader=Screen;
        }
        else if(Mat.StartsWith(TEXT("Glass"))||Mat==TEXT("Columbia_LeadGlass")||Mat==TEXT("Columbia_Reflections"))
        {
            // The short panes above the see-through bays are sheltered by
            // the soffit. The other sashes on the front see the full lawn.
            UMaterialInstanceDynamic*& Pane=Reveal?Lights:Sash;
            if(!Pane)
            {
                Pane=FCampusSurface::Create(Owner,TEXT("Columbia_LeadGlass"),
                    Reveal?FColor(37,43,51):FColor(53,67,79),true).Shader;
                Pane->SetScalarParameterValue(TEXT("Roughness"),Reveal?.24f:.137f);
                Pane->SetScalarParameterValue(TEXT("Metalness"),.31f);
            }
            Shader=Pane;
            Mode=Reveal?Overlight:Opening;
        }
        else if(Front && Mat==TEXT("Columbia_Iron")&&!Solid){Mode=Iron;Ink=Shader;}
        else if(Front && Mat==TEXT("Columbia_Gilt")){Mode=Gold;Brass=Shader;}
        else return;
        if(Mode>=Stone&&Mode<=Foot)Shader=Rock;
        Active=true;
    }

    // Each exported letter is a set of coplanar triangles. Cancel shared
    // edges, including the ones between serif stems, before returning the
    // remaining edges to the face of the backing slab or the metal plaque.
    static void Boundary(FContour& Edges,FVector P,FVector Q)
    {
        auto ID=[](const FVector& A)->uint32
        {
            return (uint32(FMath::RoundToInt(A.Y*10.)+32768)<<16) | uint32(FMath::RoundToInt(A.Z*10.));
        };
        const uint32 I=ID(P),J=ID(Q);
        if(I==J)return;
        const uint64 K=(uint64(FMath::Min(I,J))<<32)|FMath::Max(I,J);
        if(!Edges.Remove(K))Edges.Add(K,FEdge{P,Q});
    }

    void Begin(const FVector& A,const FVector& B,const FVector& C,const FVector& N,const FVector& U)
    {
        if(Mode==Entry)return;
        if(Mode==Opening||Mode==Overlight||Mode==Clear)
        {
            if(Mode==Clear)++Bays;
            return;
        }
        if(Mode==Iron||Mode==Gold)
        {
            const bool Sign=Mode==Gold;
            const double Plane=Sign?-10515.6:-10523.1;
            if(N.X>.999 && FMath::Abs(A.X-Plane)<.02 && FMath::Abs(B.X-Plane)<.02 &&
               FMath::Abs(C.X-Plane)<.02 && (Sign?(A.Z>375.&&A.Z<465.):(A.Z>1860.&&A.Z<1950.)))
            {
                FContour& Edges=Sign?Transom:Frieze;
                Boundary(Edges,A,B);
                Boundary(Edges,B,C);
                Boundary(Edges,C,A);
            }
            return;
        }
        ++Dressed;
        Along=U;
        Down=N^U;
        const FVector Mid=(A+B+C)/3.;
        const double Rise=FMath::Max3(A.Z,B.Z,C.Z)-FMath::Min3(A.Z,B.Z,C.Z);
        Plinth=Plinth||(Front&&Mode==Stone&&N.X>.999&&FMath::Abs(Mid.X+10553.4)<.02&&Rise>340.);
        Flute=Front&&Mode==Stone&&Mid.X>-10700.&&Mid.X<-10560.&&
            FMath::Abs(Mid.Y)<2470.&&Mid.Z>830.&&Mid.Z<1696.&&Rise>300.&&Rise<520.;
        if(Flute)
        {
            ++Shafts;
            Station=(FMath::FloorToDouble(Mid.Y/361.)+.5)*361.;
        }
        FColor Tint(185,177,161);
        if(Mode==Aged)Tint=FColor(141,134,122);
        if(Mode==Trim)Tint=FColor(197,190,176);
        if(Mode==Foot)Tint=FColor(139,131,120);
        // Sheltered limestone collects less skylight than the colonnade.
        const double Pocket=Front&&Mid.Z>780.&&Mid.Z<1760.&&FMath::Abs(Mid.Y)<2708.?
            FMath::SmoothStep(10601.,10768.,-Mid.X):0.;
        const double Overhang=FMath::Max(-N.Z,0.);
        Base=FLinearColor::FromSRGBColor(Tint)*float((1.-.37*Pocket)*(1.-.265*Overhang));
    }

    void Vertex(FProcMeshVertex& V) const
    {
        const FVector& P=V.Position;
        if(Mode==Entry)
        {
            if(P.Z<405.)
            {
                const double Distance=FMath::Max(0.,-P.X-10540.);
                const double Spill=1./(1.+FMath::Square(Distance/468.));
                const double Shade=(.066+.179*Spill)*(P.Z>398.?.74:1.);
                V.Color=FLinearColor(float(Shade),float(Shade*.95),float(Shade*.89)).ToFColor(false);
            }
            return;
        }
        if(Mode==Clear)
        {
            const double Bay=FMath::RoundToDouble(P.Y/361.);
            V.UV1=FVector2D(Bay*3.+1.5+(P.Y-Bay*361.)*3./278.,(P.Z-997.)/74.53);
            return;
        }
        if(Mode<Stone||Mode>Foot)return;
        const double H=P.Z;
        double Exposure=1.;
        if(Flute)
        {
            // A 24-flute Ionic shaft with entasis already exists. Integrate
            // recess darkening across its measured crest and trough rings.
            const double T=FMath::Clamp((H-830.)/865.4,0.,1.);
            const double R=65.8*(1.-.103*T+.023*FMath::Sin(UE_DOUBLE_PI*T));
            const double D=FMath::Sqrt(FMath::Square(P.X+10629.8)+FMath::Square(P.Y-Station));
            const double Cavity=FMath::Clamp((R-D)/(.044*R),0.,1.);
            Exposure=(1.-.282*Cavity)*(1.-.108*FMath::Abs(T-.4));
        }
        if(Front)
        {
            // Recesses and sky occlusion under the order, ledges and returns.
            const double Underside=FMath::Min(FMath::Abs(H-1758.),FMath::Abs(H-2004.));
            Exposure*=1.-.248*FMath::Exp(-Underside*.027);
            Exposure*=1.-.185*FMath::Exp(-FMath::Abs(H-783.)*.041);
            Exposure*=1.-.26*FMath::Exp(-FMath::Max(0.,H)*.022);
            if(H<580.&&FMath::Abs(P.Y)<330.)
                Exposure*=1.-.19*FMath::SmoothStep(10500.,10565.,-P.X);
        }
        V.Color=(Base*float(Exposure)).ToFColor(false);
        V.UV0=FVector2D(P|Along,P|Down)*.01;
        if(Flute)
        {
            // Continuous unwrapped grain on the visible front half.
            const double A=FMath::Atan2(P.Y-Station,P.X+10629.8);
            V.UV0=FVector2D(A*.638+Station*.01,-H*.01);
        }
        V.UV1=V.UV0;
        // Use the dressed stone finish with a local height relative to
        // the Butler footing. This keeps unrelated plaza courses off shafts.
        V.UV2=FVector2D(Mode==Foot?2.:7.,H*.01+9.04);
    }

    void Attach(FProcMeshSection& Section,UMaterialInstanceDynamic* Material,bool Shadow) const
    {
        if(!Material||Section.ProcIndexBuffer.IsEmpty())return;
        auto* Part=NewObject<UProceduralMeshComponent>(Owner);
        Part->SetMobility(EComponentMobility::Static);
        Part->SetupAttachment(Owner->GetRootComponent());
        Part->SetCanEverAffectNavigation(false);
        Part->SetCollisionProfileName(TEXT("NoCollision"));
        Part->SetCastShadow(Shadow);
        Part->SetMaterial(0,Material);
        Part->SetProcMeshSection(0,Section);
        Part->RegisterComponent();
    }

    void Returns(const FContour& Edges,UMaterialInstanceDynamic* Material,double Depth) const
    {
        FProcMeshSection Section;
        for(const auto& Item:Edges)
        {
            const FVector P=Item.Value.P,Q=Item.Value.Q;
            const FVector T=(Q-P).GetSafeNormal();
            const FVector N=FVector::XAxisVector^T;
            const FVector In=FVector::XAxisVector*Depth;
            const int32 Start=Section.ProcVertexBuffer.Num();
            for(const FVector& At:{Q,P,P-In,Q-In})
            {
                FProcMeshVertex V;
                V.Position=At;
                V.Color=At.X<P.X?FColor(97,89,83):FColor(223,219,208);
                V.UV0=FVector2D(At|T,At.X)*.01;
                V.Normal=N;
                V.Tangent=FProcMeshTangent(T,false);
                Section.SectionLocalBox+=At;
                Section.ProcVertexBuffer.Add(V);
            }
            for(int32 K:{0,1,2,0,2,3})Section.ProcIndexBuffer.Add(Start+K);
        }
        Attach(Section,Material,true);
    }

    // Follow the same half-bond and course heights as the thin joint lines
    // in the compact export. A light bevel returns each sawn face to its bed.
    // The original wall stays behind the blocks and owns all collision.
    void Course(FProcMeshSection& Section,FRandomStream& R,double X,double Left,double Right,
                double Bottom,double Top,double Span,int32 Rows,bool Wing)
    {
        const double Rise=(Top-Bottom)/Rows;
        for(int32 Row=0;Row<Rows;++Row)
        {
            const double Z0=Bottom+Rise*Row;
            const double Z1=Z0+Rise;
            const double First=Left+((Row&1)?.27:.77)*Span;
            for(double A=First-Span;A<Right;A+=Span)
            {
                const double L=FMath::Max(A,Left);
                const double H=FMath::Min(A+Span,Right);
                if(H-L<3.)continue;
                const double Mid=(L+H)*.5;
                // Darken the return immediately beneath the projecting sill,
                // letting it grade into the lower course rather than a stripe.
                const double Nearest=Wing?(Mid>0.?3476.1:-3476.1):
                    361.*FMath::Clamp(FMath::RoundToDouble(Mid/361.),-7.,7.);
                const double Sill=Wing?199.:207.;
                const double Warm=R.FRandRange(-.022f,.019f);
                FLinearColor Color=FLinearColor::FromSRGBColor(FColor(185,177,163));
                Color*=FLinearColor(1.f+float(Warm),1.f,1.f-float(Warm));
                Color*=R.FRandRange(.909f,1.072f);
                const FVector2D Phase(R.FRand()*2.,R.FRand()*2.);
                const double Face=X+R.FRandRange(.31f,.43f);
                const int32 Index=Section.ProcVertexBuffer.Num();
                for(int32 Ring=0;Ring<2;++Ring)
                {
                    const double Setback=Ring?.91:0.;
                    const double PX=Ring?Face:X;
                    for(int32 J=0;J<4;++J)
                    {
                        const double Y=J>1?H-Setback:L+Setback;
                        const double Z=(J==1||J==2)?Z1-Setback:Z0+Setback;
                        const double Smudge=FMath::Exp(-FMath::Abs(Z-Sill)*.035)*
                            (1.-FMath::SmoothStep(48.,152.,FMath::Abs(Y-Nearest)));
                        const double Bed=1.-.197*FMath::Exp((Bottom-Z)*.026)-
                            .207*FMath::Exp((Z-Top)*.025)-.238*Smudge;
                        const double Recess=Wing?1.:.81+.19*FMath::SmoothStep(285.,355.,FMath::Abs(Y));
                        FProcMeshVertex V;
                        V.Position=FVector(PX,Y,Z);
                        V.Normal=Ring?FVector::XAxisVector:
                            FVector(1.,J>1?.246:-.246,(J==1||J==2)?.246:-.246).GetSafeNormal();
                        V.Tangent=FProcMeshTangent((V.Normal^FVector::UpVector).GetSafeNormal(),false);
                        V.UV1=FVector2D(-Y,-Z)*.01;
                        V.UV0=V.UV1+Phase;
                        V.UV2=FVector2D(7.,(Z-Bottom)*.01+9.08);
                        V.Color=(Color*float(Bed*Recess*(Ring?1.:.485))).ToFColor(false);
                        Section.SectionLocalBox+=V.Position;
                        Section.ProcVertexBuffer.Add(V);
                    }
                }
                for(int32 K=0;K<4;++K)
                {
                    const int32 Next=(K+1)%4;
                    for(int32 J:{K,Next,Next+4,K,Next+4,K+4})Section.ProcIndexBuffer.Add(Index+J);
                }
                for(int32 J:{4,5,6,4,6,7})Section.ProcIndexBuffer.Add(Index+J);
                ++Blocks;
            }
        }
    }

    void Reflect(TArray<UMaterialInstanceDynamic*>& Glass,TArray<float>& Strength) const
    {
        if(!FApp::CanEverRender()||!Sash||!Lights||!Screen)return;
        // The existing shared environment is captured at Low, looking from
        // the opposite side of College Walk. Capture the lawn from Butler's
        // north apron once, ahead of the lanterns, then let Light39 scale
        // the three optical finishes with the same game clock.
        auto* Cube=NewObject<UTextureRenderTargetCube>(Owner);
        Cube->bHDR=true;
        Cube->bAutoGenerateMips=false;
        Cube->InitAutoFormat(512);
        Cube->UpdateResourceImmediate(true);
        auto* Eye=NewObject<USceneCaptureComponentCube>(Owner);
        Eye->bCaptureEveryFrame=false;
        Eye->bCaptureOnMovement=false;
        Eye->TextureTarget=Cube;
        Eye->CaptureSource=SCS_SceneColorHDR;
        Eye->SetWorldLocation(FVector(-10280.,0.,444.));
        Eye->RegisterComponent();
        TArray<TWeakObjectPtr<UMaterialInstanceDynamic>> Targets;
        auto Include=[&](UMaterialInstanceDynamic* Pane,float Reflectance)
        {
            Targets.Add(Pane);
            Glass.Add(Pane);
            Strength.Add(Reflectance);
            Pane->SetScalarParameterValue(TEXT("Reflectance"),Reflectance);
        };
        Include(Sash,.415f);
        Include(Lights,.121f);
        Include(Screen,.217f);
        FTimerHandle Capture;
        Owner->GetWorld()->GetTimerManager().SetTimer(Capture,
            FTimerDelegate::CreateWeakLambda(Eye,[Eye,Targets]()
            {
                Eye->CaptureScene();
                for(const auto& Target:Targets)
                    if(Target.IsValid())Target->SetTextureParameterValue(TEXT("Environment"),Eye->TextureTarget);
                UE_LOG(LogTemp,Display,TEXT("Butler47 lawn reflection sampled, finishes=%d"),Targets.Num());
            }),.43f,false);
    }

    void Finish(TArray<UMaterialInstanceDynamic*>& Glass,TArray<float>& Strength)
    {
        if(!Rock||!Dressed)return;
        if(Plinth&&Shafts==6720)
        {
            FProcMeshSection Section;
            FRandomStream R(1935);
            for(double S:{-1.,1.})
            {
                Course(Section,R,-10551.05,S*1623.-1330.35,S*1623.+1330.35,101.9,697.4,180.8,9,false);
                Course(Section,R,-10740.23,S*3476.1-522.45,S*3476.1+522.45,88.,730.9,177.3,9,true);
            }
            Attach(Section,Rock,false);
        }
        Returns(Frieze,Ink,2.31);
        Returns(Transom,Brass,1.42);
        Reflect(Glass,Strength);
        UE_LOG(LogTemp,Display,TEXT("Butler47 dressed=%d shaft faces=%d north blocks=%d clear bays=%d frieze edges=%d title edges=%d"),
            Dressed,Shafts,Blocks,Bays/2,Frieze.Num(),Transom.Num());
    }
};
}
