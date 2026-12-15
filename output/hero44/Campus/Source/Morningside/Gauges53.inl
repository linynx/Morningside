// Instrument binnacle and center stack, in the vehicle's local centimetres.
// All four bodies share the same wheel column and the same two fascia openings.
// Geometry sits on the sprung body, separate from both the camera and the HUD.
#include "Misc/FileHelper.h"

namespace Dial53
{
using V=FVector2D;
const FColor Black(12,17,24),Slate(30,43,54),Line(64,87,103),Steel(100,119,129),
             Chalk(218,233,236),Blue(54,182,231),Warm(255,154,63),Red(255,63,45),Green(81,237,176);

struct FPanel
{
    FVector Center,Across,Rise,Front;
    FPanel(FVector At,double Yaw,double Pitch):Center(At)
    {
        Across={-FMath::Sin(Yaw),FMath::Cos(Yaw),0};
        Rise={FMath::Cos(Yaw)*FMath::Sin(Pitch),FMath::Sin(Yaw)*FMath::Sin(Pitch),FMath::Cos(Pitch)};
        Front=Rise^Across;
    }
    FVector P(V Q,double D)const{return Center+Across*Q.X+Rise*Q.Y+Front*D;}
};
const FPanel Dials({57.52,-42.5,92.33},0.,.193);
const FPanel Console({58.68,0.,85.95},.098,.132);

struct FCharacter
{
    float Step=0;
    TArray<V> Contours;
};

struct FType
{
    FCharacter Glyph[95];
    const FCharacter& At(TCHAR C)const{return Glyph[(C>=32&&C<127)?C-32:0];}
    bool Read()
    {
        // Triangulated station type, not a platform font or an editor-only resource.
        TArray<uint8> Bytes;
        if(!FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectContentDir()/TEXT("Station48/Letters48.bin")))||
           Bytes.Num()<4||FMemory::Memcmp(Bytes.GetData(),"SIG8",4))return false;
        int32 Pos=4;
        for(auto& G:Glyph)
        {
            if(Pos+8>Bytes.Num())return false;
            int32 N;
            FMemory::Memcpy(&G.Step,&Bytes[Pos],4);
            FMemory::Memcpy(&N,&Bytes[Pos+4],4);
            Pos+=8;
            if(N<0||N%3||N>(Bytes.Num()-Pos)/8)return false;
            G.Contours.Reserve(N);
            for(int32 J=0;J<N;J++,Pos+=8)
            {
                float XY[2];
                FMemory::Memcpy(XY,&Bytes[Pos],8);
                G.Contours.Emplace(XY[0],XY[1]);
            }
        }
        return Pos==Bytes.Num();
    }
};

