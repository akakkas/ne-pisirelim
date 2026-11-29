import json, re
exec(open('/home/claude/np-repo/kaynak/veri.py').read().split("json.dump")[0])
OLMAZ = set("""Ezogelin çorbası|Nohut çorbası|Toyga çorbası|Tarhana çorbası|Terbiyeli tavuk çorbası|Düğün çorbası (dana etiyle)|Un çorbası (tereyağlı)|Bulgur çorbası (domatesli)|Patates çorbası|Havuç çorbası|Mantar çorbası|Mısır çorbası|Kapuska (kıymalı lahana)|Fırında köfte patates|Izgara / tava köfte|Cızbız köfte|Ekşili köfte|Kıymalı fırın makarna|Etli kuru barbunya|Tavuk şiş (fırın / tava)|Tavuk köfte|Tavuklu bezelye|Tavuk güveç (sebzeli, kabaksız)|Tavuklu patates yemeği|Tavuk kapama (pilavlı)|Palamut (tava / ızgara)|Mezgit tava|Alabalık (tava / fırın)|Fırın makarna (beşamelli)|Firik pilavı|Piyaz|Kısır|Mercimek köftesi|Yoğurtlu havuç|Zeytinyağlı taze fasulye|Zeytinyağlı barbunya|Zeytinyağlı bezelye|Zeytinyağlı biber dolması|Zeytinyağlı yaprak sarma|Zeytinyağlı lahana sarması|Muhallebi|Keşkül|Ekmek kadayıfı|Güllaç|Fırında tarçınlı elma""".split("|"))
ARADA = set("Yeşil mercimek çorbası|Domates çorbası|Tavuk suyu şehriye çorbası|Sebze çorbası (havuç, patates, bezelye)|Patates musakka|Ali Nazik|Mantı|Fırında tavuk but ve patates|Fırın patates|Haydari|Yoğurtlu patlıcan|Ev pudingi (kakaolu / vanilyalı)|Ayva tatlısı".split("|"))
AY = {"Kış":[12,1,2],"İlkbahar":[3,4,5],"Yaz":[6,7,8],"Sonbahar":[9,10,11]}
KAT = {"Çorba":"corba","Ana yemek":"ana","Yanında":"yan","Salata / meze":"salata","Tatlı":"tatli"}
out=[]; seen=set()
ESKI = {x["ad"]: x["id"] for x in json.load(open('/home/claude/np-repo/kaynak/yemekler-eski-idler.json'))}
_yeni = [max([500] + list(ESKI.values()))]
def YENI_ID():
    _yeni[0] += 1; return _yeni[0]
