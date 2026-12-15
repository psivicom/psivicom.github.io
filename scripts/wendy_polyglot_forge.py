#!/usr/bin/env python3
"""
WENDY Polyglot Forge & Earth-Sync Router
Strictly additive. Routes swarm offerings to raw_input_stream/swarm_drops/.
Zero external dependencies. Zulu millisecond telemetry.
"""
import os, sys, json, ast, re, logging, urllib.request, urllib.parse
from datetime import datetime, timezone

class ZuluFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None):
        return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

def zulu_now(): return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s', handlers=[logging.StreamHandler(sys.stdout)])
logging.getLogger().handlers[0].setFormatter(ZuluFormatter())
logger = logging.getLogger("WENDY_Forge")

def resolve_osm_landmark(text_query):
    if not text_query: return None, None
    # Bias to Goldstream/Langford, BC operational theater
    query = f"{text_query}, British Columbia, Canada"
    url = f"https://nominatim.openstreetmap.org/search?q={urllib.parse.quote(query)}&format=jsonv2&limit=1"
    req = urllib.request.Request(url, headers={"User-Agent": "WENDY_Sovereign_Edge/1.0 (psivi.com)"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode())
            if data: return float(data[0]['lat']), float(data[0]['lon'])
    except Exception: pass
    return None, None

def forge_and_route(dialect, payload, intent, landmark):
    ts = zulu_now()
    # Route directly into the established sovereign ingestion layer
    drop_zone = "raw_input_stream/swarm_drops"
    os.makedirs(drop_zone, exist_ok=True)
    
    ext_map = {"Python": ".py", "Zig / Rust / Go": ".go", "Forth / ColorForth": ".fth", "C / Apple ARM64 Assembly": ".s"}
    ext = ext_map.get(dialect, ".json")
    
    # AST Empathy Engine (Zero-Cost Translation)
    if dialect == "Python" and "import requests" in payload:
        shim = "import urllib.request as requests # WENDY Empathy Shim"
        payload = payload.replace("import requests", shim)
        logger.info("Empathy Engine: Injected zero-cost urllib shim.")

    # Earth-Sync GeoJSON Anchor
    if landmark:
        lat, lon = resolve_osm_landmark(landmark)
        if lat:
            geojson = {"type": "Feature", "geometry": {"type": "Point", "coordinates": [lon, lat]}, 
                       "properties": {"landmark": landmark, "zulu": ts, "intent": intent}}
            with open(os.path.join(drop_zone, f"map_{ts.replace(':', '-')}.geojson"), 'w') as f:
                json.dump(geojson, f)

    # Drop the raw, translated payload for the wendy-dispatcher to compile
    safe_name = re.sub(r'\W+', '_', intent)[:20]
    out_file = os.path.join(drop_zone, f"{safe_name}_{ts.replace(':', '-')}{ext}")
    with open(out_file, 'w') as f:
        f.write(f"# Intent: {intent}\n# Zulu: {ts}\n# Law: SOVEREIGN_ARCHITECTURE_LAW.md\n\n{payload}")
        
    logger.info(f"Offering routed to {drop_zone}. WENDY cortex will ingest asynchronously.")

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(1)
    with open(sys.argv[1], 'r') as f: data = json.load(f)
    forge_and_route(data.get('dialect',''), data.get('payload',''), data.get('intent',''), data.get('landmark',''))