struct FBrush
{
    FProcMeshSection& S;
    const FType& Type;
    const FPanel& Panel;
    void Face(V A,V B,V C,FColor Ink,double D,const V* Last=nullptr)
    {
        FProcMeshVertex Node;
        Node.Normal=Panel.Front;
        Node.Tangent=FProcMeshTangent(Panel.Across,false);
        Node.Color=FLinearColor::FromSRGBColor(Ink).ToFColor(false);
        const uint32 Base=S.ProcVertexBuffer.Num();
        const V* Q[]={&A,&B,&C,Last};
        for(int J=0;J<(Last?4:3);J++)
        {
            Node.Position=Panel.P(*Q[J],D);
            S.SectionLocalBox+=Node.Position;
            S.ProcVertexBuffer.Add(Node);
        }
        if(((B-A)^(C-A))>0)
        {
            S.ProcIndexBuffer.Append({Base,Base+1,Base+2});
            if(Last)S.ProcIndexBuffer.Append({Base,Base+2,Base+3});
        }
        else
        {
            S.ProcIndexBuffer.Append({Base,Base+2,Base+1});
            if(Last)S.ProcIndexBuffer.Append({Base,Base+3,Base+2});
        }
    }
    void Bar(V A,V B,double W,FColor Ink,double D)
    {
        V U=(B-A).GetSafeNormal();
        V L=V(-U.Y,U.X)*(W*.5),Q=A+L;
        Face(A-L,B-L,B+L,Ink,D,&Q);
    }
    void Text(V P,const FString& T,double Height,double W,FColor Ink,double D)
    {
        double Width=0;
        for(TCHAR C:T)Width+=Type.At(C).Step;
        const double Scale=FMath::Min(Height,W/FMath::Max(.01,Width));
        double X=-Width*.5;
        for(TCHAR C:T)
        {
            const auto& G=Type.At(C);
            const auto Point=[&](int J){const auto& Q=G.Contours[J];return P+V((X+Q.X)*Scale,Q.Y*Height);};
            for(int J=0;J<G.Contours.Num();J+=3)Face(Point(J),Point(J+1),Point(J+2),Ink,D);
            X+=G.Step;
        }
    }
    static V Polar(double A){return {FMath::Sin(A),FMath::Cos(A)};}
    void Arc(V Center,double R,double W,double From,double To,FColor Ink,double D)
    {
        const int Count=FMath::Max(4,FMath::CeilToInt((To-From)*FMath::Sqrt(R)*5.5));
        V P=Polar(From);
        for(int I=1;I<=Count;++I)
        {
            const auto Q=Polar(FMath::Lerp(From,To,double(I)/Count));
            const V Tail=Center+P*(R-W);
            if(R<=W)Face(Center,Center+P*R,Center+Q*R,Ink,D);
            else Face(Center+P*R,Center+Q*R,Center+Q*(R-W),Ink,D,&Tail);
            P=Q;
        }
    }
    void Disc(V P,double R,FColor C,double D){Arc(P,R,R,0.,UE_DOUBLE_TWO_PI,C,D);}
    void Plate(V P,double W,double H,double Radius,FColor Ink,double D)
    {
        V Prior=V::ZeroVector,First=V::ZeroVector;
        for(int I=0;I<4;I++)
        {
            const V A=P+V((I<2?1.:-1.)*(W*.5-Radius),((I==0||I==3)?1.:-1.)*(H*.5-Radius));
            for(int K=0;K<6;K++)
            {
                const V Next=A+Polar((I+K*.2)*UE_DOUBLE_HALF_PI)*Radius;
                if(I||K)Face(P,Prior,Next,Ink,D);
                else First=Next;
                Prior=Next;
            }
        }
        Face(P,Prior,First,Ink,D);
    }
    void Dial(bool Tacho)
    {
        const V P(Tacho?-9.54:9.54,-.35);
        Disc(P,5.02,Slate,.043);
        Arc(P,5.03,.083,0.,UE_DOUBLE_TWO_PI,Steel,.056);
        Disc(P,4.73,Black,.061);
        Arc(P,4.51,.10,-2.28,2.28,Line,.082);
        if(Tacho)Arc(P,4.56,.50,1.43,2.28,Red,.097);
        const int Labels=Tacho?8:6,Count=Labels*5;
        for(int J=0;J<=Count;J++)
        {
            const V U=Polar(-2.28+4.56*J/Count);
            const bool Major=J%5==0;
            Bar(P+U*4.49,P+U*(Major?3.86:4.18),Major?.165:.103,Major?Chalk:Steel,.111);
            if(Major)Text(P+U*3.2,FString::FromInt(J/5*(Tacho?1:20)),.89,1.99,Chalk,.114);
        }
        Text(P+V(0,-2.04),Tacho?TEXT("RPM"):TEXT("km/h"),.67,2.82,Steel,.127);
        if(Tacho)Text(P+V(0,-2.92),TEXT("x1000"),.52,2.94,Steel,.128);
    }
    void Pointer(bool Tacho,double Value)
    {
        const V P(Tacho?-9.54:9.54,-.35);
        const V U=Polar(-2.28+4.56*FMath::Clamp(Value/(Tacho?8000.:120.),0.,1.));
        const V L(-U.Y,U.X);
        Face(P-L*.238-U*.8,P+U*4.39,P+L*.238-U*.8,Tacho?Warm:Blue,.158);
        Bar(P+U*.45,P+U*3.2,.114,Chalk,.17);
        Disc(P,.525,Steel,.18);
        Disc(P,.362,Slate,.19);
    }
};

