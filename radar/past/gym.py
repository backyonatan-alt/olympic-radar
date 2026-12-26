import sys,json,importlib.util,datetime; B=__import__('os').path.abspath(__file__+'/../../..')+'/'; H=datetime.timedelta(days=579); D=datetime.date
GD={'2016':D(2016,8,6),'2021':D(2021,7,24),'2024':D(2024,7,27)}; out={g:{} for g in GD}
if sys.argv[1]=='floor':
    sys.path.insert(0,B+'floor')
    from model import load,Rater,simulate; from odds import field_for; from age import project
    rt=Rater(load())
    for g,d in GD.items():
        on=d-H; rat=project(rt.at(on),on,d); F=field_for(rat,rt.info,on); p=simulate(F,rat,20000,pm=rt.pm,sd0=rt.sd0); out[g]['floor']=sorted(((rt.info[x][0],round(p[x][0],4)) for x,n in F if n=='ISR'),key=lambda x:-x[1])
elif sys.argv[1]=='group':
    sys.path.insert(0,B+'rhythmic')
    from model import load,rate,field,simulate
    R=load()
    for g,d in GD.items():
        rat=rate(R,d-H); F=field(rat); out[g]['group']=simulate(F,rat,20000).get('ISR',[0])[0]; out[g]['group_drift']=simulate(F,rat,20000,.06).get('ISR',[0])[0]
else:
    sys.path.insert(0,B+'rhythmic_ind')
    from model import load,rate,field,simulate,DRIFT,FINAL
    R=load(); who={r['nat']:r for r in R}
    for g,d in GD.items():
        rat=rate(R,d-H); F=field(R,rat,d-H); p=simulate(F,rat,20000,DRIFT,final_n=FINAL); out[g]['solo']=[(who[x]['name'],round(p[x][0],4)) for x in F if who[x]['ctry']=='ISR']
json.dump(out,open(sys.argv[1]+'.json','w')); print(out)
