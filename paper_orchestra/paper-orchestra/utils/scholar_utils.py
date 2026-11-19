# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import warnings
import os
import requests
import time
from typing import List, Dict, Union, Optional
from thefuzz import fuzz  # type: ignore
import datetime

from dotenv import load_dotenv  # type: ignore

cur_dir = os.path.dirname(os.path.realpath(__file__))
load_dotenv(os.path.join(cur_dir, "../.env"))
S2_API_KEY = os.environ.get("SEMANTIC_SCHOLAR_API_KEY")
print(f"Using S2 API Key: {'set' if S2_API_KEY else 'none (anonymous)'}")


# --- SEMANTIC SCHOLAR UTILS ---


def _s2_title_search_once(
    title_query: str, year_hint: int = None, cutoff_date: str = None
) -> Optional[Dict]:
    headers = {"X-API-KEY": S2_API_KEY} if S2_API_KEY else {}

    def is_date_valid(p_date, p_year, cutoff_str):
        if not cutoff_str:
            return True
        try:
            c_year, c_month = map(int, cutoff_str.split("-"))
            cutoff_dt = datetime.datetime(c_year, c_month, 1)
            if p_date:
                try:
                    p_dt = datetime.datetime.strptime(p_date, "%Y-%m-%d")
                    return p_dt < cutoff_dt
                except ValueError:
                    pass
            if p_year:
                if p_year < c_year:
                    return True
                if p_year == c_year and c_month > 1:
                    return True
                return False
            return True
        except Exception:
            return True

    try:
        rsp = requests.get(
            "https://api.semanticscholar.org/graph/v1/paper/search",
            headers=headers,
            params={
                "query": title_query,
                "limit": 3,
                "fields": "title,authors,venue,year,abstract,citationCount,journal,publicationDate",
            },
            timeout=5,
        )
        if rsp.status_code == 429:
            raise _RateLimited()
        if rsp.status_code != 200:
            return None
        results = rsp.json().get("data", [])
        if not results:
            return None

        best_match = None
        highest_ratio = 0

        for r in results:
            if not r.get("title"):
                continue
            if not is_date_valid(r.get("publicationDate"), r.get("year"), cutoff_date):
                continue

            ratio = fuzz.ratio(title_query.lower(), r["title"].lower())
            if year_hint and r.get("year") == year_hint:
                ratio += 10

            if ratio > highest_ratio:
                highest_ratio = ratio
                best_match = r

        if highest_ratio > 70:
            return best_match
        return None
    except _RateLimited:
        raise
    except Exception as e:
        print(f"      ⚠️ S2 Error for '{title_query}': {e}")
        return None


# ---------------------------------------------------------------------------
# Added for this project: robust verification with fallbacks.
# Anonymous Semantic Scholar access is frequently rate-limited (HTTP 429). The
# upstream code silently drops every candidate in that case, so we (1) retry S2
# with backoff behind a circuit breaker, then fall back to (2) the arXiv API and
# (3) OpenAlex. Every source returns a real indexed record with an abstract, in
# the same dict shape as S2, so downstream code (cutoff filter, abstract
# requirement, BibTeX generation) is unchanged.
# ---------------------------------------------------------------------------
import re as _re
import threading as _threading
import xml.etree.ElementTree as _ET


class _RateLimited(Exception):
    pass


_s2_lock = _threading.Lock()
_s2_block_until = [0.0]
_arxiv_lock = _threading.Lock()
_arxiv_last = [0.0]
_arxiv_block_until = [0.0]
_openalex_lock = _threading.Lock()


def _best_match(title_query, year_hint, cutoff_date, records):
    best, best_ratio = None, 0
    for r in records:
        if not r.get("title") or not r.get("abstract"):
            continue
        if cutoff_date and not _date_ok(r.get("publicationDate"), r.get("year"), cutoff_date):
            continue
        ratio = fuzz.ratio(title_query.lower(), r["title"].lower())
        if year_hint and r.get("year") == year_hint:
            ratio += 10
        if ratio > best_ratio:
            best, best_ratio = r, ratio
    return best if best_ratio > 85 else None


