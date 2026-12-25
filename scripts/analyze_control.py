"""Kontrol deneyi analizi (test ve val, eşleştirilmiş karşılaştırmalar). Proje kökünden çalıştırılır.\nGirdi: results/*/answers.jsonl (scripts/compact_results.py üretir)."""
import json, math, random
def load(p): return {r["id"]: r for r in map(json.loads, open(p))}
def k(r): return sum(s==r["gold"] for s in r["samples"])
def paired(a,b,ids):
    d=[k(a[i])-k(b[i]) for i in ids]; n=len(d); m=sum(d)/n
    se=math.sqrt(sum((x-m)**2 for x in d)/(n-1)/n); p=math.erfc(abs(m/se)/math.sqrt(2))
    w=sum(x>0 for x in d); l=sum(x<0 for x in d); N=w+l
    sg=min(1,2*sum(math.comb(N,j) for j in range(min(w,l)+1))/2**N)
    random.seed(0); bs=sorted(25*sum(random.choices(d,k=n))/n for _ in range(10000))
    return f"{25*m:+.2f} ±{49*se:.2f} p={p:.3f} iyi {w}/kötü {l} işaret p={sg:.3f} boot [{bs[250]:.2f},{bs[9749]:.2f}]"
T=["turkce","sosyal","matematik","fen"]
R=lambda n:load(f"results/{n}/answers.jsonl")
def rep(M,pairs):
    ids=sorted(M["base"])
    for n,D in M.items():
        assert set(D)==set(ids) and all(len(r["samples"])==4 for r in D.values()) and all(D[i]["gold"]==M["base"][i]["gold"] for i in ids)
        q=lambda I:25*sum(k(D[i]) for i in I)/len(I)
        print(f"{n:8} örnek {q(ids):.2f} ilk {100*sum(D[i]['samples'][0]==D[i]['gold'] for i in ids)/len(ids):.1f} çoğ {100*sum(D[i]['correct'] for i in ids)/len(ids):.1f} kesilen {sum(f!='stop' for i in ids for f in D[i]['finish'])} tok {sum(sum(D[i]['tokens']) for i in ids)/4/len(ids):.0f}", *[f"{t} {q([i for i in ids if D[i]['test']==t]):.1f}" for t in T])
    for a,b in pairs:
        print(f"{a}-{b}:",paired(M[a],M[b],ids))
        if a=="opd" and b=="opd_tek":
            for t in T: print("   ",t,paired(M[a],M[b],[i for i in ids if M["base"][i]["test"]==t]))
uz={}
for t in T: uz.update(R(f"sft_zor_{t}_think_n4"))
print("TEST"); rep({"base":R("base_think_n4"),"tam":R("sft_zor_think_n4"),"uzman":uz,"opd":R("opd_think_n4"),"opd_tek":R("opd_tek_think_n4")},[("opd","opd_tek"),("opd_tek","tam"),("opd","tam"),("opd_tek","base"),("opd_tek","uzman")])
print("VAL"); rep({"base":R("val_base_n4"),"tam":R("val_sft_zor_n4"),"opd":R("val_opd_n4"),"opd_tek":R("val_opd_tek_n4")},[("opd","opd_tek"),("opd_tek","tam"),("opd_tek","base")])
