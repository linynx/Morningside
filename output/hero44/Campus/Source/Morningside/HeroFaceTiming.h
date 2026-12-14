#pragma once
// Deterministic per-instance performance. Units are seconds, cm/s and
// degrees/s. No engine state is touched here or by the evaluation worker.
#include <cmath>
#include <cstdint>

namespace CampusFace43
{
enum EControl : unsigned
{
    BlinkL, BlinkR, LookLeftL, LookLeftR, LookRightL, LookRightR,
    LookUpL, LookUpR, LookDownL, LookDownR, RelaxL, RelaxR,
    LowerLidL, LowerLidR, LidPressL, LidPressR, CheekL, CheekR,
    InnerBrowL, InnerBrowR, OuterBrowL, OuterBrowR, BrowDownL, BrowDownR,
    CornerL, CornerR, DimpleL, DimpleR, Jaw, Count
};
enum class ECheck : unsigned { Live, Open, Blink, Left, Right, Smile };
struct FSample
{
    float Control[Count]={};
    float Speed=0.f, GazeX=0.f, GazeY=0.f;
    double Time=0.;
};

struct FPerformance
{
    double Time=0., NextBlink=1.36, LastBlink=-4., Shift=.24, LastShift=-1., Breath=0.;
    float Close=.064f, Hold=.045f, Open=.148f, Second=0.f, LidDelay=.005f;
    float StartX=0.f, StartY=0.f, AimX=0.f, AimY=0.f, MoveTime=.08f;
    float Turn=0.f, Pace=0.f, Exertion=0.f;
    std::uint32_t Sequence=0x45209a1u;
    unsigned Glance=0;

    static float Limit(float X,float Low=0.f,float High=1.f)
    {
        return X<Low?Low:(X>High?High:X);
    }
    static float Ease(float X)
    {
        const float U=Limit(X);
        return U*U*(3.f-2.f*U);
    }
    float Unit()
    {
        Sequence=Sequence*1664525u+1013904223u;
        return float(Sequence>>8)*(1.f/16777216.f);
    }
    float Lid(float T) const
    {
        return Ease(T/Close)*(1.f-Ease((T-Close-Hold)/Open));
    }
    FSample Advance(float Dt,float Speed,float TurnRate,ECheck Test=ECheck::Live)
    {
        // Cap simulation advances across hitches but keep the regular
        // schedule independent of render frequency.
        Dt=Limit(Dt,0.f,.12f);
        Time+=Dt;
        Pace+=(Ease(Speed/156.f)-Pace)*(1.f-std::exp(-6.f*Dt));
        const float Run=Ease((Speed-173.f)/220.f);
        Exertion+=(Run-Exertion)*(1.f-std::exp(-(Run>Exertion?2.1f:.55f)*Dt));
        Turn+=(Limit(TurnRate/220.f,-1.f,1.f)-Turn)*(1.f-std::exp(-14.f*Dt));
        Breath+=Dt*(1.37+.42*Pace+1.18*Exertion);
        if(Time>=NextBlink)
        {
            LastBlink=NextBlink;
            NextBlink+=2.42+2.71*Unit()+.33*Exertion;
            Close=.055f+.019f*Unit(); Hold=.04f+.022f*Unit(); Open=.115f+.056f*Unit();
            LidDelay=(Unit()-.5f)*.012f;
            Second=Unit()<.17f?.325f+.067f*Unit():0.f;
        }
        if(Time>=Shift)
        {
            LastShift=Shift;
            Shift+=.61+1.09*Unit()+.18*Pace;
            StartX=AimX; StartY=AimY;
            // A short off-centre fixation, then a return to the route.
            const bool Return=(++Glance%2)==0;
            AimX=(Unit()-.5f)*(Return?.048f:.286f)*(1.f-.39f*Exertion);
            AimY=(Unit()-.52f)*(Return?.027f:.11f);
            MoveTime=.053f+.029f*Unit()+.14f*std::abs(StartX-AimX);
        }
        const float S=Ease(float(Time-LastShift)/MoveTime);
        const float LidTime=float(Time-LastBlink);
        const float Left=Lid(LidTime)+(Second>0.f?.88f*Lid(LidTime-Second):0.f);
        const float Right=Lid(LidTime-LidDelay)+(Second>0.f?.88f*Lid(LidTime-Second-LidDelay):0.f);
        const float Exhale=.5f+.5f*float(std::sin(Breath-.54));
        const float Squint=.019f*Pace+.043f*Exertion;
        const float Soften=Ease(.48f+.38f*float(std::sin(Time*1.08))+.21f*float(std::sin(Time*.43+1.44)));
        const float Friendly=(1.f-.61f*Pace)*(.024f+.105f*Soften);
        FSample Out;
        Out.Time=Time; Out.Speed=Speed;
        float* C=Out.Control;
        float X=StartX+(AimX-StartX)*S+.184f*Turn+.005f*float(std::sin(4.13*Time));
        float Y=StartY+(AimY-StartY)*S-.034f*Pace-.023f*Exertion+.004f*float(std::sin(2.59*Time));
        if(Test==ECheck::Live)
        {
            C[BlinkL]=Limit(Left); C[BlinkR]=Limit(Right);
            const float Free=1.f-.5f*(C[BlinkL]+C[BlinkR]);
            C[RelaxL]=(.026f+.019f*Exhale)*Free;
            C[RelaxR]=.91f*C[RelaxL];
            C[LowerLidL]=(.017f+Squint+.29f*Friendly)*Free;
            C[LowerLidR]=1.07f*C[LowerLidL];
            C[LidPressL]=.042f*C[BlinkL]; C[LidPressR]=.041f*C[BlinkR];
            C[CheekL]=.68f*Friendly+.39f*Squint; C[CheekR]=.93f*C[CheekL];
            const float Attend=Ease(std::abs(X)*4.2f)*(1.f-.74f*Pace);
            C[InnerBrowL]=.013f+.04f*Attend+.018f*Soften;
            C[InnerBrowR]=.84f*C[InnerBrowL];
            C[OuterBrowL]=.026f*Attend; C[OuterBrowR]=.034f*Attend;
            C[BrowDownL]=.058f*Exertion; C[BrowDownR]=.042f*Exertion;
            C[CornerL]=Friendly; C[CornerR]=.89f*Friendly;
            C[DimpleL]=.13f*Friendly; C[DimpleR]=.17f*Friendly;
            C[Jaw]=.002f+.004f*Exhale+Exertion*(.021f+.046f*Exhale);
        }
        else
        {
            X=Test==ECheck::Left?-.46f:(Test==ECheck::Right?.46f:0.f); Y=0.f;
            if(Test==ECheck::Blink)C[BlinkL]=C[BlinkR]=1.f;
            if(Test==ECheck::Smile){C[CornerL]=C[CornerR]=.49f; C[CheekL]=C[CheekR]=.24f; C[Jaw]=.064f;}
        }
        Out.GazeX=X; Out.GazeY=Y;
        C[LookLeftL]=C[LookLeftR]=Limit(-X);
        C[LookRightL]=C[LookRightR]=Limit(X);
        C[LookUpL]=C[LookUpR]=Limit(Y);
        C[LookDownL]=C[LookDownR]=Limit(-Y);
        return Out;
    }
};
}