def _date_ok(p_date, p_year, cutoff_str):
    try:
        c_year, c_month = map(int, cutoff_str.split("-")[:2])
        cutoff_dt = datetime.datetime(c_year, c_month, 1)
        if p_date:
            try:
                return datetime.datetime.strptime(p_date, "%Y-%m-%d") < cutoff_dt
            except ValueError:
                pass
        if p_year:
            return p_year < c_year or (p_year == c_year and c_month > 1)
        return True
    except Exception:
        return True


def _arxiv_search(title_query, year_hint, cutoff_date):
    q = _re.sub(r"[^A-Za-z0-9 ]", " ", title_query)
    q = " ".join(w for w in q.split() if len(w) > 1)[:250]
    if not q:
        return None
    if time.time() < _arxiv_block_until[0]:
        return None
    with _arxiv_lock:
        wait = 3.1 - (time.time() - _arxiv_last[0])
        if wait > 0:
            time.sleep(wait)
        try:
            rsp = requests.get(
                "https://export.arxiv.org/api/query",
                params={"search_query": f'ti:"{q}"', "max_results": 5},
                timeout=8,
            )
        except Exception:
            _arxiv_block_until[0] = time.time() + 120
            return None
        finally:
            _arxiv_last[0] = time.time()
    if rsp.status_code == 429:
        _arxiv_block_until[0] = time.time() + 120
        return None
    if rsp.status_code != 200:
        return None
    ns = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    root = _ET.fromstring(rsp.text)
    records = []
    for e in root.findall("a:entry", ns):
        title = " ".join((e.findtext("a:title", "", ns) or "").split())
        abstract = " ".join((e.findtext("a:summary", "", ns) or "").split())
        published = (e.findtext("a:published", "", ns) or "")[:10]
        arxiv_id = (e.findtext("a:id", "", ns) or "").rsplit("/abs/", 1)[-1]
        arxiv_id = _re.sub(r"v\d+$", "", arxiv_id)
        authors = [{"name": " ".join((a.findtext("a:name", "", ns) or "").split())}
                   for a in e.findall("a:author", ns)]
        doi = e.findtext("arxiv:doi", "", ns)
        journal_ref = e.findtext("arxiv:journal_ref", "", ns)
        records.append({
            "title": title,
            "authors": authors,
            "venue": "arXiv",
            "year": int(published[:4]) if published[:4].isdigit() else None,
            "abstract": abstract,
            "citationCount": 0,
            "journal": {"name": journal_ref or f"arXiv preprint arXiv:{arxiv_id}"},
            "publicationDate": published or None,
            "externalIds": {"ArXiv": arxiv_id, "DOI": doi or None},
            "source": "arxiv",
        })
    return _best_match(title_query, year_hint, cutoff_date, records)


def _openalex_search(title_query, year_hint, cutoff_date):
    with _openalex_lock:
        for attempt in range(2):
            try:
                rsp = requests.get(
                    "https://api.openalex.org/works",
                    params={
                        "search": title_query[:300],
                        "per-page": 5,
                        "select": "title,publication_year,publication_date,authorships,"
                                  "abstract_inverted_index,primary_location,cited_by_count,doi",
                    },
                    timeout=20,
                )
            except Exception:
                return None
            if rsp.status_code == 429 and attempt == 0:
                time.sleep(10)
                continue
            if rsp.status_code != 200:
                return None
            break
        else:
            return None
    records = []
    for w in rsp.json().get("results", []):
        inv = w.get("abstract_inverted_index") or {}
        if inv:
            pos = {}
            for word, idxs in inv.items():
                for i in idxs:
                    pos[i] = word
            abstract = " ".join(pos[i] for i in sorted(pos))
        else:
            abstract = ""
        src = ((w.get("primary_location") or {}).get("source") or {})
        venue = src.get("display_name") or ""
        journal = {"name": venue} if src.get("type") == "journal" else None
        doi = (w.get("doi") or "").lower()
        if "arxiv" in venue.lower() or "10.48550/arxiv." in doi:
            arxiv_id = doi.split("10.48550/arxiv.")[-1] if "10.48550/arxiv." in doi else ""
            venue = "arXiv"
            journal = {"name": f"arXiv preprint arXiv:{arxiv_id}" if arxiv_id else "arXiv preprint"}
        records.append({
            "title": w.get("title") or "",
            "authors": [{"name": (a.get("author") or {}).get("display_name", "")}
                        for a in (w.get("authorships") or [])],
            "venue": venue,
            "year": w.get("publication_year"),
            "abstract": abstract,
            "citationCount": w.get("cited_by_count") or 0,
            "journal": journal,
            "publicationDate": w.get("publication_date"),
            "externalIds": {"DOI": w.get("doi")},
            "source": "openalex",
        })
    return _best_match(title_query, year_hint, cutoff_date, records)


