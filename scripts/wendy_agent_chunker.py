#!/usr/bin/env python3
"""
WENDY Agent Load Chunker & Dispatcher
Prevents cognitive bottlenecks by sorting swarm drops into parallel processing queues.
Uses atomic file moves and strict OS-level mutex to prevent race conditions.
"""
import os
import sys
import shutil
import logging
import fcntl
from datetime import datetime, timezone
from collections import defaultdict

class ZuluFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None):
        return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

def zulu_now(): return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s', handlers=[logging.StreamHandler(sys.stdout)])
logging.getLogger().handlers[0].setFormatter(ZuluFormatter())
logger = logging.getLogger("WENDY_Chunker")

DROP_ZONE = "raw_input_stream/swarm_drops"
CHUNK_ZONE = "raw_input_stream/swarm_chunks_processing"
LOCK_FILE = "/tmp/wendy_chunker.lock"

# Define Cognitive Queues based on file extensions
QUEUES = {
    "geospatial_maps": [".geojson"],
    "bare_metal_cortex": [".zig", ".s", ".c"],      # Routes to wendy-cortex / ARM64
    "state_machines": [".fth", ".f"],               # Routes to Forth dictionaries
    "concurrent_logic": [".go"],                    # Routes to Go mesh
    "python_actuators": [".py"]                     # Routes to wendy_core actuators
}

def acquire_chunker_lock():
    """Strict mutex to prevent parallel CI runners from corrupting the chunk queues."""
    fd = os.open(LOCK_FILE, os.O_CREAT | os.O_RDWR)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return fd
    except BlockingIOError:
        logger.warning("Chunker lock held by another agent. Exiting cleanly to prevent race conditions.")
        sys.exit(0)

def route_to_queue(filename):
    ext = os.path.splitext(filename)[1].lower()
    for queue_name, extensions in QUEUES.items():
        if ext in extensions:
            return queue_name
    return "unclassified_logic"

def chunk_and_dispatch():
    lock_fd = acquire_chunker_lock()
    try:
        if not os.path.exists(DROP_ZONE):
            logger.info(f"{DROP_ZONE} is empty. No loads to chunk.")
            return

        os.makedirs(CHUNK_ZONE, exist_ok=True)
        batch_id = zulu_now().replace(':', '-')
        
        # Categorize the swarm load
        categorized = defaultdict(list)
        for f in os.listdir(DROP_ZONE):
            if os.path.isfile(os.path.join(DROP_ZONE, f)):
                queue = route_to_queue(f)
                categorized[queue].append(f)

        # Atomically move files into processing chunks
        for queue_name, files in categorized.items():
            if not files: continue
            
            chunk_dir = os.path.join(CHUNK_ZONE, queue_name, f"batch_{batch_id}")
            os.makedirs(chunk_dir, exist_ok=True)
            
            logger.info(f"Dispatching {len(files)} artifacts to Agent Queue: {queue_name}")
            for f in files:
                src = os.path.join(DROP_ZONE, f)
                dst = os.path.join(chunk_dir, f)
                shutil.move(src, dst) # Atomic move prevents double-processing

        logger.info(f"Chunking sequence finalized cleanly at {zulu_now()}. Ready for actuator ingestion.")
        
    finally:
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        os.close(lock_fd)

if __name__ == "__main__":
    chunk_and_dispatch()
