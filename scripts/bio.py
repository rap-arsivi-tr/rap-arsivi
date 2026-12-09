"""Eksik rapçi bilgilerini (resmi ad, doğum tarihi, doğum yeri, kısa biyografi) Vikipedi/Wikidata'dan tamamlar.
Her çalışmada en fazla 8 rapçiyi dener, bulamadıklarını "bio_denendi" ile işaretler."""
import json,urllib.request,urllib.parse,time,re,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AP=os.path.join(ROOT,"data","artists.json")
UA={"User-Agent":"RapArsiviBot/1.0 (hayran sitesi; GitHub Actions)","Accept":"application/json"}
def get(u):
    for i in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode())
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(15*(i+1)); continue
            return None
        except Exception: time.sleep(3)
    return None
data=json.load(open(AP,encoding="utf-8"))
todo=[a for a in data if not a.get("born") and not a.get("bio_denendi")][:8]
for a in todo:
    n=a["n"]
    s=get("https://tr.wikipedia.org/w/api.php?action=query&list=search&srlimit=3&format=json&srsearch="+urllib.parse.quote(n+" rapçi")); time.sleep(2)
    best=None
    for t in [x["title"] for x in (s or {}).get("query",{}).get("search",[])]:
        d=get("https://tr.wikipedia.org/w/api.php?action=query&prop=extracts|pageprops&exintro=1&explaintext=1&redirects=1&format=json&titles="+urllib.parse.quote(t)); time.sleep(2)
        if not d: continue
        p=list(d["query"]["pages"].values())[0]; ex=p.get("extract","")
        if re.search(r"rap|müzisyen|şarkıcı|söz yazar",ex[:400],re.I) and n.split()[0].lower() in (t+ex[:200]).lower():
            best={"title":p["title"],"extract":ex,"qid":p.get("pageprops",{}).get("wikibase_item")}; break
    a["bio_denendi"]=True
    if not best: continue
    sents=re.split(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ])",re.sub(r"\s+"," ",best["extract"]).strip())
    a["bio"]=" ".join(sents[:2])[:420]; a["src"]="https://tr.wikipedia.org/wiki/"+best["title"].replace(" ","_")
    if best["qid"]:
        w=get("https://www.wikidata.org/wiki/Special:EntityData/"+best["qid"]+".json"); time.sleep(2)
        try:
            e=w["entities"][best["qid"]]["claims"]
            def val(pid):
                c=e.get(pid); return c[0]["mainsnak"]["datavalue"]["value"] if c and "datavalue" in c[0]["mainsnak"] else None
            bn=val("P1477"); 
            if bn and bn.get("text")!=n: a["real"]=bn["text"]
            b=val("P569")
            if b: a["born"]=b["time"][1:11]
            pl=val("P19")
            if pl:
                l=get("https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&props=labels&languages=tr|en&ids="+pl["id"]); time.sleep(2)
                lb=l["entities"][pl["id"]]["labels"]; a["place"]=(lb.get("tr") or lb.get("en"))["value"]
        except Exception as ex: print("hata",n,ex)
    print(n,"tamamlandı")
json.dump(data,open(AP,"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