def s2_title_search(
    title_query: str, year_hint: int = None, cutoff_date: str = None
) -> Optional[Dict]:
    """Semantic Scholar first (with backoff), then arXiv, then OpenAlex."""
    if time.time() >= _s2_block_until[0]:
        for attempt in range(3):
            try:
                with _s2_lock:
                    res = _s2_title_search_once(title_query, year_hint, cutoff_date)
                if res is not None:
                    res["source"] = "semantic_scholar"
                    return res
                break  # S2 answered but no match: try the other indexes
            except _RateLimited:
                time.sleep(2 * (2 ** attempt))
        else:
            _s2_block_until[0] = time.time() + 120  # circuit breaker
            print("      ⚠️ S2 rate-limited; using arXiv/OpenAlex for the next 120 s")
    for fn in (_openalex_search, _arxiv_search):
        try:
            res = fn(title_query, year_hint, cutoff_date)
            if res is not None:
                return res
        except Exception as e:
            print(f"      ⚠️ {fn.__name__} error for '{title_query}': {e}")
    return None


# ---------------------------------------------------------------------------
# Added 2026-11-19: DataCite + Crossref verification and a disk cache.
# Anonymous S2/OpenAlex/arXiv-API budgets were exhausted for this IP during the
# run, so verification now goes S2 (breaker) -> DataCite (arXiv records with
# abstracts) + Crossref (published venue/DOI) -> OpenAlex -> arXiv API. When a
# paper has both a venue record (Crossref) and an arXiv record (DataCite), the
# venue metadata is used and the abstract is taken from the arXiv record or the
# ACL Anthology page. Every returned record is a real indexed entry.
# ---------------------------------------------------------------------------
import html as _html
import json as _json

_CACHE_PATH = os.environ.get("PO_SCHOLAR_CACHE", "")
_cache_lock = _threading.Lock()
_cache = None


def _cache_get(key):
    global _cache
    if not _CACHE_PATH:
        return None
    with _cache_lock:
        if _cache is None:
            try:
                _cache = _json.load(open(_CACHE_PATH, encoding="utf-8"))
            except Exception:
                _cache = {}
        return _cache.get(key)


def _cache_put(key, value):
    if not _CACHE_PATH:
        return
    with _cache_lock:
        _cache[key] = value
        tmp = _CACHE_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            _json.dump(_cache, fh, ensure_ascii=False)
        os.replace(tmp, _CACHE_PATH)


def _clean_q(title):
    return " ".join(_re.sub(r"[^A-Za-z0-9 ]", " ", title).split())[:250]


