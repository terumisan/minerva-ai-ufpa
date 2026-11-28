import json,sys
sys.path.insert(0,'scripts')
from treinar_router_v6 import build_features, TARGETS
from sklearn.svm import LinearSVC
from scipy.stats import binomtest
from math import sqrt
tr=[json.loads(l) for l in open('datasets/minerva_d900_producao_v3.jsonl')]
te=[json.loads(l) for l in open('datasets/minerva_d100_holdout_v3.jsonl')]
def wilson(x,n,z=1.96):
    p=x/n; c=(p+z*z/(2*n))/(1+z*z/n); h=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n); return round(100*(c-h),1),round(100*(c+h),1)
res={}
for t in TARGETS:
    def fit(aug):
        X=[r['pergunta'] for r in tr]; y=[r[t] for r in tr]
        if aug:
            for r in tr:
                for v in r.get('variacoes',[]): X.append(v); y.append(r[t])
        f=build_features(); m=LinearSVC(C=1.0).fit(f.fit_transform(X),y)
        return m.predict(f.transform([r['pergunta'] for r in te]))
    yt=[r[t] for r in te]; a=fit(False); b=fit(True)
    ca=[p==q for p,q in zip(a,yt)]; cb=[p==q for p,q in zip(b,yt)]
    n01=sum(x and not y for x,y in zip(ca,cb)); n10=sum(y and not x for x,y in zip(ca,cb))
    p=binomtest(n01,n01+n10,0.5).pvalue if n01+n10 else 1.0
    res[t]=dict(canon=sum(ca),aug=sum(cb),so_canon=n01,so_aug=n10,p=round(p,3),ic=wilson(sum(ca),100))
    print(t,res[t])
json.dump(res,open('/tmp/pub/mcnemar_recalc.json','w'),ensure_ascii=False,indent=1)
