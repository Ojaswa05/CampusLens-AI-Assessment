"""python eval.py run vector | run hybrid | report"""
import csv, json, re, sys, time
from pathlib import Path
import ollama, psutil
import rag


def run(mode):
    questions = json.loads(Path("questions.json").read_text(encoding="utf-8"))
    rag.ask("warm up", mode)   # so model loading time is not counted
    rows = []
    for q in questions:
        start = time.perf_counter()
        r = rag.ask(q["question"], mode)
        seconds = time.perf_counter() - start
        answer = re.sub(r"\[[^\]]*\]", "", r["answer"])   # ignore citation IDs when matching
        if q["type"] == "unanswerable":
            correct, made_up = r["refused"], not r["refused"]
        else:
            correct = not r["refused"] and all(re.search(p, answer, re.I) for p in q["patterns"])
            made_up = not r["refused"] and not correct    # first guess: verify by hand
        mem = sum(m.size for m in ollama.ps().models) + psutil.Process().memory_info().rss
        rows.append({"id": q["id"], "type": q["type"], "question": q["question"],
                     "expected": q["expected"], "answer": r["answer"],
                     "correct": int(correct), "made_up": int(made_up),
                     "gold_page_retrieved": "" if q["page"] is None
                         else int(any(h["page"] == q["page"] for h in r["retrieved"])),
                     "seconds": round(seconds, 2), "memory_gb": round(mem / 1e9, 2)})
        print(q["id"], "OK" if correct else "FAIL", f"{seconds:.1f}s")
    with open(f"results_{mode}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def load(mode):
    with open(f"results_{mode}.csv", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def metrics(rows):
    def acc(kind=None):
        part = [r for r in rows if kind in (None, r["type"])]
        return f"{sum(int(r['correct']) for r in part)}/{len(part)}"
    return {"Accuracy (all 25)": acc(), "Easy": acc("easy"), "Hard": acc("hard"),
            "Unanswerable refused": acc("unanswerable"),
            "Made-up answers": str(sum(int(r["made_up"]) for r in rows)),
            "Average response time (s)": f"{sum(float(r['seconds']) for r in rows) / len(rows):.2f}",
            "Peak memory (GB)": f"{max(float(r['memory_gb']) for r in rows):.2f}"}


def report():
    before, after = load("vector"), load("hybrid")
    a, b = metrics(before), metrics(after)
    out = ["# Results", "", "Change tested: embedding-only retrieval to hybrid (embedding + BM25).", "",
           "| Metric | Before | After |", "|---|---|---|"]
    out += [f"| {k} | {a[k]} | {b[k]} |" for k in a]
    failed = [r for r in after if not int(r["correct"])]
    failed.sort(key=lambda r: (-int(r["made_up"]), r["type"] != "unanswerable"))
    out += ["", "## Three worst failures (after the change)"]
    for r in failed[:3]:
        if r["type"] == "unanswerable":
            cause = "Answered instead of refusing. Next fix: check that each claim is in the cited passage."
        elif r["gold_page_retrieved"] == "0":
            cause = "Right page not retrieved. Next fix: add a reranker or retrieve more passages."
        else:
            cause = "Right page retrieved, wrong answer. Next fix: tighten the prompt or try another model."
        out += ["", f"**Q{r['id']}: {r['question']}**", f"- Expected: {r['expected']}",
                f"- Got: {' '.join(r['answer'].split())}", f"- {cause}"]
    if len(failed) < 3:
        out += ["", f"Only {len(failed)} failure(s) in this run."]
    Path("RESULTS.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    if sys.argv[1:2] == ["run"] and sys.argv[2:] in (["vector"], ["hybrid"]):
        run(sys.argv[2])
    elif sys.argv[1:] == ["report"]:
        report()
    else:
        print(__doc__)