// On the tall body the base of the glass is up to 7.4 cm above the
// common instrument pad. Follow its curved lower edge over the wheel wells.
static void UpperDash(FProcMeshSection& S)
{
    const auto Edge=[](double Y,double U)
    {
        const double T=FMath::Square(Y/83.6);
        const FVector Seal(113.2-22.3*T,Y,101.8-3.7*T*T);
        return FMath::Lerp(FVector(68.9,Y,93.9),Seal,U);
    };
    const auto Strip=[&](FVector A,FVector B,FVector C,FVector D,FColor Ink)
    {
        const uint32 First=S.ProcVertexBuffer.Num();
        FProcMeshVertex Node;
        Node.Normal=((D-A)^(B-A)).GetSafeNormal();
        Node.Tangent=FProcMeshTangent((B-A).GetSafeNormal(),false);
        Node.Color=FLinearColor::FromSRGBColor(Ink).ToFColor(false);
        for(const auto& P:{A,B,C,D})
        {
            Node.Position=P;
            S.SectionLocalBox+=P;
            S.ProcVertexBuffer.Add(Node);
        }
        S.ProcIndexBuffer.Append({First,First+1,First+2,First,First+2,First+3});
    };
    const FColor Pad(32,35,40),Rubber(15,18,21),Vent(8,10,12);
    for(int K=-42;K<42;++K)
    {
        const double Y=2.*K;
        const auto Band=[&](double A,double B,FColor Ink)
        {
            Strip(Edge(Y,A),Edge(Y+2.,A),Edge(Y+2.,B),Edge(Y,B),Ink);
        };
        const bool Demist=FMath::Abs(Y+1.)>=6.&&FMath::Abs(Y+1.)<54.;
        Band(0.,.60,Pad);
        Band(.60,.65,Demist?(K%4?Vent:Rubber):Pad);
        Band(.65,.944,Pad);
        Band(.944,1.,Rubber);
        const FVector A=Edge(Y,1.),B=Edge(Y+2.,1.);
        const FVector Drop(0.,0.,16.);
        Strip(A-Drop,B-Drop,B,A,Rubber);
    }
}

// Uptown-up in the campus grid, an 850 m window around the car. Coordinates in
// Links are UE north/east centimetres. Map segments are clipped at the glass.
static bool Clip(V& A,V& B)
{
    const V Delta=B-A;
    double Lo=0.,Hi=1.;
    auto Limit=[&](double At,double Step,double Min,double Max)
    {
        if(FMath::Abs(Step)<1.e-8)return At>=Min&&At<=Max;
        const double P=(Min-At)/Step,Q=(Max-At)/Step;
        Lo=FMath::Max(Lo,FMath::Min(P,Q));Hi=FMath::Min(Hi,FMath::Max(P,Q));
        return Hi>Lo;
    };
    if(!Limit(A.X,Delta.X,-12.43,12.43)||!Limit(A.Y,Delta.Y,-4.27,5.69))return false;
    B=A+Delta*Hi;A+=Delta*Lo;
    return true;
}

