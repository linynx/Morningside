// Native through traffic. Fleet36 supplies the same local meshes used by
// the playable cars. Fewer vertices and fixed doors keep the much larger
// number of background cars practical. Units are world centimetres.
struct FBroadway50
{
    static constexpr int32 PerWay=23;
    static constexpr double South=-64200.,North=95000.,Run=North-South;
    struct FShape
    {
        FProcMeshSection Parts[10]; // body, metal, clearcoat, glazing, tail, headlights, four tyres
        FVector Wheels[4];

        // Cluster within one material of one part; preserve separate light
        // housings, hinged panel seams, the four hubs and curved normals.
        template<typename T>
        void Read(const T& Src,int32 Layer,bool Full=false)
        {
            const bool Wheel=Layer>=4&&Layer<=7;
            const int32 Finish=Wheel?Layer+2:Layer==13?4:Layer==12?0:Layer%4;
            if(Wheel)Wheels[Layer-4]=Src.Origin;
            for(int Pass=0; Pass<(Layer==0?2:1); ++Pass)
            {
                FProcMeshSection& Section=Parts[Pass?5:Finish];
                const double Pitch=Pass?3.2:Wheel?6.1:Finish==4?4.:Layer>=8?4.8:7.9;
                const bool Exact=Full||Finish==3;
                const int32 Start=Section.ProcIndexBuffer.Num();
                struct FPoint
                {
                    FVector Position=FVector::ZeroVector,Normal=FVector::ZeroVector;
                    FLinearColor Tint=FLinearColor(0,0,0,0);
                    int32 Count=0,Index=-1;
                };
                TMap<FIntVector,FPoint> Points;
                TArray<int32> Index;
                Index.Init(-1,Src.V.Num());
                for(int32 I=0;I<Src.Id.Num();I+=3)
                {
                    const auto& V=Src.V[Src.Id[I]];
                    const auto& C=Src.C[Src.Id[I]];
                    const bool Lamp=Layer==0&&V.X>167.&&FMath::Abs(V.Y)>20.&&V.Z>32.&&V.Z<101.&&C.R>150&&C.G>174&&C.B>201;
                    if(Lamp!=(Pass!=0))continue;
                    for(int32 J=I;J<I+3;J++)
                    {
                        const int32 K=Src.Id[J];
                        if(Index[K]>=0)continue;
                        const FVector U=Src.V[K];
                        const FIntVector Key=Exact?FIntVector(K,0,0):FIntVector(FMath::RoundToInt(U.X/Pitch),
                            FMath::RoundToInt(U.Y/Pitch),FMath::RoundToInt(U.Z/Pitch));
                        auto& P=Points.FindOrAdd(Key);
                        if(!P.Count)P.Index=Section.ProcVertexBuffer.AddDefaulted();
                        P.Position+=U;
                        // Sheets in the source carry paired, opposite normals.
                        // Averaging both would turn the side panels skyward.
                        const auto Direction=U+(Wheel?FVector::ZeroVector:Src.Origin+FVector(45,0,-60));
                        const bool Outside=(Direction|Src.N[K])>=0.;
                        P.Normal+=(!Exact||Finish==3)&&!Outside?-Src.N[K]:Src.N[K];
                        P.Tint+=Src.C[K].ReinterpretAsLinear();
                        ++P.Count;
                        Index[K]=P.Index;
                    }
                    const int32 A=Index[Src.Id[I]],B=Index[Src.Id[I+1]],D=Index[Src.Id[I+2]];
                    if(A!=B&&A!=D&&B!=D)Section.ProcIndexBuffer.Append({A,B,D});
                }
                for(const auto& Item:Points)
                {
                    const auto& P=Item.Value;
                    auto& V=Section.ProcVertexBuffer[P.Index];
                    V.Position=P.Position/double(P.Count)+(Wheel?FVector::ZeroVector:Src.Origin);
                    V.Normal=P.Normal.GetSafeNormal();
                    if(V.Normal.IsNearlyZero())V.Normal=FVector::UpVector;
                    FVector X,Y;
                    V.Normal.FindBestAxisVectors(X,Y);
                    V.Tangent=FProcMeshTangent(X,false);
                    V.Color=(P.Tint*(1.f/P.Count)).ToFColor(false);
                    Section.SectionLocalBox+=V.Position;
                }
                if(Finish==3)
                {
                    // The player cabin has inside-facing windscreens. The
                    // opaque traffic glazing must face the outside instead.
                    auto& Tri=Section.ProcIndexBuffer;
                    const auto& Vert=Section.ProcVertexBuffer;
                    for(int32 I=Start;I<Tri.Num();I+=3)
                    {
                        const auto& A=Vert[Tri[I]];
                        const auto& B=Vert[Tri[I+1]];
                        const auto& C=Vert[Tri[I+2]];
                        if((((C.Position-A.Position)^(B.Position-A.Position))|A.Normal)<0.)Swap(Tri[I+1],Tri[I+2]);
                    }
                }
            }
        }
    };
    struct FUnit
    {
        AActor* Actor=nullptr;
        UMaterialInstanceDynamic* Paint=nullptr;
        FLinearColor Color=FLinearColor::White;
        int32 Kind=0;
        UMaterialInstanceDynamic* Tail=nullptr;
        UMaterialInstanceDynamic* Head=nullptr;
        UProceduralMeshComponent* Axles[4]={};
        FVector Hubs[4];
        double Phase=0.,Speed=0.,Glow=-1.,Angle=0.;
        int32 Approach=0;
        bool Brake=false,Committed=false,Held=false;
    };
    // A queue can block a car that was too close to brake on amber.
    // Revoke that decision at red unless the car has crossed the bar.
    static constexpr bool MustStop(double Phase,double Gap,double Speed,bool& Committed)
    {
        const bool Amber=Phase>=28.&&Phase<31.;
        Committed=Amber&&Gap>=0.&&(Committed||(Speed>50.&&Gap<Speed*Speed/610.+12.));
        return Phase>=28.&&Gap>=0.&&!Committed;
    }
    TArray<FUnit> Units;
    static constexpr int32 NearPerShape=3;
    FUnit Pool[3][NearPerShape];
    int32 Legacy=0,Parked=0,Tris=0;
    int32 Passed=0,Stopped=0,Released=0;
    bool Trace=false;
    struct FGate51
    {
        int32 Street=0;
        double Dir=0.,Center=0.,Gap=1.e6;
        bool Red=false;
    };
    // Choose the next line independently for each direction. In particular
    // a car clearing one junction on amber must not carry that decision
    // to the next one. Loop cars leave Broadway before reaching W 110.
    static FGate51 Signal51(FUnit& U,double X,double Dir,double Phase,bool Loop)
    {
        FGate51 Gate;
        if(Dir!=0.)
        {
            auto Consider=[&](int St,double Up,double Down)
            {
                const double Center=(Dir>0.?Up:Down)-273.*Dir;
                const double Gap=(Center-X)*Dir;
                if(Gap>=-.0001&&Gap<Gate.Gap)
                    Gate={St,Dir,Center,FMath::Max(0.,Gap),false};
            };
            if(!Loop)Consider(110,-50600.,-47500.);
            Consider(116,-1729.,1254.);
            Consider(117,9430.,11130.);
        }
        if(U.Approach!=Gate.Street)
        {
            U.Held=U.Committed=false;
            U.Approach=Gate.Street;
        }
        Gate.Red=Gate.Street!=0&&MustStop(Phase,Gate.Gap,U.Speed,U.Committed);
        return Gate;
    }
    static FGate51 Approach52(FUnit& U,double Coord,bool East,double Phase)
    {
        // One circuit turns left from W114. The return lane of the other
        // runs south. Their green intervals are [32,56) and [0,28).
        const double Dir=East?1.:-1.;
        const double Center=East?11438.-273.:-15633.+273.;
        const double Gap=(Center-Coord)*Dir;
        FGate51 G;
        if(Gap>=-.0001)G={114,Dir,Center,FMath::Max(0.,Gap),false};
        if(U.Approach!=G.Street){U.Held=U.Committed=false;U.Approach=G.Street;}
        if(G.Street)
        {
            const double Time=East?(Phase>=32.?Phase-28.:Phase+32.):Phase;
            G.Red=MustStop(Time,G.Gap,U.Speed,U.Committed);
        }
        return G;
    }
    // The speed envelope tapers to a standstill on the stop bar or at
    // the tail of a queue, with acceleration bounded on the restart.
    static double Move51(double Before,double Free,double Gap,double Step,double& Speed)
    {
        const double Wanted=FMath::Min(Free,FMath::Sqrt(Gap*541.));
        Speed=FMath::Clamp(Wanted,Before-378.*Step,Before+197.*Step);
        const double Travel=FMath::Min(Gap,Step*(Speed+Before)*.5);
        if(Travel>=Gap)Speed=0.;
        return Travel;
    }
    void Report51(FUnit& U,const FGate51& Gate,int32 J,double X,double Phase,
                  double Move,double Speed,bool Loop)
    {
        if(!Gate.Street)return;
        const double Dir=Gate.Dir;
        auto Event=[&](const TCHAR* Action,double N)
        {
            if(Trace)
            {
                UE_LOG(LogTemp,Display,TEXT("Traffic51 %s st=%d J=%d S=%.0f N=%.2f phase=%.2f lane=%s"),
                    Action,Gate.Street,J,Dir,N,Phase,Loop?TEXT("loop"):TEXT("through"));
            }
        };
        if(Speed<.1&&U.Speed>=.1&&Gate.Red&&Gate.Gap-Move<.01&&!U.Held)
        {
            U.Held=true;
            if(Gate.Street==110)
            {
                ++Stopped;
                if(Trace)UE_LOG(LogTemp,Display,TEXT("Traffic50 stop J=%d S=%.0f N=%.2f phase=%.2f"),J,Dir,X+Dir*Move,Phase);
            }
            else Event(TEXT("stop"),X+Dir*Move);
        }
        if(U.Held&&Speed>.1)
        {
            U.Held=false;
            if(Gate.Street==110)
            {
                ++Released;
                if(Trace)UE_LOG(LogTemp,Display,TEXT("Traffic50 go J=%d S=%.0f N=%.2f phase=%.2f"),J,Dir,X,Phase);
            }
            else Event(TEXT("go"),X);
        }
        if(Move>Gate.Gap)
        {
            if(Gate.Street==110)
            {
                ++Passed;
                if(Trace)UE_LOG(LogTemp,Display,TEXT("Traffic50 pass J=%d S=%.0f phase=%.2f v=%.1f total=%d stopped=%d released=%d"),
                    J,Dir,Phase,Speed,Passed,Stopped,Released);
            }
            else Event(TEXT("pass"),Gate.Center);
        }
    }
    // Reuse full-resolution shells close to the eye. Collision and motion
    // always belong to the same low-resolution vehicle, even as LODs switch.
    void DetailCars(const FVector& Eye)
    {
        int32 Best[3][NearPerShape];
        double Distance[3][NearPerShape];
        for(int32 Kind=0;Kind<3;++Kind)for(int32 K=0;K<NearPerShape;++K)
        {
            Best[Kind][K]=-1;
            Distance[Kind][K]=4600.*4600.;
        }
        for(int32 I=0;I<Units.Num();++I)
        {
            auto& U=Units[I];
            double D=FVector::DistSquared(U.Actor->GetActorLocation(),Eye);
            int32 Pick=I;
            for(int32 K=0;K<NearPerShape;++K)
            {
                if(D>=Distance[U.Kind][K])continue;
                Swap(Pick,Best[U.Kind][K]);
                Swap(D,Distance[U.Kind][K]);
            }
        }
        for(int32 I=0;I<Units.Num();++I)
        {
            auto& U=Units[I];
            bool Hide=false;
            for(int32 K=0;K<NearPerShape;++K)Hide|=Best[U.Kind][K]==I;
            if(Hide!=U.Actor->IsHidden())U.Actor->SetActorHiddenInGame(Hide);
        }
        for(int32 Kind=0;Kind<3;++Kind)for(int32 K=0;K<NearPerShape;++K)
        {
            FUnit& Detail=Pool[Kind][K];
            const int32 Index=Best[Kind][K];
            if((Index<0)!=Detail.Actor->IsHidden())Detail.Actor->SetActorHiddenInGame(Index<0);
            if(Index<0)continue;
            const auto& U=Units[Index];
            Detail.Actor->SetActorTransform(U.Actor->GetActorTransform());
            if(!Detail.Color.Equals(U.Color))
            {
                Detail.Paint->SetVectorParameterValue(TEXT("Tint"),U.Color);
                Detail.Color=U.Color;
            }
            if(Detail.Brake!=U.Brake||Detail.Glow!=U.Glow)
            {
                Detail.Brake=U.Brake;Detail.Glow=U.Glow;
                if(Detail.Head)Detail.Head->SetScalarParameterValue(TEXT("Emission"),.024f+U.Glow*12.);
                if(Detail.Tail)Detail.Tail->SetScalarParameterValue(TEXT("Emission"),U.Brake?4.9f:.045f+U.Glow*1.36);
            }
            for(int32 W=0;W<4;++W)
                Detail.Axles[W]->SetRelativeTransform(U.Axles[W]->GetRelativeTransform());
        }
    }
    static double UpLane(double X)
    {
        return -13145.+220.*FMath::SmoothStep(37000.,49000.,X);
    }
    static FTransform At(const FSurveyRoads& Roads,double Direction,double D)
    {
        const double X=Direction>0.?South+D:North-D;
        const double Lane=Direction>0.?UpLane(X):-15120.;
        return Roads.Pose(FVector(X,Lane,0.),Direction>0.?0.:180.);
    }