OSMANLI = set("Düğün çorbası (dana etiyle)|Terbiyeli tavuk çorbası|Tarhana çorbası|Yayla çorbası|Arabaşı çorbası (tavuklu)|Tutmaç çorbası|Hünkar beğendi (dana)|Kadınbudu köfte|Tas kebabı (dana)|Elbasan tava (dana etiyle)|Su böreği|Hasanpaşa köfte|Karnıyarık|Yaprak sarma (kıymalı)|Lahana sarması (kıymalı)|Patlıcan musakka|İçli köfte|Kağıt kebabı (dana)|Etli bamya|İç pilav (ciğersiz)|Perde pilavı (tavuklu)|Nohutlu pilav|Sade pirinç pilavı|Şehriyeli pirinç pilavı|Fava|Humus|Haydari|Cacık|Pancar salatası|Patlıcan salatası (köz)|Muhammara|Tavuk göğsü (tatlı)|Kazandibi|Zerde|Aşure|Keşkül|Muhallebi|Güllaç|Ekmek kadayıfı|Revani|Baklava (hazır yufkayla)|Ayva tatlısı|Lokma|Sütlaç|İrmik helvası|Un helvası|Şekerpare".split("|"))
for kat, ad, _, mev, tur, sure, ag, not_ in R:
    assert ad not in seen; seen.add(ad)
    aylar = list(range(1,13)) if mev=="Tüm yıl" else sorted(sum([AY[x.strip()] for x in mev.split(",")],[]))
    n = (not_ or "")
    d = {"id": ESKI.get(ad) or YENI_ID(), "k": KAT[kat], "ad": ad, "ay": aylar, "tur": tur, "sure": sure, "ag": ag, "not": n,
         "w": 0.35 if ad in ARADA else 1}
    f=[]
    if "ıslat" in n: f.append("islat")
    if "marine" in n: f.append("marine")
    if "Zahmetli" in n or ad.startswith("İçli") or ad.startswith("Hünkar") or ad.startswith("Keledoş"): f.append("zahmetli")
    if "Pilav gelmez" in n or "pilav var" in n: f.append("pilavyok")
    if re.search(r"patates", ad, re.I): f.append("patates")
    if re.search(r"patlıcan|karnıyarık|ali nazik", ad, re.I): f.append("patlican")
    if re.search(r"dolma|sarma|karnıyarık|musakka|ıspanak|mantı|börek|ali nazik|kebab", ad, re.I): f.append("yogurtister")
    if ad in ("Lebeniye çorbası",): f.append("nohut")
    if ad in ("Aşure","Lokma"): f.append("nadir")
    if ad == "Baklava (hazır yufkayla)": f.append("ozel")
    if False and ad.split(" (")[0] in ("Yaprak sarma","Lahana sarması","Et güveç","Dana sote","Tas kebabı","Orman kebabı","Dana kavurma","Hünkar beğendi","İçli köfte","Karnıyarık","Patlıcan kebabı","Biber dolması","Kadınbudu köfte"): f.append("misafir")
    if ad.startswith("İnci kefali"): d["yasak"]=[[4,15],[7,15]]
    if ad.startswith("Hamsi"): d["yasak"]=[[4,15],[9,1]]
    if ad.startswith("Yok"): f.append("yok")
    if ad.startswith("Turşu"): f.append("tursu")
    if ad.startswith("Mevsim meyvesi"): f.append("meyve")
    if ad.startswith("Cacık"): f.append("cacik")
    gi = R.index([kat, ad, _, mev, tur, sure, ag, not_])
    if GENEL_BAS <= gi < SARAY_BAS or gi >= SEBZE_BAS: f.append("genel"); d["w"] = 0.6
    if SARAY_BAS <= gi < SEBZE_BAS: f += ["saray", "osmanli"]
    if ad in OSMANLI: f.append("osmanli")
    if ad in OLMAZ or gi >= SEBZE_BAS: f.append("olmaz")
    if "Zahmetli" in n: f.append("zahmetli")
    if "pilav var" in n or "Pilav gelmez" in n: f.append("pilavyok")
    if "marine" in n and "marine" not in f: f.append("marine")
    # misafir: ana yemek = et yemekleri; sarma/dolma/içli köfte/börek = ara sıcak
    if kat == "Ana yemek" and (tur == "Et" or ad.split(" (")[0] in ("Karnıyarık","Patlıcan kebabı","Kadınbudu köfte","Tepsi kebabı","Fırında beyti","Tavuk tandır","Maklube","Perde pilavı")): f.append("misafirana")
    if re.search(r"sarma|dolma|içli köfte|börek|böreğ", ad, re.I): f.append("arasicak")
    if ad.startswith(("Komposto","Ev pudingi","Mevsim meyvesi","Turşu")): f.append("gunluk")
    d["f"]=sorted(set(f)); out.append(d)
json.dump(out, open('/home/claude/np-repo/kaynak/yemekler.json','w'), ensure_ascii=False)
from collections import Counter
print(len(out), Counter(x['k'] for x in out)); print('osmanli', Counter(x['k'] for x in out if 'osmanli' in x['f'])); print('olmaz', sum('olmaz' in x['f'] for x in out))
eski=json.load(open('/home/claude/np-repo/kaynak/yemekler-eski-idler.json'))
yeni={x['ad']:x['id'] for x in out}
assert all(yeni[x['ad']]==x['id'] for x in eski), 'id değişti'
assert len(set(yeni.values()))==len(out)
assert not (OSMANLI - set(yeni)), OSMANLI - set(yeni)