static void Navigator(FBrush& G,const ACampusGameMode& Campus,FVector At,double Heading,int Minutes)
{
    const auto& Roads=Campus.District;
    const V Car(0,.69);
    auto Project=[&](V Point)
    {
        return Car+V(Point.Y-At.Y,Point.X-At.X)*.000293;
    };
    // West/east extents of the Park canopy used by the district tree survey,
    // in metres at each change of slope. Clip each strip against the screen.
    static const FVector Wood[]={{-475,405,528},{-239,345,528},{-79,304,440},{-7,304,400},
                                 {264,302,395},{432,277,391},{485,234,390},{551,234,389}};
    auto Edge=[&](FVector Row)
    {
        const V Corner=Project({Row.X*100.,Row.Y*100.});
        return FVector(Corner.Y,Corner.X,Project({Row.X*100.,Row.Z*100.}).X);
    };
    for(int J=1;J<int32(UE_ARRAY_COUNT(Wood));++J)
    {
        const FVector South=Edge(Wood[J-1]),North=Edge(Wood[J]);
        if(North.X<=-4.27||South.X>=5.69)continue;
        auto LineAt=[&](double Y)
        {
            const auto Point=FMath::Lerp(South,North,(Y-South.X)/(North.X-South.X));
            return FVector(Y,FMath::Clamp(Point.Y,-12.43,12.43),FMath::Clamp(Point.Z,-12.43,12.43));
        };
        auto A=LineAt(FMath::Max(-4.27,South.X));
        const auto End=LineAt(FMath::Min(5.69,North.X));
        if(A.Y>=A.Z&&End.Y>=End.Z)continue;
        do
        {
            const auto B=LineAt(FMath::Min(A.X+.53,End.X));
            const V Last(B.Y,B.X);
            G.Face({A.Y,A.X},{A.Z,A.X},{B.Z,B.X},FColor(29,68,63),.099,&Last);
            A=B;
        }while(A.X<End.X);
    }
    for(const auto& Block:Campus.Buildings)
    {
        if(Block.Boundary.Num()<3)continue;
        V Last=Project(Block.Boundary.Last());
        for(const auto& Q:Block.Boundary)
        {
            V A=Last,B=Project(Q);
            Last=B;
            if(Clip(A,B))G.Bar(A,B,.096,FColor(49,71,85),.121);
        }
    }
    double Closest=1.e10;
    int Highlight=INDEX_NONE;
    for(const auto& Link:Roads.Links)
    {
        V A=Project(Link.A),B=Project(Link.B);
        if(!Clip(A,B))continue;
        const V AB=B-A;
        const double T=FMath::Clamp(((Car-A)|AB)/FMath::Max(.00001,AB.SizeSquared()),0.,1.);
        const double Dist=(Car-A-AB*T).SizeSquared();
        if(Dist<Closest){Closest=Dist;Highlight=Link.Name;}
        G.Bar(A,B,.366,Line,.14);
        G.Bar(A,B,.196,Steel,.16);
    }
    for(const auto& Link:Roads.Links)if(Link.Name==Highlight)
    {
        V A=Project(Link.A),B=Project(Link.B);
        if(Clip(A,B))G.Bar(A,B,.278,Blue,.18);
    }
    for(int ID:{Campus.Metro48,Campus.Metro49,Campus.Hospital52})
    {
        if(!Campus.Places.IsValidIndex(ID))continue;
        V P=Project(V(Campus.Places[ID].Feet));
        if(FMath::Abs(P.X)>11.55||FMath::Abs(P.Y-.69)>4.07||(P-Car).SizeSquared()<4.9)continue;
        const bool Medical=ID==Campus.Hospital52;
        G.Disc(P,.92,Black,.187);
        G.Disc(P,.80,Medical?FColor(27,112,210):FColor(212,45,37),.193);
        if(Medical)
        {
            G.Bar(P-V(.51,0),P+V(.51,0),.295,Chalk,.20);
            G.Bar(P-V(0,.51),P+V(0,.51),.295,Chalk,.20);
        }
        else G.Text(P,TEXT("1"),1.03,.85,Chalk,.20);
    }
    const V F=FBrush::Polar(FMath::DegreesToRadians(Heading)),R(F.Y,-F.X);
    G.Disc(Car,1.27,Black,.22);
    G.Arc(Car,1.20,.108,0.,UE_DOUBLE_TWO_PI,Chalk,.23);
    G.Face(Car+F*.95,Car-F*.65+R*.72,Car-F*.35,Warm,.25);
    G.Face(Car+F*.95,Car-F*.35,Car-F*.65-R*.72,Warm,.25);
    G.Text({-8.2,6.92},TEXT("UPTOWN"),.90,7.7,Blue,.21);
    G.Text({8.3,6.92},FString::Printf(TEXT("%02d:%02d"),Minutes/60,Minutes%60),1.25,7.3,Chalk,.22);
    FString Street=Roads.Street(At).ToUpper();
    Street.ReplaceInline(TEXT(" STREET"),TEXT(" ST"));
    Street.ReplaceInline(TEXT(" AVENUE"),TEXT(" AVE"));
    Street.ReplaceInline(TEXT(" DRIVE"),TEXT(" DR"));
    Street.ReplaceInline(TEXT("WEST "),TEXT("W "));
    if(Street.IsEmpty())Street=TEXT("MORNINGSIDE");
    G.Text({2.48,-6.56},Street,1.70,17.8,Chalk,.25);
}
}

struct FCluster53
{
    Dial53::FType Type;
    TWeakObjectPtr<USceneComponent> Frame;
    TWeakObjectPtr<UProceduralMeshComponent> Fixed,Hands,Street;
    TWeakObjectPtr<UMaterialInstanceDynamic> Phosphor,MapLight;
    int32 Minutes=-1;
    int32 PastRPM=-1,PastMPH=-1,PastTrip=-1,PastGear=-9,PastBrakes=-1,PastLights=-1;
    double DistrictYaw=0.;
    FVector Position=FVector::ZeroVector;
    float Brightness=-1.f,DialLight=2.f;
    bool Loaded=false;

