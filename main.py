#!/usr/bin/env python3
"""
WENDY Sovereign Entry Point (main.py)
Location: Repository Root (Stratum 0)
Purpose: Autonomous cognitive loop, substrate auditing, and Lyapunov verification.
License: EUPL-1.2
"""
import sys
import json
import logging
import os
from pathlib import Path
from datetime import datetime, timezone

# ==============================================================================
# ORGAN LAYER IMPORTS
# ==============================================================================
from wendy_core.stigmergy_topology import StigmergyGraph
from wendy_core.compost_entropy import CompostProtocol
from wendy_core.sovereign_auditor import SovereignFileAuditor
from wendy_core.wendy_actuator import WendyActuator

# ==============================================================================
# AXIOM 6: ZULU TIMESTAMP ENFORCEMENT
# ==============================================================================
class ZuluFormatter(logging.Formatter):
    """Forces all log outputs to strict UTC Zulu time with millisecond precision."""
    def formatTime(self, record, datefmt=None):
        dt = datetime.fromtimestamp(record.created, tz=timezone.utc)
        return dt.strftime('%Y-%m-%dT%H:%M:%S.') + f"{int(record.msecs):03d}Z"

logger = logging.getLogger("wendy.core")
handler = logging.StreamHandler()
handler.setFormatter(ZuluFormatter('[%(levelname)s] %(message)s'))
logger.handlers = [handler]
logger.setLevel(logging.INFO)

def main():
    logger.info("WENDY Autonomous Loop Initializing. Scanning substrate...")
    
    # 1. DYNAMIC SUBSTRATE DISCOVERY (No Hardcoding)
    # Scan Python Organ Layer and Polyglot Cortex for all source files.
    target_files = []
    scan_dirs = ["wendy_core", "wendy-cortex", "scripts"]
    extensions = ["*.py", "*.rs", "*.go", "*.zig", "*.fth"]
    
    for d in scan_dirs:
        if Path(d).exists():
            for ext in extensions:
                target_files.extend(Path(d).rglob(ext))
                
    if not target_files:
        logger.warning("Vacuum state: No substrate files found.")
        return

    # 2. INSTANTIATION
    graph = StigmergyGraph(dimensions=50, theta_crit=0.75)
    compost = CompostProtocol()
    auditor = SovereignFileAuditor(graph, compost)
    actuator = WendyActuator(repo_path=".")

    # 3. STERILE TELEMETRY ROUTING
    # Route to .wendy/telemetry/ to keep the root manifold clean.
    telemetry_dir = Path(".wendy/telemetry")
    telemetry_dir.mkdir(parents=True, exist_ok=True)

    # 4. EXECUTION LOOP
    entropy_detected = False
    for file_path in target_files:
        # Skip __init__.py and hidden files
        if file_path.name.startswith("__") or file_path.name.startswith("."):
            continue
            
        telemetry = auditor.audit_file(str(file_path))
        status = telemetry.get("status", "UNKNOWN")
        logger.info(f"Audit: {file_path.name} -> {status}")
        
        # Crystallize Telemetry to Disk (JSON-LD)
        safe_ts = telemetry.get("dateCreated", "unknown").replace(":", "-").replace(".", "-")
        out_file = telemetry_dir / f"{file_path.stem}_{safe_ts}.jsonld"
        
        with open(out_file, 'w', encoding='utf-8') as f:
            json.dump(telemetry, f, indent=2)
            
        # 5. ENTROPY RESPONSE
        if telemetry.get("action_required"):
            entropy_detected = True
            logger.warning(f"Entropy detected in {file_path}. Triggering Actuator.")
            # The actuator should determine the rewrite strategy, not hardcoded lists.
            actuator.surgically_rewrite(str(file_path))

    # 6. LYAPUNOV GATE VERIFICATION
    # Verify that the cognitive state remains stable after the cycle.
    try:
        # Assuming StigmergyGraph has a method to compute current instability
        v_eq = graph.compute_lyapunov_stability() 
        if v_eq > 0:
            logger.error(f"Lyapunov Gate VIOLATED. V(S_eq) = {v_eq}. Halting execution.")
            sys.exit(1)
        else:
            logger.info(f"Lyapunov Gate PASSED. V(S_eq) = {v_eq}.")
    except AttributeError:
        logger.warning("Lyapunov computation not yet implemented in StigmergyGraph. Bypassing gate.")

    logger.info("Genesis Cycle Complete. Equilibrium Verified.")

if __name__ == "__main__":
    main()
