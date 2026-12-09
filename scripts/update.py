"""Her gün çalışır: rapçilerin YouTube kanallarındaki yeni şarkıları data/artists.json'a ekler."""
import json,re,subprocess,sys,datetime,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AP=os.path.join(ROOT,"data","artists.json"); NP=os.path.join(ROOT,"data","new.json")
bad=re.compile(r"teaser|kamera arkas|lyric|söz|soz|behind|röportaj|fragman|trailer|shorts|making|podcast|vlog|canlı yayın|live stream|reaction|#",re.I)
def clean(t,n):
    t=re.sub(r"\s*[\(\[]\s*(official|resmi|video|music|audio|prod|klip|4k|hd|lirik|visualizer)[^\)\]]*[\)\]]","",t,flags=re.I)
    t=re.sub(r"^\s*"+re.escape(n)+r"\s*[-–—:|]\s*","",t,flags=re.I)
    return t.strip(" -–|") or t
data=json.load(open(AP,encoding="utf-8"))
try: new=json.load(open(NP,encoding="utf-8"))
except Exception: new=[]
today=datetime.date.today().isoformat(); added=0
for a in data:
    if not a.get("cid"): continue
    try:
        r=subprocess.run([sys.executable,"-m","yt_dlp","--flat-playlist","--playlist-end","25","--print","%(id)s|%(title)s|%(duration)s",f"https://www.youtube.com/channel/{a['cid']}/videos"],capture_output=True,text=True,timeout=180)
    except Exception as e:
        print("hata",a["n"],e); continue
    have={s[0] for s in a["songs"]}; fresh=[]
    for ln in r.stdout.splitlines():
        p=ln.split("|")
        if len(p)<3: continue
        vid,t,d=p[0],"|".join(p[1:-1]),p[-1]
        try: d=int(float(d))
        except: continue
        if vid in have or not(60<=d<=600) or bad.search(t): continue
        fresh.append([vid,clean(t,a["n"]),d])
    if fresh:
        a["songs"]=fresh+a["songs"]; added+=len(fresh)
        for s in fresh: new.insert(0,{"id":s[0],"title":s[1],"artist":a["n"],"date":today})
        print(a["n"],"+",len(fresh))
new=new[:40]
json.dump(data,open(AP,"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
json.dump(new,open(NP,"w",encoding="utf-8"),ensure_ascii=False)
print("toplam yeni:",added)