    void Release()
    {
        if(Fixed.IsValid())Fixed->DestroyComponent();
        if(Hands.IsValid())Hands->DestroyComponent();
        if(Street.IsValid())Street->DestroyComponent();
        Frame.Reset();Fixed.Reset();Hands.Reset();Street.Reset();Phosphor.Reset();MapLight.Reset();
        Minutes=PastRPM=-1;Brightness=-1.f;
    }
    bool Mount(USceneComponent* Anchor,bool Tall)
    {
        using namespace Dial53;
        Release();
        if(!Loaded)Loaded=Type.Read();
        if(!Loaded)return false;
        auto* Base=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Golden/M_Stone.M_Stone"));
        if(!Base)return false;
        auto* Unit=Anchor->GetOwner();
        auto Backlight=[&]()
        {
            auto* Mat=UMaterialInstanceDynamic::Create(Base,Unit);
            Mat->SetVectorParameterValue(TEXT("Tint"),FLinearColor::White);
            Mat->SetScalarParameterValue(TEXT("Metalness"),.01f);
            Mat->SetScalarParameterValue(TEXT("Specular"),.12f);
            Mat->SetScalarParameterValue(TEXT("Roughness"),.47f);
            return Mat;
        };
        Phosphor=Backlight();MapLight=Backlight();
        FParse::Value(FCommandLine::Get(),TEXT("DialLight53="),DialLight);
        auto Part=[&](UMaterialInstanceDynamic* Mat)
        {
            auto* M=NewObject<UProceduralMeshComponent>(Unit);
            M->SetMobility(EComponentMobility::Movable);
            M->SetupAttachment(Anchor);
            M->SetCanEverAffectNavigation(false);
            M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            M->SetCastShadow(false);
            M->SetMaterial(0,Mat);
            M->RegisterComponent();
            return M;
        };
        Frame=Anchor;Fixed=Part(Phosphor.Get());Hands=Part(Phosphor.Get());Street=Part(MapLight.Get());
        Fixed->SetMaterial(1,MapLight.Get());
        FProcMeshSection Trim,Head;
        FBrush G{Trim,Type,Dials},H{Head,Type,Console};
        G.Plate({0,0},31.82,11.87,2.39,Line,-.14);
        G.Plate({0,0},31.49,11.54,2.29,Black,-.07);
        G.Dial(true);G.Dial(false);
        // The fixed steering column masks the central 9 cm below the axle.
        // Speed, gear and status lamps occupy the clear window above it.
        G.Text({-.64,4.58},TEXT("MPH"),.88,3.1,Steel,.125);
        G.Bar({1.62,.59},{1.62,3.82},.085,Line,.11);
        G.Plate({3.29,2.20},2.72,2.46,.38,Slate,.12);
        H.Plate({0,0},27.14,18.23,1.06,Line,-.12);
        H.Plate({0,0},26.84,17.98,.96,Black,-.04);
        H.Plate({0,.7},25.57,10.42,.35,Slate,.07);
        H.Bar({-12.37,-4.76},{12.37,-4.76},.087,Line,.11);
        // True north is 28.91 degrees west of the avenue axis.
        const V North=FBrush::Polar(-.50457),E(North.Y,-North.X),Compass(-.15,7.32);
        H.Face(Compass+North*.94,Compass-E*.53,Compass+E*.53,Green,.15);
        H.Face(Compass-North*.94,Compass+E*.53,Compass-E*.53,Steel,.15);
        H.Text({1.45,7.23},TEXT("N"),.98,1.18,Chalk,.17);
        Fixed->SetProcMeshSection(0,Trim);
        Fixed->SetProcMeshSection(1,Head);
        if(Tall)
        {
            auto* Vinyl=Backlight();
            Vinyl->SetScalarParameterValue(TEXT("Emission"),0.f);
            Vinyl->SetScalarParameterValue(TEXT("Specular"),.045f);
            Vinyl->SetScalarParameterValue(TEXT("Roughness"),.85f);
            FProcMeshSection Pad;
            UpperDash(Pad);
            Fixed->SetMaterial(2,Vinyl);
            Fixed->SetProcMeshSection(2,Pad);
        }
        return true;
    }

