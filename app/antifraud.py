from collections import defaultdict
import time
from typing import Tuple
DEDUP_DEVICE = {}
RATE_IP_MIN = defaultdict(list)
RATE_ASN_MIN = defaultdict(list)
def _now(): return time.time()
def _cleanup(lst, window=60):
    t=_now(); return [x for x in lst if t-x<=window]
def score_event(vehicle: str, ip: str, asn: str, device_fp: str) -> Tuple[int,str]:
    # Dedupe 72h por device/vehículo
    t=_now(); key=(vehicle, device_fp or '')
    ttl=DEDUP_DEVICE.get(key,0.0)
    if t<ttl: return (20,'fraud')
    DEDUP_DEVICE[key]=t+72*3600
    # Rate por IP (máx 5/min)
    ipk=(vehicle, ip or '0.0.0.0'); RATE_IP_MIN[ipk]=_cleanup(RATE_IP_MIN[ipk]); RATE_IP_MIN[ipk].append(t)
    if len(RATE_IP_MIN[ipk])>5: return (30,'suspicious')
    # Rate por ASN (máx 30/min)
    asnk=(vehicle, asn or 'asn0'); RATE_ASN_MIN[asnk]=_cleanup(RATE_ASN_MIN[asnk]); RATE_ASN_MIN[asnk].append(t)
    if len(RATE_ASN_MIN[asnk])>30: return (30,'suspicious')
    return (80,'valid')
