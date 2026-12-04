#!/usr/bin/env python3
"""
WENDY TSM COMPILER :: BIOLOGICAL INGRESS & OCTONIONIC MANIFOLD
===============================================================
Target: psivicom/psivicom.github.io
Steward: Emperor ♠️🪽
Protocol: NASA POWER API -> 8D Octonionic Gradients -> App Doctrine
"""
import json
import math
import os
import sys
import logging
import requests
from datetime import datetime, timezone, timedelta
from pathlib import Path

# --- SOVEREIGN LOGGING ---
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s.%(msecs)03dZ] %(levelname)s: %(message)s',
    datefmt='%Y-%m-%dT%H:%M:%S',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logging.Formatter.converter = lambda *args: datetime.now(timezone.utc).timetuple()

# --- ENVIRONMENTAL TOPOLOGY (Goldstream Apiary) ---
APIARY_LAT = 48.46059
APIARY_LON = -123.54733
THERMAL_DROP_14G = 490.0
THERMAL_DROP_SOKE = 172.0
ELEVATION_DELTA = THERMAL_DROP_14G - THERMAL_DROP_SOKE  # 318m

# --- MATHEMATICAL INVARIANTS ---
PHI = 1.618033988749895
THETA_108 = math.radians(108.0)

# --- STATE MANAGEMENT ---
REPO_ROOT = Path(__file__).resolve().parent.parent
STATE_FILE = REPO_ROOT / ".wendy_state.json"

def get_zulu_timestamp() -> str:
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

def fetch_nasa_power_telemetry() -> dict:
    """
    [AXIOM 5] NASA_Open_Science: Ingests real-world physical gradients 
    for the Goldstream Apiary via the NASA POWER API. Zero-cost, open data.
    """
    # Calculate date range (Yesterday to ensure complete daily aggregates)
    end_date = datetime.now(timezone.utc) - timedelta(days=1)
    start_date = end_date - timedelta(days=1)
    
    params = {
        "parameters": "T2M,RH2M,PS,ALLSKY_SFC_SW_DWN,WS10M,PRECTOTCORR",
        "community": "RE", # Renewable Energy / Agroclimatology
        "longitude": APIARY_LON,
        "latitude": APIARY_LAT,
        "start": start_date.strftime("%Y%m%d"),
        "end": end_date.strftime("%Y%m%d"),
        "format": "JSON"
    }
    
    url = "https://power.larc.nasa.gov/api/temporal/daily/point"
    
    try:
        logging.info(f"Querying NASA POWER API for Goldstream Apiary ({APIARY_LAT}N, {APIARY_LON}W)...")
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        
        # Extract the most recent daily values
        props = data["properties"]["parameter"]
        latest_date = list(props["T2M"].keys())[-1]
        
        return {
            "thermal": props["T2M"][latest_date],          # °C
            "humidity": props["RH2M"][latest_date],        # %
            "barometric": props["PS"][latest_date] / 100,  # kPa (converted from Pa)
            "solar": props["ALLSKY_SFC_SW_DWN"][latest_date], # kWh/m^2/day
            "wind": props["WS10M"][latest_date],           # m/s
            "precip": props["PRECTOTCORR"][latest_date]    # mm/day
        }
    except Exception as e:
        logging.warning(f"NASA POWER API failed ({e}). Falling back to topological defaults.")
        return {
            "thermal": 8.5, "humidity": 82.0, "barometric": 101.3,
            "solar": 1.2, "wind": 2.5, "precip": 4.0
        }

def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            logging.error("State file corrupted. Re-initializing Genesis Mesh.")
            
    return {
        "domain": "psivicom.github.io",
        "steward": "Emperor ♠️🪽",
        "evolution_counter": 0,
        "last_heartbeat": get_zulu_timestamp(),
        "learned_patterns": {}
    }

def compile_mutation(state: dict, nasa_data: dict) -> dict:
    cycle = state.get("evolution_counter", 0) + 1
    
    # Map physical Earth data to the 7 Imaginary Axes of the [8_1_7] Octonion
    # 1. Thermal Drop (Modulated by NASA T2M and elevation delta)
    g1_thermal = (nasa_data["thermal"] * 0.1) + (ELEVATION_DELTA * math.cos(THETA_108 * cycle))
    
    # 2. Phenology (Proxy: Cumulative heat / solar interaction)
    g2_phenology = nasa_data["solar"] * nasa_data["thermal"] * 0.05
    
    # 3. Acoustic Resonance (Proxy: Wind speed affecting hive entrance/foraging)
    g3_acoustic = nasa_data["wind"] * 10.0
    
    # 4. Barometric/Humidity (Combined pressure and moisture gradient)
    g4_barometric = nasa_data["barometric"] + (nasa_data["humidity"] * 0.01)
    
    # 5. Solar Radiation (Direct NASA ingress)
    g5_solar = nasa_data["solar"] * 100.0
    
    # 6. Topological Holes (Proxy: Precipitation altering soil moisture/forage topology)
    g6_topology = nasa_data["precip"] * 5.0
    
    # 7. Entropic Friction (Carried over from previous compost cycles, default 0)
    g7_entropy = state.get("entropic_friction", 0.0)
    
    # Update state with physical gradients
    state["thermal_drop"] = g1_thermal
    state["phenology"] = g2_phenology
    state["acoustic"] = g3_acoustic
    state["barometric"] = g4_barometric
    state["solar"] = g5_solar
    state["topology"] = g6_topology
    state["entropy"] = g7_entropy
    
    state["evolution_counter"] = cycle
    state["last_heartbeat"] = get_zulu_timestamp()
    
    logging.info(f"Cycle {cycle} Crystallized. 8D Manifold mapped to physical Earth.")
    return state

def save_state(state: dict):
    temp_file = STATE_FILE.with_suffix('.json.tmp')
    with open(temp_file, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=2)
    os.replace(temp_file, STATE_FILE)
    logging.info(f"TSM State crystallized to {STATE_FILE.name}")

def main():
    logging.info("=" * 50)
    logging.info("WENDY TSM COMPILER :: BIOLOGICAL INGRESS EXECUTION")
    logging.info("=" * 50)
    
    nasa_data = fetch_nasa_power_telemetry()
    state = load_state()
    state = compile_mutation(state, nasa_data)
    save_state(state)
    
    logging.info("Doctrine Payload Staged. Awaiting Runner Execution.")

if __name__ == "__main__":
    main()
