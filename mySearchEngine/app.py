from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware

import requests
import math
import json
import os

from mySearchEngine.DFA import DFA
from mySearchEngine.search_in_index import search_in_index

# ---------------------------------------------------------------------------
#  PATHS
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LIB_DIR = os.path.join(BASE_DIR, "library")

INDEX_PATH       = os.path.join(LIB_DIR, "index.json")
VOCAB_PATH       = os.path.join(LIB_DIR, "vocab.json")
META_PATH        = os.path.join(LIB_DIR, "metadata.json")
GRAPH_PATH       = os.path.join(LIB_DIR, "graph.json")
CENTRALITY_PATH  = os.path.join(LIB_DIR, "centrality.json")

# ---------------------------------------------------------------------------
#  LAZY-LOADED DATA STRUCTURES
# ---------------------------------------------------------------------------

index = None
vocab = None
metadata = None
graph = None
centrality = None

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def ensure_loaded():
    """
    Charge les fichiers JSON seulement au premier appel.
    Évite les temps de démarrage énormes et les blocages en CI.
    """
    global index, vocab, metadata, graph, centrality

    if index is None:
        print("→ Loading index.json...")
        index = load_json(INDEX_PATH)

    if vocab is None:
        print("→ Loading vocab.json...")
        vocab = load_json(VOCAB_PATH)

    if metadata is None:
        print("→ Loading metadata.json...")
        metadata = load_json(META_PATH)

    if graph is None:
        print("→ Loading graph.json...")
        graph = load_json(GRAPH_PATH)

    if centrality is None:
        print("→ Loading centrality.json...")
        centrality = load_json(CENTRALITY_PATH)

# ---------------------------------------------------------------------------
#  FASTAPI APP
# ---------------------------------------------------------------------------

app = FastAPI(title="DAAR Search Engine API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
#  UTILS
# ---------------------------------------------------------------------------

def tokenize_query(q):
    import re
    return re.findall(r"\b\w+\b", q.lower())

def dfa_match(dfa, text: str) -> bool:
    state = dfa.start
    for ch in text:
        code = ord(ch)
        if state not in dfa.transitions:
            return False
        if code not in dfa.transitions[state]:
            return False
        state = dfa.transitions[state][code]
    return state in dfa.final_states

def search_regex_engine(pattern):
    from mySearchEngine.NFA import regex_to_nfa
    from mySearchEngine.DFA import nfa_to_dfa, minimize_dfa_hopcroft

    ensure_loaded()

    nfa = regex_to_nfa(pattern)
    dfa = minimize_dfa_hopcroft(nfa_to_dfa(nfa))

    matching_words = []
    for word in index.keys():
        if dfa_match(dfa, word):
            matching_words.append(word)

    doc_scores = {}
    for w in matching_words:
        postings = index[w]
        for doc_id, tf in postings.items():
            doc_scores[doc_id] = doc_scores.get(doc_id, 0) + tf

    ranked_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)
    return ranked_docs

def suggest_neighbors(doc_id, k=10):
    ensure_loaded()
    if doc_id not in graph:
        return []

    neigh = graph[doc_id]

    def score(n):
        return (
            centrality.get(n, 0),
            metadata.get(n, {}).get("downloads", 0)
        )

    return sorted(neigh, key=score, reverse=True)[:k]

# ---------------------------------------------------------------------------
#  ROUTES API
# ---------------------------------------------------------------------------

@app.get("/")
def root():
    return {"message": "DAAR Search Engine API: OK"}

@app.get("/cover/{doc_id}")
def get_cover(doc_id: int):
    ensure_loaded()

    meta = metadata.get(str(doc_id))
    if not meta:
        raise HTTPException(404, "Unknown document")

    url = meta.get("cover_url")
    if not url:
        raise HTTPException(404, "No cover image")

    try:
        r = requests.get(url, timeout=5)
        r.raise_for_status()
    except Exception as e:
        raise HTTPException(502, f"Error fetching cover: {e}")

    content_type = r.headers.get("Content-Type", "image/jpeg")
    return Response(content=r.content, media_type=content_type)

@app.get("/search")
def api_search(
    q: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(18, ge=1, le=60),
):
    ensure_loaded()

    docs = search_in_index(q)
    total = len(docs)

    start = (page - 1) * page_size
    end   = start + page_size
    slice_docs = docs[start:end]

    res = []
    for doc_id in slice_docs:
        meta = metadata.get(str(doc_id), {})
        res.append({
            "doc_id": doc_id,
            "title":  meta.get("title", f"Doc {doc_id}"),
            "author": meta.get("author", "Unknown"),
            "cover_image": f"/cover/{doc_id}" if meta.get("cover_url") else None
        })

    return {
        "query": q,
        "total_results": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max(1, math.ceil(total / page_size)),
        "results": res,
        "is_regex": False,
    }

@app.get("/search_regex")
def api_search_regex(
    pattern: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(18, ge=1, le=60)
):
    ranked = search_regex_engine(pattern)[:20]
    total = len(ranked)

    start = (page - 1) * page_size
    end   = start + page_size
    selected = ranked[start:end]

    results = []
    for doc_id, score in selected:
        meta = metadata.get(str(doc_id), {})
        results.append({
            "doc_id": doc_id,
            "title": meta.get("title", f"Doc {doc_id}"),
            "author": meta.get("author", "Unknown"),
            "score": score,
            "cover_image": f"/cover/{doc_id}" if meta.get("cover_url") else None,
        })

    return {
        "query": pattern,
        "page": page,
        "page_size": page_size,
        "total_results": total,
        "total_pages": max(1, math.ceil(total / page_size)),
        "results": results,
        "is_regex": True,
    }

@app.get("/book/{doc_id}")
def api_book(doc_id: str):
    ensure_loaded()
    if doc_id not in metadata:
        raise HTTPException(404, "Document non trouvé")
    return metadata[doc_id]

@app.get("/suggest/{doc_id}")
def api_suggest(doc_id: str, k: int = 10):
    ensure_loaded()
    neigh = suggest_neighbors(doc_id, k)
    return [
        {
            "doc_id": d,
            "title": metadata.get(d, {}).get("title"),
            "author": metadata.get(d, {}).get("author"),
            "downloads": metadata.get(d, {}).get("downloads"),
            "cover_url": metadata.get(d, {}).get("cover_url"),
            "centrality": centrality.get(d),
        }
        for d in neigh
    ]
