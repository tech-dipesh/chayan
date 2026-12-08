import json
import random
import re
from collections import Counter

from src.config import data
from src.ingest.pages import read_pages
from src.ingest.tables import read_tables


path = data("agent_questions.json")

def to_num(v):
    if re.search(r"[%–]", v): return None
    neg = v.startswith("(")
    n = float(v.strip("()").replace(",", ""))
    return -n if neg else n

def make_agent_questions(n=10):
    if path.exists(): return json.loads(path.read_text())[:n]
    random.seed(11)
    tables = read_tables(read_pages())
    count = Counter(label for t in tables for label, _ in t["rows"])
    out = []
    for t in tables:
        cols = t["cols"]
        for label, values in t["rows"]:
            ok = len(cols) >= 2 and count[label] == 1 and label[0].isupper() and len(label.split()) <= 6 and "(" not in label
            nums = [to_num(v) for v in values[:2]] if ok else []
            if len(nums) == 2 and None not in nums and nums[0] != nums[1]: out.append({"question": f"By how much did {label} change from {cols[1]} to {cols[0]}?", "answer": abs(nums[0] - nums[1]), "page": t["page"]})
    random.shuffle(out)
    path.write_text(json.dumps(out[:30], indent=1))
    return out[:n]
