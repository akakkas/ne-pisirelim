# Tüm veriyi üretir, tarifleri ekler, index.html'i kurar
import json, subprocess, sys
for s in ['veri2.py','saglikli.py','ramazan.py','gun.py']: subprocess.run([sys.executable, s], check=True, stdout=subprocess.DEVNULL)
GT={}; exec(open('gun.py').read().split('json.dump')[0], GT)
T={k:v for k,v in GT['TARIF'].items() if v[1]}
for f in ['corba','ana1','ana2','yan_salata','tatli','saglikli','bolge','bolge2','dunya1','dunya2','ev2']:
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
G=ekle('gun.json', lambda y: y['k']!='sahuryan')
GUNSALATA = set("Kısır|Patates salatası|Rus salatası|Mercimek köftesi|Çerkez tavuğu|Humus|Haydari|Zeytinyağlı yaprak sarma|Babagannuş|Piyaz|Fava|Muhammara|Sigara böreği|Atom (yoğurtlu acı biber)|Girit ezmesi|Tabule|Yoğurtlu havuç|Gavurdağı salatası|Şakşuka (kabaksız)|Zeytinyağlı biber dolması|Tarator (cevizli)".split("|"))
for y in Y:
    if y['ad'] in GUNSALATA: y['f'] = y['f'] + ['gunsalata']
assert len([y for y in Y if 'gunsalata' in y['f']]) == len(GUNSALATA)

# ---- Dolapta ne var: tariflerden ana malzemeleri çıkar ----
import re
MALZ = [
 ("kuzu", r"kuzu|koyun"), ("sakatat", r"ciğer(?!siz)|işkembe|kelle|paça|şırdan|böbrek|dalak"), ("salatalik", r"salatalık"), ("kiyma", r"kıyma"), ("dana", r"dana (eti|bonfile|antrikot|but|incik)|kuşbaşı dana|kemikli dana|dana eti|bonfile|antrikot"), ("tavuk", r"tavuk(?! suyu| veya et suyu)"),
 ("balik", r"levrek|çipura|hamsi|sardalya|palamut|mezgit|alabalık|lüfer|çinekop|uskumru|somon|kefali|balık|ton balığı"),
 ("yumurta", r"yumurta"), ("patates", r"patates"), ("patlican", r"patlıcan"),
 ("biber", r"(?<!pul )(?<!toz )(?<!kara)\bbiber(?!\s*salça)"), ("domates", r"domates(?!\s*salça)"),
 ("ispanak", r"ıspanak|pazı|semizotu|ebegümeci|karalahana|kara lahana"), ("lahana", r"lahana"), ("bezelye", r"bezelye"), ("fasulye", r"taze fasulye|barbunya(?! \(veya)"),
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

# ---- yemediklerimiz etiketleri (ilk açılış kurulumu) ----
YEMEZ = [
 ("kuzu", r"kuzu|koyun"), ("sakatat", r"ciğer(?!siz)|işkembe|kelle|paça|şırdan|böbrek|mumbar|dalak"),
 ("balik", r"balık|levrek|çipura|hamsi|sardalya|palamut|mezgit|alabalık|lüfer|çinekop|uskumru|somon|kefal|ton balığı|midye|ahtapot|karides|kalamar|lakerda"),
 ("patlican", r"patlıcan|karnıyarık|ali nazik|babagannuş|mutabbel|beğendi"), ("mantar", r"mantar"), ("bamya", r"bamya"),
 ("pirasa", r"pırasa"), ("karnabahar", r"karnabahar|gobi"), ("brokoli", r"brokoli"), ("kabak", r"\bkabak(?!sız| tatlı)|mücver"),
 ("enginar", r"enginar"), ("kereviz", r"kereviz"), ("zeytinyagli", r"^zeytinyağlı"),
]
def yemez(y):
    ad = y["ad"].lower(); m = (y.get("tarif") or {}).get("m", "").lower()
    out = []
    for k, rx in YEMEZ:
        if k == "zeytinyagli":
            if re.search(rx, ad): out.append(k)
        elif re.search(rx, ad + " | " + m): out.append(k)
    return out
for L in (Y, S, R, G):
    for y in L:
        z = yemez(y)
        if z: y["yz"] = z
fazla=set(T)-kullanilan
assert not fazla, fazla
s=open('sablon.html').read()
s=s.replace('/*VERI*/[]',json.dumps(Y,ensure_ascii=False)).replace('/*SAGLIKLI*/[]',json.dumps(S,ensure_ascii=False)).replace('/*RAMAZAN*/[]',json.dumps(R,ensure_ascii=False)).replace('/*GUN*/[]',json.dumps(G,ensure_ascii=False))
open('../index.html','w').write(s)
import shutil; shutil.copy('yemekler.json','yemekler-eski-idler.json')
print('yemek',len(Y),'sağlıklı',len(S),'ramazan',len(R),'gün',len(G),'tarif',sum('tarif' in x for x in Y+S+R),'boyut',len(s.encode())//1024,'KB')