def _datacite_records(title_query, year_hint=None):
    q = _clean_q(title_query)
    if not q:
        return []
    base = {"query": f'titles.title:"{q}"',
            "fields[dois]": "titles,creators,publicationYear,descriptions,publisher,doi,dates"}
    attempts = []
    if year_hint:
        attempts += [{"client-id": "arxiv.content", "published": str(year_hint), "page[size]": 10},
                     {"client-id": "arxiv.content", "published": str(int(year_hint) - 1), "page[size]": 10}]
    attempts += [{"client-id": "arxiv.content", "page[size]": 10}, {"page[size]": 5}]
    # Keyword fallback for titles whose punctuation breaks phrase matching
    # (apostrophes, hyphens): AND the most distinctive words.
    words = sorted({w for w in _re.findall(r"[A-Za-z0-9]{4,}", title_query)}, key=len, reverse=True)[:6]
    if words:
        attempts.append({"client-id": "arxiv.content", "page[size]": 10,
                         "query": "titles.title:(" + " AND ".join(words) + ")"})
    items = []
    for extra in attempts:
        try:
            rsp = requests.get("https://api.datacite.org/dois", params={**base, **extra}, timeout=20)
        except Exception:
            continue
        if rsp.status_code != 200:
            continue
        got = rsp.json().get("data", [])
        items += got
        if any(fuzz.ratio(q.lower(), _clean_q((g.get("attributes", {}).get("titles") or [{}])[0].get("title", "")).lower()) > 90
               for g in got):
            break
    out = []
    for it in items:
        a = it.get("attributes", {})
        titles = a.get("titles") or [{}]
        desc = ""
        for d in a.get("descriptions") or []:
            if d.get("descriptionType", "Abstract") in ("Abstract", None) or not desc:
                desc = d.get("description") or desc
        doi = (it.get("id") or a.get("doi") or "").lower()
        is_arxiv = doi.startswith("10.48550/arxiv.")
        arxiv_id = doi.split("10.48550/arxiv.")[-1] if is_arxiv else ""
        year = a.get("publicationYear")
        pub_date = None
        for d in a.get("dates") or []:
            if d.get("dateType") in ("Submitted", "Issued", "Available") and d.get("date"):
                pub_date = str(d["date"])[:10] if len(str(d["date"])) >= 10 else None
                break
        out.append({
            "title": titles[0].get("title", ""),
            "authors": [{"name": (c.get("name") if not c.get("givenName") else
                                  f"{c.get('givenName')} {c.get('familyName', '')}").strip()}
                        for c in a.get("creators") or []],
            "venue": "arXiv" if is_arxiv else (a.get("publisher") or ""),
            "year": int(year) if str(year).isdigit() else None,
            "abstract": " ".join(_html.unescape(desc).split()),
            "citationCount": 0,
            "journal": {"name": f"arXiv preprint arXiv:{arxiv_id}"} if is_arxiv else None,
            "publicationDate": pub_date,
            "externalIds": {"DOI": doi, "ArXiv": arxiv_id or None},
            "source": "datacite",
        })
    return out


def _crossref_records(title_query):
    items = []
    for field in ("query.title", "query.bibliographic"):  # title field first: better for short titles
        try:
            rsp = requests.get(
                "https://api.crossref.org/works",
                params={field: title_query[:300], "rows": 5,
                        "select": "title,author,issued,container-title,DOI,abstract,type,volume,page"},
                timeout=20,
            )
        except Exception:
            continue
        if rsp.status_code == 200:
            items += rsp.json().get("message", {}).get("items", [])
    out = []
    for it in items:
        title = (it.get("title") or [""])[0]
        parts = ((it.get("issued") or {}).get("date-parts") or [[None]])[0]
        year = parts[0] if parts and parts[0] else None
        date = None
        if parts and len(parts) >= 3 and all(parts[:3]):
            date = f"{parts[0]:04d}-{parts[1]:02d}-{parts[2]:02d}"
        abstract = _re.sub(r"<[^>]+>", " ", it.get("abstract") or "")
        abstract = " ".join(_html.unescape(abstract).split())
        abstract = _re.sub(r"^Abstract\s+", "", abstract)
        venue = (it.get("container-title") or [""])[0]
        is_journal = it.get("type") == "journal-article"
        out.append({
            "title": " ".join(_html.unescape(title).split()),
            "authors": [{"name": f"{a.get('given', '')} {a.get('family', '')}".strip()}
                        for a in it.get("author") or [] if a.get("family")],
            "venue": venue,
            "year": year,
            "abstract": abstract,
            "citationCount": 0,
            "journal": {"name": venue, "volume": it.get("volume"), "pages": it.get("page")}
                       if is_journal else None,
            "publicationDate": date,
            "externalIds": {"DOI": it.get("DOI")},
            "source": "crossref",
        })
    return out


