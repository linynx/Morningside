// Shells52.json is produced by matching the exported triangles of the six
// retired NYC IDs against the signed geometry packet. Do not remove neighbors.
struct FStreet52
{
    struct FCut { int32 Num; TBitArray<> Drop; };
    TMap<FString,FCut> Cuts;
    FPaving50 Street;
    int Hidden=0,Target=0;
    static FString Key(const FString& Name,bool Solid){return Name+(Solid?TEXT("+"):TEXT("-"));}
    bool Load()
    {
        const auto Path=FPaths::ProjectContentDir()/TEXT("Amsterdam52");
        if(!Street.Load(TEXT("Amsterdam52/Avenue52.bin")))return false;
        TArray<uint8> Bytes;
        if(!FFileHelper::LoadFileToArray(Bytes,*(Path/TEXT("Shells52.json"))))return false;
        rapidjson::Document Doc;
        Doc.Parse(reinterpret_cast<const char*>(Bytes.GetData()),Bytes.Num());
        if(Doc.HasParseError()||!Doc.IsArray())return false;
        for(auto& Row:Doc.GetArray())
        {
            if(!Row.IsObject()||!Row.HasMember("remove")||!Row["remove"].IsArray())return false;
            const FString Name=Field(Row,"mat");
            const auto K=Key(Name,Number(Row,"solid")!=0);
            const int32 Num=Number(Row,"size");
            if(Name.IsEmpty()||Cuts.Contains(K)||Num<=0||Num>3000000)return false;
            auto& M=Cuts.Add(K);
            M.Num=Num;M.Drop.Init(false,Num);
            for(auto& Id:Row["remove"].GetArray()){
                if(!Id.IsInt()||!M.Drop.IsValidIndex(Id.GetInt())||M.Drop[Id.GetInt()])return false;
                M.Drop[Id.GetInt()]=true;++Target;
            }
        }
        return Cuts.Num()>0&&Target>0;
    }
    bool Inside(FVector V)
    {
        const double X=V.X,Y=V.Y;
        const bool In=(X>-23600&&X< -18200&&Y>11800&&Y<15000)||
                      (X> -18200&&X< -16200&&Y>9600&&Y<32800)||
                      (X> -16200&&X< -15000&&Y>12200&&Y<32800)||
                      (X> -15000&&X< -8000&&Y>12200&&Y<15800);
        if(In)++Street.Removed;
        return In;
    }
};
