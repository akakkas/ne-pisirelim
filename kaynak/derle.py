# Tüm veriyi üretir, tarifleri ekler, index.html'i kurar
import json, subprocess, sys
for s in ['veri2.py','saglikli.py','ramazan.py']: subprocess.run([sys.executable, s], check=True, stdout=subprocess.DEVNULL)
T={}
for f in ['corba','ana1','ana2','yan_salata','tatli','saglikli','bolge','bolge2','dunya1','dunya2']:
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

# ---- Dolapta ne var: tariflerden ana malzemeleri çıkar ----
import re
MALZ = [
 ("kiyma", r"kıyma"), ("dana", r"dana (eti|bonfile|antrikot|but|incik)|kuşbaşı dana|kemikli dana|dana eti|bonfile|antrikot"), ("tavuk", r"tavuk"),
 ("balik", r"levrek|çipura|hamsi|sardalya|palamut|mezgit|alabalık|lüfer|çinekop|uskumru|somon|kefali|balık|ton balığı"),
 ("yumurta", r"yumurta"), ("patates", r"patates"), ("patlican", r"patlıcan"),
 ("biber", r"(?<!pul )(?<!toz )(?<!kara)\bbiber(?!\s*salça)"), ("domates", r"domates(?!\s*salça)"),
 ("ispanak", r"ıspanak|pazı"), ("lahana", r"lahana"), ("bezelye", r"bezelye"), ("fasulye", r"taze fasulye|barbunya(?! \(veya)"),
 ("bamya", r"bamya"), ("havuc", r"havuç"), ("mantar", r"mantar"),
 ("pirinc", r"pirinç(?! unu)"), ("bulgur", r"bulgur|firik|dövme|keşkeklik"), ("makarna", r"makarna|spagetti|şehriye|erişte|kuskus|mantı"),
 ("mercimek", r"mercimek"), ("nohut", r"nohut"), ("kurufasulye", r"kuru fasulye|kuru barbunya|börülce"),
 ("yufka", r"yufka|milföy|lavaş|\bpide"), ("peynir", r"peynir|kaşar|lor\b|hellim"),
 ("yogurt", r"yoğurt"), ("sut", r"\bsüt\b|süt\s|\bsütle"), ("ceviz", r"ceviz|badem|fındık|fıstık"), ("irmik", r"irmik"),
]
def malzemeler(t):
    if not t: return []
    m = t["m"].lower()
    return [k for k, rx in MALZ if re.search(rx, m)]
for y in Y:
    y["mz"] = malzemeler(y.get("tarif"))
fazla=set(T)-kullanilan
assert not fazla, fazla
s=open('sablon.html').read()
s=s.replace('/*VERI*/[]',json.dumps(Y,ensure_ascii=False)).replace('/*SAGLIKLI*/[]',json.dumps(S,ensure_ascii=False)).replace('/*RAMAZAN*/[]',json.dumps(R,ensure_ascii=False))
open('../index.html','w').write(s)
import shutil; shutil.copy('yemekler.json','yemekler-eski-idler.json')
print('yemek',len(Y),'sağlıklı',len(S),'ramazan',len(R),'tarif',sum('tarif' in x for x in Y+S+R),'boyut',len(s.encode())//1024,'KB')
