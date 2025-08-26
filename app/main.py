from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from jinja2 import Environment, FileSystemLoader
import os
from .config import WHATSAPP_URL, BASE_DOMAIN
from .database import init_db, engine
from .security import verify_token
from .antifraud import score_event

app = FastAPI(title='QR Tracker MVP')
templates = Environment(loader=FileSystemLoader('app/templates'))

@app.on_event('startup')
def startup(): init_db()

@app.get('/', response_class=HTMLResponse)
def home():
    tpl = templates.get_template('home.html')
    return tpl.render(base_domain=BASE_DOMAIN)

@app.get('/r/{token}', response_class=HTMLResponse)
def redirector(token: str):
    try:
        payload = verify_token(token)
    except Exception as e:
        raise HTTPException(status_code=403, detail=str(e))
    tpl = templates.get_template('interstitial.html')
    return tpl.render(token=token, campaign=payload.get('campaign'), vehicle=payload.get('vehicle'))

@app.post('/api/hit/confirm')
async def hit_confirm(request: Request):
    data = await request.json()
    token = data.get('token'); cookie_id = data.get('cookie_id'); device_fp = data.get('device_fp')
    ua = request.headers.get('user-agent','')
    client_host = request.client.host if request.client else '0.0.0.0'
    ip = client_host; asn = 'asn0'
    try:
        payload = verify_token(token)
    except Exception:
        return JSONResponse({'ok':False,'error':'bad token'}, status_code=400)
    campaign = payload.get('campaign','campaign'); vehicle = payload.get('vehicle','vehicle')
    score, verdict = score_event(vehicle=vehicle, ip=ip, asn=asn, device_fp=device_fp or (cookie_id or ua))
    geo_user = data.get('geo_user') or {}
    with engine.begin() as conn:
        conn.execute("""
            INSERT INTO hits(token,campaign,vehicle,ip,asn,country,city,user_agent,cookie_id,device_fp,
                             geo_user_lat,geo_user_lng,geo_ip_lat,geo_ip_lng,verdict,score)
            VALUES(:token,:campaign,:vehicle,:ip,:asn,'','','',:cookie_id,:device_fp,:g1,:g2,NULL,NULL,:verdict,:score)
        """, dict(token=token,campaign=campaign,vehicle=vehicle,ip=ip,asn=asn,
                  cookie_id=cookie_id,device_fp=device_fp,g1=geo_user.get('lat'),g2=geo_user.get('lng'),
                  verdict=verdict,score=score))
    redirect_url = os.getenv('WHATSAPP_URL', WHATSAPP_URL)
    return JSONResponse({'ok':True,'verdict':verdict,'score':score,'redirect_url':redirect_url})