    void Skin(AActor* Unit,const FShape& Shape,int Tone,bool ParkedCar,
              UMaterialInterface* Finish,UMaterialInterface* Lens,FUnit* Detail=nullptr)
    {
        const FColor Palette[]={
            {202,209,214},{48,57,74},{32,41,44},{155,164,169},{98,41,49},
            {194,197,192},{44,70,95},{117,124,118},{232,158,34},{30,35,46},
            {198,191,169},{110,121,131},{79,103,95},{186,193,205},{54,63,68}
        };
        FUnit& State=Detail?*Detail:Units.AddDefaulted_GetRef();
        State.Actor=Unit;
        auto Mesh=[&](){
            auto* Part=NewObject<UProceduralMeshComponent>(Unit);
            Part->SetupAttachment(Unit->GetRootComponent());
            Part->SetCanEverAffectNavigation(false);
            Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            return Part;
        };
        auto* Body=Mesh();
        for(int32 J=0;J<10;++J)
        {
            const auto& G=Shape.Parts[J];
            if(G.ProcIndexBuffer.IsEmpty())continue;
            const bool Tyre=J>=6;
            const int32 Layer=Tyre?0:J;
            auto* Part=Tyre?Mesh():Body;
            if(Tyre)
            {
                State.Axles[J-6]=Part;
                State.Hubs[J-6]=Shape.Wheels[J-6];
                Part->SetRelativeLocation(State.Hubs[J-6]);
            }
            auto* M=UMaterialInstanceDynamic::Create((J==4||J==5)?Lens:Finish,Part);
            FLinearColor Tint=FLinearColor::White;
            if(J==2)Tint=FLinearColor::FromSRGBColor(Palette[Tone%UE_ARRAY_COUNT(Palette)])*.85f;
            // A smoke tint keeps unoccupied cabins from glowing in the sun.
            if(J==3)Tint=FLinearColor(.069f,.091f,.11f);
            Tint.A=1.f;
            if(J==2){State.Paint=M;State.Color=Tint;}
            M->SetVectorParameterValue(TEXT("Tint"),Tint);
            M->SetScalarParameterValue(TEXT("Roughness"),J==1?.23f:J==2?.29f:J==3?.127f:J==4||J==5?.18f:.53f);
            M->SetScalarParameterValue(TEXT("Metalness"),J==1?.72f:J==2?.18f:.035f);
            M->SetScalarParameterValue(TEXT("Reflectance"),J==1?.46f:J==2?.42f:J==3?.58f:.048f);
            if(J==4){State.Tail=M;M->SetScalarParameterValue(TEXT("Emission"),.04f);}
            if(J==5){State.Head=M;M->SetScalarParameterValue(TEXT("Emission"),.024f);}
            Part->SetProcMeshSection(Layer,G);
            Part->SetMaterial(Layer,M);
            if(Tyre)Part->RegisterComponent();
            Tris+=G.ProcIndexBuffer.Num()/3;
        }
        Body->RegisterComponent();
        if(Detail){Unit->SetActorHiddenInGame(true);return;}
        auto* Barrier=NewObject<UBoxComponent>(Unit);
        Barrier->SetupAttachment(Unit->GetRootComponent());
        Barrier->SetBoxExtent(FVector(231.,95.,69.));
        Barrier->SetRelativeLocation(FVector(0,0,72.));
        Barrier->SetCollisionProfileName(TEXT("BlockAllDynamic"));
        Barrier->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Barrier->SetCollisionResponseToChannel(ECC_Camera,ECR_Ignore);
        Barrier->SetGenerateOverlapEvents(false);
        Barrier->CanCharacterStepUpOn=ECB_No;
        Barrier->SetCanEverAffectNavigation(false);
        Barrier->RegisterComponent();
        if(ParkedCar)++Parked;
    }

