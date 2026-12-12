"""Retrieval evaluation: legacy hash embedding vs. semantic embeddings (and hybrid BM25).

    python -m eval.run_eval                  # writes eval/results.md and eval/results.json
    python -m eval.run_eval --chunk-sizes 800,400

Uses the same code path as the app (file_service -> chunking -> VectorStore.search), on the
PDFs in eval/corpus and the questions in eval/questions.json. A question is a hit at k when one
of the first k retrieved chunks contains its gold phrase. Out-of-scope questions are used to
calibrate the similarity threshold: ideally nothing scores above it for them.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

import chromadb
from chromadb.config import Settings

from backend.services.embeddings.fastembed_provider import FastEmbedProvider
from backend.services.file_service import extract_pages
from backend.services.rag_service import VectorStore
from backend.services.retrieval import BM25Index
from backend.utils.chunking import chunk_pages
from eval.legacy_hash_embedding import LegacyHashProvider

EVAL_DIR = Path(__file__).resolve().parent
CORPUS_DIR = EVAL_DIR / "corpus"
BGE_PREFIX = "Represent this sentence for searching relevant passages: "
SEARCH_DEPTH = 10
USER = "eval-user"


@dataclass
class Retriever:
    label: str
    mode: str  # dense | hybrid | bm25
    provider_factory: object = None
    semantic: bool = False


RETRIEVERS = [
    Retriever("Legacy SHA-256 hash, 512-d (original)", "dense", LegacyHashProvider),
    Retriever("BM25 keyword only", "bm25"),
    Retriever(
        "all-MiniLM-L6-v2 (dense)",
        "dense",
        lambda: FastEmbedProvider("sentence-transformers/all-MiniLM-L6-v2", query_prefix=""),
        True,
    ),
    Retriever(
        "bge-small-en-v1.5 (dense)", "dense", lambda: FastEmbedProvider("BAAI/bge-small-en-v1.5", query_prefix=BGE_PREFIX), True
    ),
    Retriever(
        "bge-small-en-v1.5 + BM25 (hybrid RRF)",
        "hybrid",
        lambda: FastEmbedProvider("BAAI/bge-small-en-v1.5", query_prefix=BGE_PREFIX),
        True,
    ),
]


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


@dataclass
class Outcome:
    label: str
    chunk_size: int
    chunk_count: int
    ranks: dict[str, int | None] = field(default_factory=dict)  # question id -> 1-based rank or None
    gold_scores: dict[str, float | None] = field(default_factory=dict)  # similarity of the first gold chunk
    oos_top: dict[str, float] = field(default_factory=dict)  # best similarity for out-of-scope questions
    seconds: float = 0.0


def load_corpus(chunk_size: int, overlap: int):
    documents = []
    for path in sorted(CORPUS_DIR.glob("*.pdf")):
        pages, _ = extract_pages(path.name, path.read_bytes())
        documents.append((path.name, chunk_pages(pages, chunk_size=chunk_size, overlap=overlap)))
    return documents


def evaluate(retriever: Retriever, documents, questions, chunk_size: int) -> Outcome:
    started = time.perf_counter()
    all_chunks = [(name, chunk) for name, chunks in documents for chunk in chunks]
    outcome = Outcome(retriever.label, chunk_size, len(all_chunks))

    if retriever.mode == "bm25":
        index = BM25Index([chunk.text for _, chunk in all_chunks])

        def search(question):
            return [(all_chunks[i][1].text, None) for i in index.ranked(question)[:SEARCH_DEPTH]]
    else:
        workdir = tempfile.mkdtemp(prefix="raggpt-eval-")
        client = chromadb.PersistentClient(path=workdir, settings=Settings(anonymized_telemetry=False))
        store = VectorStore(client, "eval_chunks", provider=retriever.provider_factory())
        store.init()
        for number, (name, chunks) in enumerate(documents):
            store.add_chunks(user_id=USER, document_id=f"doc{number}", filename=name, chunks=chunks)

        def search(question):
            hits = store.search(question, user_id=USER, top_k=SEARCH_DEPTH, threshold=-1.0, mode=retriever.mode)
            return [(hit.text, hit.score) for hit in hits]

    for item in questions["answerable"]:
        results = search(item["question"])
        gold = _norm(item["gold"])
        rank = next((position for position, (text, _) in enumerate(results, start=1) if gold in _norm(text)), None)
        outcome.ranks[item["id"]] = rank
        outcome.gold_scores[item["id"]] = results[rank - 1][1] if rank else None
    for item in questions["out_of_scope"]:
        results = search(item["question"])
        outcome.oos_top[item["id"]] = results[0][1] if results and results[0][1] is not None else 0.0

    if retriever.mode != "bm25":
        del store, client
        shutil.rmtree(workdir, ignore_errors=True)
    outcome.seconds = time.perf_counter() - started
    return outcome


def metrics(outcome: Outcome, ids: list[str]) -> dict[str, float]:
    ranks = [outcome.ranks[i] for i in ids]
    n = len(ranks) or 1
    return {
        "hit@1": sum(1 for r in ranks if r and r <= 1) / n,
        "hit@3": sum(1 for r in ranks if r and r <= 3) / n,
        "mrr@10": sum(1 / r for r in ranks if r) / n,
    }


def threshold_sweep(outcome: Outcome, top_k: int) -> list[dict[str, float]]:
    """For each threshold: share of answerable questions whose gold chunk survives (rank <= top_k and
    score >= t), and share of out-of-scope questions correctly given no context at all."""
    rows = []
    for step in range(20, 75, 5):
        t = step / 100
        kept = [
            qid
            for qid, rank in outcome.ranks.items()
            if rank and rank <= top_k and (outcome.gold_scores[qid] or 0) >= t
        ]
        refused = [qid for qid, top in outcome.oos_top.items() if top < t]
        rows.append(
            {
                "threshold": t,
                "answerable_kept": len(kept) / len(outcome.ranks),
                "out_of_scope_refused": len(refused) / len(outcome.oos_top),
            }
        )
    return rows


def pct(value: float) -> str:
    return f"{value * 100:.0f}%"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--chunk-sizes", default="800,400")
    parser.add_argument("--overlap-ratio", type=float, default=150 / 800)
    parser.add_argument("--top-k", type=int, default=4, help="TOP_K used for the threshold sweep")
    args = parser.parse_args()

    questions = json.loads((EVAL_DIR / "questions.json").read_text(encoding="utf-8"))
    ids_all = [q["id"] for q in questions["answerable"]]
    ids_para = [q["id"] for q in questions["answerable"] if q["kind"] == "paraphrase"]
    ids_direct = [q["id"] for q in questions["answerable"] if q["kind"] == "direct"]

    outcomes: list[Outcome] = []
    for chunk_size in [int(size) for size in args.chunk_sizes.split(",")]:
        documents = load_corpus(chunk_size, int(chunk_size * args.overlap_ratio))
        for retriever in RETRIEVERS:
            outcome = evaluate(retriever, documents, questions, chunk_size)
            outcomes.append(outcome)
            m = metrics(outcome, ids_all)
            print(f"[{chunk_size}] {retriever.label:<42} hit@3={pct(m['hit@3']):>4} mrr={m['mrr@10']:.3f}")

    lines = [
        "# Retrieval evaluation results",
        "",
        f"Generated by `python -m eval.run_eval`. Corpus: {len(list(CORPUS_DIR.glob('*.pdf')))} PDFs in `eval/corpus/`; "
        f"{len(ids_all)} answerable questions ({len(ids_para)} paraphrased, {len(ids_direct)} direct) "
        f"and {len(questions['out_of_scope'])} out-of-scope questions in `eval/questions.json`.",
        "",
    ]
    for chunk_size in sorted({o.chunk_size for o in outcomes}, reverse=True):
        group = [o for o in outcomes if o.chunk_size == chunk_size]
        lines += [
            f"## Chunk size {chunk_size} characters ({group[0].chunk_count} chunks in the corpus)",
            "",
            "| Retriever | hit@1 | hit@3 | MRR@10 | hit@3 paraphrased | hit@3 direct |",
            "|---|---|---|---|---|---|",
        ]
        for o in group:
            a, p, d = metrics(o, ids_all), metrics(o, ids_para), metrics(o, ids_direct)
            lines.append(
                f"| {o.label} | {pct(a['hit@1'])} | {pct(a['hit@3'])} | {a['mrr@10']:.3f} | {pct(p['hit@3'])} | {pct(d['hit@3'])} |"
            )
        lines.append("")

    production = next(o for o in outcomes if o.label.startswith("bge-small-en-v1.5 (dense)") and o.chunk_size == 800)
    lines += [
        f"## Similarity threshold calibration (bge-small-en-v1.5, chunk size 800, top_k={args.top_k})",
        "",
        "`answerable kept` = gold chunk still sent to the LLM; `out-of-scope refused` = no chunk passes, so the "
        "app answers \"I couldn't find anything\" without calling the LLM.",
        "",
        "| Threshold | answerable kept | out-of-scope refused |",
        "|---|---|---|",
    ]
    for row in threshold_sweep(production, args.top_k):
        lines.append(f"| {row['threshold']:.2f} | {pct(row['answerable_kept'])} | {pct(row['out_of_scope_refused'])} |")
    gold = [s for s in production.gold_scores.values() if s is not None]
    lines += [
        "",
        f"Gold-chunk similarity: min {min(gold):.3f}, median {sorted(gold)[len(gold) // 2]:.3f}. "
        f"Best out-of-scope similarity: max {max(production.oos_top.values()):.3f}.",
        "",
        "## Per-question ranks (chunk size 800; '-' = not in top 10)",
        "",
        "| id | kind | question | " + " | ".join(o.label.split(" (")[0] for o in outcomes if o.chunk_size == 800) + " |",
        "|---|---|---|" + "---|" * len([o for o in outcomes if o.chunk_size == 800]),
    ]
    for q in questions["answerable"]:
        ranks = [o.ranks[q["id"]] for o in outcomes if o.chunk_size == 800]
        lines.append(f"| {q['id']} | {q['kind']} | {q['question']} | " + " | ".join(str(r) if r else "-" for r in ranks) + " |")

    (EVAL_DIR / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (EVAL_DIR / "results.json").write_text(
        json.dumps(
            [
                {
                    "retriever": o.label,
                    "chunk_size": o.chunk_size,
                    "chunk_count": o.chunk_count,
                    "all": metrics(o, ids_all),
                    "paraphrase": metrics(o, ids_para),
                    "direct": metrics(o, ids_direct),
                    "ranks": o.ranks,
                    "gold_scores": o.gold_scores,
                    "out_of_scope_top_score": o.oos_top,
                    "seconds": round(o.seconds, 2),
                }
                for o in outcomes
            ],
            indent=2,
        ),
        encoding="utf-8",
    )
    print("\n".join(lines[: 6 + 2 * (len(RETRIEVERS) + 5)]))
    print(f"\nWrote {EVAL_DIR / 'results.md'}")


if __name__ == "__main__":
    main()
