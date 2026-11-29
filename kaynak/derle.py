# Tüm veriyi üretir, tarifleri ekler, index.html'i kurar
import json, subprocess, sys
for s in ['veri2.py','saglikli.py','ramazan.py']: subprocess.run([sys.executable, s], check=True, stdout=subprocess.DEVNULL)
T={}
for f in ['corba','ana1','ana2','yan_salata','tatli','saglikli']:
    d={}; exec(open(f'tarif/{f}.py').read(), d)
    for k in d['T']: assert k not in T, k
    T.update(d['T'])
kullanilan=set()
def ekle(dosya, zorunlu):
    L=json.load(open(dosya))
    for y in L:
        t=T.get(y['ad'])
        if t and t[1]:
            y['tarif']={'m':t[0],'y':[a.strip() for a in t[1].split(' / ')]}; kullanilan.add(y['ad'])
        elif t: kullanilan.add(y['ad'])
        elif zorunlu(y): raise SystemExit('tarif eksik: '+y['ad'])
    return L
Y=ekle('yemekler.json', lambda y: True)
S=ekle('saglikli.json', lambda y: y['k']!='ara')
R=ekle('ramazan.json', lambda y: y['k']=='sahur')
fazla=set(T)-kullanilan
assert not fazla, fazla
s=open('sablon.html').read()
s=s.replace('/*VERI*/[]',json.dumps(Y,ensure_ascii=False)).replace('/*SAGLIKLI*/[]',json.dumps(S,ensure_ascii=False)).replace('/*RAMAZAN*/[]',json.dumps(R,ensure_ascii=False))
open('../index.html','w').write(s)
import shutil; shutil.copy('yemekler.json','yemekler-eski-idler.json')
print('yemek',len(Y),'sağlıklı',len(S),'ramazan',len(R),'tarif',sum('tarif' in x for x in Y+S+R),'boyut',len(s.encode())//1024,'KB')