def _acl_anthology_abstract(doi):
    m = _re.match(r"10\.18653/v1/(.+)$", doi or "", _re.I)
    if not m:
        return ""
    acl_id = m.group(1)
    candidates = [acl_id]
    if not _re.match(r"^\d{4}\.", acl_id):  # old-style IDs such as D19-1250 are upper-case
        candidates.append(acl_id.upper())
    for cid in candidates:
        try:
            rsp = requests.get(f"https://aclanthology.org/{cid}/", timeout=20)
        except Exception:
            continue
        if rsp.status_code != 200:
            continue
        mm = _re.search(r'acl-abstract[^>]*>.*?<span>(.*?)</span>', rsp.text, _re.S)
        if mm:
            return " ".join(_html.unescape(_re.sub(r"<[^>]+>", " ", mm.group(1))).split())
    return ""


def _match(title_query, year_hint, cutoff_date, records, need_abstract=True):
    best, best_ratio = None, 0
    for r in records:
        if not r.get("title"):
            continue
        if need_abstract and not r.get("abstract"):
            continue
        if cutoff_date and not _date_ok(r.get("publicationDate"), r.get("year"), cutoff_date):
            continue
        ratio = fuzz.ratio(title_query.lower(), r["title"].lower())
        if year_hint and r.get("year") == year_hint:
            ratio += 10
        if ratio > best_ratio:
            best, best_ratio = r, ratio
    return best if best_ratio > 85 else None


def _datacite_crossref_search(title_query, year_hint, cutoff_date):
    try:
        dc = _datacite_records(title_query, year_hint)
    except Exception:
        dc = []
    try:
        cr = _crossref_records(title_query)
    except Exception:
        cr = []
    dc_hit = _match(title_query, year_hint, cutoff_date, dc, need_abstract=True)
    cr_hit = _match(title_query, year_hint, cutoff_date, cr, need_abstract=False)
    if cr_hit and cr_hit.get("venue") and "arxiv" not in cr_hit["venue"].lower():
        # Prefer the published version; borrow the abstract if Crossref lacks one.
        if not cr_hit.get("abstract"):
            cr_hit["abstract"] = (dc_hit or {}).get("abstract") or \
                _acl_anthology_abstract((cr_hit.get("externalIds") or {}).get("DOI"))
        if cr_hit.get("abstract"):
            if dc_hit:
                cr_hit["source"] = "crossref+datacite"
            return cr_hit
    if dc_hit:
        return dc_hit
    if cr_hit and cr_hit.get("abstract"):  # venue-less Crossref record that has an abstract
        return cr_hit
    return None


_original_s2_title_search = s2_title_search


def s2_title_search(title_query: str, year_hint: int = None, cutoff_date: str = None):
    key = f"{title_query.strip().lower()}|{year_hint}|{cutoff_date}"
    cached = _cache_get(key)
    if cached:
        return dict(cached)
    res = None
    if time.time() >= _s2_block_until[0]:
        for attempt in range(2):
            try:
                with _s2_lock:
                    res = _s2_title_search_once(title_query, year_hint, cutoff_date)
                if res is not None:
                    res["source"] = "semantic_scholar"
                break
            except _RateLimited:
                time.sleep(2)
        else:
            _s2_block_until[0] = time.time() + 600
    if res is None:
        for fn in (_datacite_crossref_search, _openalex_search, _arxiv_search):
            try:
                res = fn(title_query, year_hint, cutoff_date)
            except Exception as e:
                print(f"      ⚠️ {fn.__name__} error for '{title_query}': {e}")
                res = None
            if res is not None:
                break
    if res is not None:
        _cache_put(key, res)
    return res