    void Update(const ACampusGameMode& Campus,double Hour,double Twilight,double Speed,double RPM,
                double Meters,int Ratio,bool Stop,double Sweep)
    {
        using namespace Dial53;
        const float Intensity=float(2.14-1.36*Twilight);
        if(FMath::Abs(Intensity-Brightness)>.012f)
        {
            Phosphor->SetScalarParameterValue(TEXT("Emission"),DialLight*Intensity/2.14f);
            MapLight->SetScalarParameterValue(TEXT("Emission"),Intensity);
            Brightness=Intensity;
        }
        const auto Pose=Frame->GetComponentTransform();
        const auto Here=Pose.GetLocation();
        const auto Bearing=Pose.Rotator().Yaw;
        const int32 Minute=(FMath::FloorToInt(Hour*60.+.0001)+1440)%1440;
        if(Minutes!=Minute||FVector::DistSquared2D(Position,Here)>2500.||
            FMath::Abs(FRotator::NormalizeAxis(DistrictYaw-Bearing))>1.)
        {
            FProcMeshSection Nav;
            FBrush G{Nav,Type,Console};
            Navigator(G,Campus,Here,Bearing,Minute);
            Street->SetProcMeshSection(0,Nav);
            Position=Here;Minutes=Minute;DistrictYaw=Bearing;
        }

        const double MPH=FMath::Abs(Speed)*.0223693629;
        const int32 M=FMath::RoundToInt(MPH),R=FMath::RoundToInt(RPM/25.),Trip=FMath::RoundToInt(Meters/16.09344);
        const int32 BrakeState=Stop?1:0,Beams=Twilight>.26?1:0;
        if(PastRPM==R&&PastMPH==M&&PastTrip==Trip&&PastGear==Ratio&&PastBrakes==BrakeState&&PastLights==Beams&&Sweep==0.)return;
        PastRPM=Sweep>0.?-1:R;PastMPH=M;PastTrip=Trip;PastGear=Ratio;PastBrakes=BrakeState;PastLights=Beams;
        FProcMeshSection Live;
        FBrush G{Live,Type,Dials};
        G.Pointer(true,FMath::Lerp(RPM,8000.,Sweep));
        G.Pointer(false,FMath::Lerp(FMath::Abs(Speed)*.036,120.,Sweep));
        G.Text({-1.58,2.15},FString::FromInt(M),3.45,5.34,Chalk,.201);
        const FString Gear=Ratio<0?TEXT("R"):Ratio==0?TEXT("P"):FString::Printf(TEXT("D%d"),Ratio);
        G.Text({3.29,2.20},Gear,1.47,2.27,Ratio<0?Warm:Blue,.206);
        G.Text({9.54,-3.33},FString::Printf(TEXT("%d.%02d"),Trip/100,Trip%100),.607,3.39,Steel,.209);
        if(BrakeState)
        {
            G.Arc({-3.53,4.44},.784,.158,0.,UE_DOUBLE_TWO_PI,Red,.19);
            G.Text({-3.53,4.44},TEXT("!"),.90,.49,Red,.21);
        }
        if(Beams)
        {
            G.Arc({3.20,4.43},.64,.129,0.,UE_DOUBLE_PI,Green,.18);
            G.Bar({3.20,3.80},{3.20,5.06},.129,Green,.18);
            for(int J=-1;J<=1;J++)
                G.Bar({2.25,4.29+.36*J},{2.95,4.43+.36*J},.125,Green,.18);
        }
        Hands->SetProcMeshSection(0,Live);
    }
};

void AVisitor::Instruments53()
{
    if(Classic53)return;
    const int32 Bay=Target37-FirstCar36;
    USceneComponent* Anchor=Game&&Mode37>=1&&Mode37<=5&&Steering37.IsValidIndex(Bay)&&
        IsValid(Steering37[Bay])?Steering37[Bay]->GetAttachParent():nullptr;
    if(!IsValid(Anchor))
    {
        if(Cluster53&&Cluster53->Frame.IsValid())Cluster53->Release();
        return;
    }
    if(!Cluster53)Cluster53=MakeShared<FCluster53>();
    auto& Panel53=*Cluster53;
    if(Panel53.Frame.Get()!=Anchor)
    {
        if(!Panel53.Mount(Anchor,Body37[Bay]==1))
        {
            UE_LOG(LogTemp,Error,TEXT("Gauges53 could not mount dashboard"));
            return;
        }
        UE_LOG(LogTemp,Display,TEXT("Gauges53 mounted bay=%d model=%d"),Bay,Body37[Bay]);
    }
    const bool Moving=Mode37==3||Mode37==4;
    // Ignition check during belt fastening. The driver's actual inputs take
    // over before the end of the boarding motion.
    const double Sweep=Mode37==2?FMath::SmoothStep(1.98,2.72,Clock37)*
        (1.-FMath::SmoothStep(2.76,3.87,Clock37)):0.;
    Panel53.Update(*Game,Game->Hour39,Game->Lit39,Moving?DriveSpeed:0.,
        Moving?RPM53:0.,Trip53,Moving?Gear53:0,Moving&&Brake37,Sweep);
}
