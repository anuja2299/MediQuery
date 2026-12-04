import json

from backend import config
from backend.retriever import search


def evaluate(path="tests/eval_set.json", top_k=config.TOP_K):
    with open(path, encoding="utf-8") as f:
        items = json.load(f)

    hits_ok, answerable_total = 0, 0
    refused_ok, unanswerable_total = 0, 0

    for item in items:
        results = search(item["question"], top_k=top_k)
        best = max((r["score"] for r in results), default=0)
        

        if item["type"] == "answerable":
            answerable_total += 1
            text = " ".join(r["text"] for r in results).lower()
            found = any(k.lower() in text for k in item["keywords"])
            hits_ok += found
            print(f"[{'PASS' if found else 'FAIL'}] best={best:.2f}  {item['question']}")
        else:
            unanswerable_total += 1
            refused = best < config.MIN_SCORE
            refused_ok += refused
            print(f"[{'PASS' if refused else 'FAIL'}] best={best:.2f}  (should refuse) {item['question']}")

    print("\n--- Results ---")
    if answerable_total:
        print(f"Retrieval hit rate @ {top_k}: {hits_ok}/{answerable_total} = {hits_ok / answerable_total:.0%}")
    if unanswerable_total:
        print(f"Correct refusals: {refused_ok}/{unanswerable_total} = {refused_ok / unanswerable_total:.0%}")


if __name__ == "__main__":
    evaluate()