    // Align the tyre contacts individually over the uneven survey deck.
    void Animate(FUnit& U,const FSurveyRoads& Roads,const FTransform& Pose,
                 double Move,double Turn,double Night,bool Braking,bool Close)
    {
        if(U.Glow<0.||FMath::Abs(U.Glow-Night)>.015||Braking!=U.Brake)
        {
            U.Brake=Braking;
            U.Glow=Night;
            if(U.Head)U.Head->SetScalarParameterValue(TEXT("Emission"),.024f+Night*12.);
            if(U.Tail)U.Tail->SetScalarParameterValue(TEXT("Emission"),Braking?4.9f:.045f+Night*1.36);
        }
        U.Angle=FMath::Fmod(U.Angle-FMath::RadiansToDegrees(Move/U.Hubs[0].Z),360.);
        if(!Close)return;
        for(int32 I=0;I<4;++I)
        {
            if(!U.Axles[I])continue;
            FVector H=U.Hubs[I];
            const FVector Foot=Pose.TransformPosition(FVector(H.X,H.Y,0.));
            H.Z+=FMath::Clamp(Roads.Height(Foot.X,Foot.Y)-Foot.Z,-8.,8.);
            const FQuat Roll(FVector::RightVector,FMath::DegreesToRadians(-U.Angle));
            const FQuat Steer(FVector::UpVector,H.X>0.?Turn:0.);
            U.Axles[I]->SetRelativeLocationAndRotation(H,Steer*Roll);
        }
    }
};
