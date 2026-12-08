import asyncio
import json
import re
import sys
import time

from src.agent.agent import ask_agent, make_agent
from src.agent.questions import make_agent_questions
from src.agent.tools import load_corpus
from src.answer.llm import ask_llm
from src.answer.pipeline import run
from src.config import data
from src.retrieval.rewrite import rewrite


def right(text, want):
    nums = [float(x.rstrip(".,").replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", text) if x.rstrip(".,")]
    return any(abs(n - want) <= max(0.5, 0.005 * want) for n in nums)

def main():
    qs = make_agent_questions(int(sys.argv[2]) if len(sys.argv) > 2 else 10)
    chunks, idx, _ = load_corpus()
    rows = []
    print(f"{'system':9} correct calc-used errors  sec/q")
    with asyncio.Runner() as runner:
        def plain(q): return "".join(ask_llm(q, run(rewrite(q), chunks, idx, 4))), []
        systems = {"pipeline": plain}
        for kind in ("function", "react"):
            systems[kind] = lambda q, a=make_agent(kind): runner.run(ask_agent(a, q))
        for name, fn in systems.items():
            ok = calc = bad = 0
            start = time.time()
            for q in qs:
                try: text, used = fn(q["question"])
                except Exception as e: text, used, bad = "", [], bad + 1; print(f"  {name} error: {type(e).__name__}: {str(e)[:80]}")
                ok += right(text, q["answer"])
                calc += "calculate" in used
            sec = (time.time() - start) / len(qs)
            print(f"{name:9} {ok / len(qs):7.2f} {calc / len(qs):9.2f} {bad:6d} {sec:6.0f}")
            rows.append({"system": name, "correct": ok / len(qs), "calc_used": calc / len(qs), "errors": bad, "sec": sec})
    data("eval_agent.json").write_text(json.dumps(rows, indent=1))

if __name__ == "__main__":
    main()
