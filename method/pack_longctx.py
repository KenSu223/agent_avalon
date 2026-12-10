"""Pack the long-context control files of Track 2 (method/results_llama/refsys_bm25_ev_k*_*.jsonl, ~140 MB of mostly
repeated contexts: both readers and both protocols share the same 200 contexts) in the format of
benchmark_audit/pack_contexts.py:
    results_llama/longctx_packed/<name>.rows.jsonl.gz     every row, "ctx" replaced by "ctx_sha256"
    results_llama/longctx_packed/contexts.json.gz         {sha256: context}, shared by all files
The unpacked files are gitignored. `python pack_longctx.py unpack` rebuilds them byte for byte; `verify` checks the round trip.
"""
import glob, gzip, hashlib, json, sys
from pathlib import Path
D = Path(__file__).parent / "results_llama"
DST = D / "longctx_packed"
PAT = "refsys_bm25_ev_k*_*.jsonl"


def pack():
    DST.mkdir(exist_ok=True)
    ctxs = {}
    for f in sorted(D.glob(PAT)):
        with gzip.open(DST / f"{f.stem}.rows.jsonl.gz", "wt") as g:
            for line in open(f):
                r = json.loads(line)
                h = hashlib.sha256(r["ctx"].encode()).hexdigest(); ctxs[h] = r["ctx"]
                g.write(json.dumps({("ctx_sha256" if k == "ctx" else k): (h if k == "ctx" else v) for k, v in r.items()}) + "\n")
    with gzip.open(DST / "contexts.json.gz", "wt") as g:
        json.dump(ctxs, g)
    print(f"packed {len(list(D.glob(PAT)))} files, {len(ctxs)} unique contexts -> {DST}")


def rows(gz, ctxs):
    for line in gzip.open(gz, "rt"):
        r = json.loads(line)
        yield {("ctx" if k == "ctx_sha256" else k): (ctxs[v] if k == "ctx_sha256" else v) for k, v in r.items()}


def unpack():
    ctxs = json.load(gzip.open(DST / "contexts.json.gz", "rt"))
    for gz in sorted(DST.glob("*.rows.jsonl.gz")):
        with open(D / f"{gz.name[:-len('.rows.jsonl.gz')]}.jsonl", "w") as out:
            for r in rows(gz, ctxs):
                out.write(json.dumps(r, default=str) + "\n")
    print("unpacked to", D)


def verify():
    ctxs = json.load(gzip.open(DST / "contexts.json.gz", "rt"))
    bad = n = 0
    for gz in sorted(DST.glob("*.rows.jsonl.gz")):
        orig = (D / f"{gz.name[:-len('.rows.jsonl.gz')]}.jsonl").read_text().splitlines()
        for a, r in zip(orig, rows(gz, ctxs)):
            n += 1; bad += json.loads(a) != r
    print(f"round-trip rows {n}, mismatches {bad}")


if __name__ == "__main__":
    {"pack": pack, "unpack": unpack, "verify": verify}[sys.argv[1] if len(sys.argv) > 1 else "pack"]()
