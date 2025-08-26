import argparse, os, json, time
import qrcode
from pathlib import Path
from app.security import sign_token
from app.config import BASE_DOMAIN

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--campaign', required=True)
    p.add_argument('--vehicles', nargs='+', required=True)
    p.add_argument('--output', default='./qrs')
    a=p.parse_args()
    out=Path(a.output); out.mkdir(parents=True, exist_ok=True)
    mapping={}
    for v in a.vehicles:
        token=sign_token({'campaign':a.campaign,'vehicle':v,'iat':int(time.time())})
        url=f"{BASE_DOMAIN}/r/{token}"
        img=qrcode.make(url); fname=out/f"QR_{v}.png"; img.save(fname)
        mapping[v]={'token':token,'url':url,'file':str(fname)}
        print(v, url)
    with open(out/'tokens.json','w',encoding='utf-8') as f: json.dump(mapping,f,ensure_ascii=False,indent=2)
    print(f"Generados {len(mapping)} QR en {out}")

if __name__=='__main__': main()
