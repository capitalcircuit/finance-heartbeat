# Binance USDT perpetuals, hourly candles + funding, monthly files 2023-12..2026-11, incl. delisted symbols
import urllib.request,re,io,zipfile,sys,time,numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
D=Path(__file__).with_name("bn_big_candle"); D.mkdir(exist_ok=True); B="https://data.binance.vision/"
def get(u,n=3):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code==404: return None
        except Exception: pass
        time.sleep(1+k)
def ls(prefix):
    out=[];m=""
    while True:
        x=get(f"https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix={prefix}&marker={m}").decode()
        p=re.findall(r"<CommonPrefixes><Prefix>([^<]+)</Prefix>",x); out+=p or re.findall(r"<Key>([^<]+\.zip)</Key>",x)
        n=re.search(r"<NextMarker>([^<]+)</NextMarker>",x)
        if "<IsTruncated>true" not in x or not n: return out
        m=n[1]
syms=[p.split("/")[-2] for p in ls("data/futures/um/monthly/klines/")]; syms=[s for s in syms if s.endswith("USDT")]
print(len(syms),"symbols",flush=True)
M=[f"{y}-{m:02d}" for y in range(2023,2027) for m in range(1,13) if "2023-12"<=f"{y}-{m:02d}"<="2026-11"]
def rows(b):
    z=zipfile.ZipFile(io.BytesIO(b)); t=z.read(z.namelist()[0]).decode().splitlines(); return [l.split(",") for l in t if l[:1].isdigit()]
def one(s):
    try: one_(s)
    except Exception as e: print("skip",s,str(e)[:80],flush=True)
def one_(s):
    f=D/f"{s}.npz"
    if f.exists(): return
    K=[];F=[]
    have={k[-11:-4] for k in ls(f"data/futures/um/monthly/klines/{s}/1h/")}
    for m in M:
        if m not in have: continue
        b=get(f"{B}data/futures/um/monthly/klines/{s}/1h/{s}-1h-{m}.zip")
        if b: K+=[[float(r[i]) for i in (0,1,2,3,4,7)] for r in rows(b)]
        b=get(f"{B}data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{m}.zip")
        if b: F+=[[float(r[0]),float(r[-1])] for r in rows(b)]
    if K: np.savez_compressed(f,k=np.array(K),f=np.array(F))
with ThreadPoolExecutor(24) as ex:
    for i,_ in enumerate(ex.map(one,syms)):
        if i%50==0: print(i,flush=True)
print("done",len(list(D.glob("*.npz"))))
