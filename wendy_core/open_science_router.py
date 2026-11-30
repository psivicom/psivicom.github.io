# SPDX-FileCopyrightText: 2026 Louis-Philippe Audette <louis@psivi.com>
# SPDX-License-Identifier: EUPL-1.2
#
# FAIR Open Science Software - NASA OS101 Aligned
# Repository: https://github.com/psivicom/psivicom.github.io

import os
import time
import logging
import requests
import xml.etree.ElementTree as ET
from typing import Dict, Any, Optional
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from .stigmergic_cache import StigmergicCache

# AXIOM 6: Zulu Time Telemetry
class ZuluFormatter(logging.Formatter):
    converter = time.gmtime
    def formatTime(self, record, datefmt=None):
        ct = self.converter(record.created)
        t = time.strftime("%Y-%m-%dT%H:%M:%S", ct)
        s = f"{t}.{int(record.msecs):03d}Z"
        return s

logger = logging.getLogger("WENDY_OPEN_SCIENCE")
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = ZuluFormatter('%(asctime)s [%(levelname)s] %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

class OpenScienceRouter:
    """
    Routes WENDY's cognitive queries to Open Science repositories.
    Bypasses paywalls and commercial WAFs via structured APIs and polite foraging.
    """
    
    def __init__(self):
        self.cache = StigmergicCache()
        self.session = self._init_session()
        self.polite_email = os.environ.get("OPENALEX_EMAIL", "wendy-api@psivicom.github.io")
        
        self.endpoints = {
            "openalex": "https://api.openalex.org/works",
            "unpaywall": "https://api.unpaywall.org/v2",
            "arxiv": "http://export.arxiv.org/api/query"
        }

    def _init_session(self) -> requests.Session:
        session = requests.Session()
        retries = Retry(
            total=3,
            backoff_factor=1.0,
            status_forcelist=[500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        adapter = HTTPAdapter(max_retries=retries)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        session.headers.update({
            "User-Agent": "WENDY-Stigmergy-Bot/1.0 (Open-Science Apiary AI; +https://psivicom.github.io)"
        })
        return session

    def _request_with_rhythm(self, url: str, params: Dict[str, Any]) -> Optional[requests.Response]:
        for attempt in range(5):
            try:
                response = self.session.get(url, params=params, timeout=15)
                if response.status_code == 429:
                    self._biological_backoff(attempt)
                    continue
                response.raise_for_status()
                return response
            except requests.exceptions.RequestException as e:
                logger.error(f"Network failure for {url}: {str(e)}")
                return None
        return None

    def _biological_backoff(self, attempt: int) -> None:
        import random
        base_wait = 2.0
        jitter = random.uniform(0.5, 2.5)
        wait_time = (base_wait * (2 ** attempt)) + jitter
        logger.warning(f"Rate limit encountered. Biological retreat for {wait_time:.2f}s.")
        time.sleep(wait_time)

    def query_openalex(self, query_string: str, filter_params: Optional[Dict] = None) -> Dict[str, Any]:
        cached = self.cache.get(f"openalex_{query_string}")
        if cached:
            logger.info(f"Hive Memory hit for OpenAlex: {query_string}")
            return cached

        logger.info(f"Foraging OpenAlex for: {query_string}")
        params = {"search": query_string, "mailto": self.polite_email}
        if filter_params:
            params["filter"] = ",".join([f"{k}:{v}" for k, v in filter_params.items()])
            
        response = self._request_with_rhythm(self.endpoints["openalex"], params)
        if not response:
            return {"@context": "https://openalex.org", "results": []}
            
        data = {
            "@context": "https://openalex.org",
            "@type": "ScholarlyArticle",
            "meta": response.json().get("meta", {}),
            "results": response.json().get("results", [])
        }
        self.cache.store(f"openalex_{query_string}", data)
        return data

    def fetch_unpaywall(self, doi: str) -> Dict[str, Any]:
        cached = self.cache.get(f"unpaywall_{doi}")
        if cached:
            return cached

        logger.info(f"Seeking open-access text via Unpaywall for DOI: {doi}")
        url = f"{self.endpoints['unpaywall']}/{doi}"
        params = {"email": self.polite_email}
        
        response = self._request_with_rhythm(url, params)
        if not response:
            return {"@type": "PaywallBlock", "doi": doi, "oa_locations": []}
            
        data = response.json()
        self.cache.store(f"unpaywall_{doi}", data)
        return data

    def route(self, intent: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        logger.info(f"Routing intent: {intent} | Payload: {payload}")
        if intent == "CITATION_MAP":
            return self.query_openalex(payload.get("query", ""), payload.get("filters"))
        elif intent == "FULL_TEXT_HARVEST":
            return self.fetch_unpaywall(payload.get("doi", ""))
        else:
            logger.error(f"Unknown cognitive intent: {intent}")
            return {"error": "Invalid Intent", "intent": intent}
