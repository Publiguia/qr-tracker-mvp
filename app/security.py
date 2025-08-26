import base64, hmac, hashlib, json, time
from .config import SECRET_KEY
def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()
def b64url_decode(s: str) -> bytes:
    pad = '=' * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)
def sign_token(payload: dict) -> str:
    body = b64url(json.dumps(payload, separators=(',', ':')).encode())
    sig = hmac.new(SECRET_KEY.encode(), body.encode(), hashlib.sha256).digest()
    return f"{body}.{b64url(sig[:12])}"
def verify_token(token: str) -> dict:
    body, sig = token.split('.')
    expected = hmac.new(SECRET_KEY.encode(), body.encode(), hashlib.sha256).digest()
    if b64url(expected[:12]) != sig:
        raise ValueError("Bad signature")
    payload = json.loads(b64url_decode(body))
    if 'iat' in payload and time.time() - payload['iat'] > 60*60*24*180:
        raise ValueError("Token expired (180d)")
    return payload
