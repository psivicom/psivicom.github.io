# SPDX-FileCopyrightText: 2026 Louis-Philippe Audette <louis@psivi.com>
# SPDX-License-Identifier: EUPL-1.2
#
# FAIR Open Science Software - NASA OS101 Aligned
# Repository: https://github.com/psivicom/psivicom.github.io

import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

class StigmergicCache:
    """
    AXIOM 8: Biological Epistemology.
    Content-addressable Hive Memory. Prevents redundant network foraging.
    """
    def __init__(self, base_path: str = ".wendy/hive_memory"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        
    def _hash_key(self, identifier: str) -> str:
        return hashlib.sha256(identifier.encode('utf-8')).hexdigest()
        
    def get(self, identifier: str) -> dict | None:
        key = self._hash_key(identifier)
        file_path = self.base_path / f"{key}.json"
        if file_path.exists():
            with open(file_path, 'r') as f:
                return json.load(f)
        return None
        
    def store(self, identifier: str, data: dict) -> None:
        key = self._hash_key(identifier)
        file_path = self.base_path / f"{key}.json"
        # Inject Zulu provenance (AXIOM 6)
        data["_provenance"] = {
            "cached_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
            "identifier": identifier
        }
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
