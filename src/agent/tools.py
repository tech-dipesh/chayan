import ast
import operator

from llama_index.core.tools import FunctionTool

from src.agent.models import Calc, Search, Table
from src.answer.pipeline import run
from src.chunking.table import row_text
from src.ingest.pages import read_pages
from src.ingest.tables import read_tables
from src.retrieval.bm25 import build
from src.retrieval.index import chunkers
from src.retrieval.rewrite import rewrite


ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow}

def calc_node(n):
    if isinstance(n, ast.Constant) and isinstance(n.value, int | float): return n.value
    if isinstance(n, ast.BinOp) and type(n.op) in ops: return ops[type(n.op)](calc_node(n.left), calc_node(n.right))
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub): return -calc_node(n.operand)
    raise ValueError("only numbers and + - * / ** ( ) are allowed")

def calculate(expr): return str(round(calc_node(ast.parse(expr.replace(",", ""), mode="eval").body), 4))

def load_corpus():
    pages = read_pages()
    chunks = chunkers["table"](pages)
    return chunks, build(chunks), read_tables(pages)

def make_tools():
    chunks, idx, tables = load_corpus()
    def search_pdf(query): return "\n\n".join(f"[page {h['page']}] {h['text'][:600]}" for h in run(rewrite(query), chunks, idx, 4))
    def extract_table(page): return "\n".join(row_text(label, values, t["cols"]) for t in tables if t["page"] == page for label, values in t["rows"][:40]) or f"no table found on page {page}"
    return [
        FunctionTool.from_defaults(fn=search_pdf, name="search_pdf", description="Find passages and table rows in the report. Returns text with page numbers.", fn_schema=Search),
        FunctionTool.from_defaults(fn=extract_table, name="extract_table", description="Return every row of the tables on one pdf page.", fn_schema=Table),
        FunctionTool.from_defaults(fn=calculate, name="calculate", description="Do arithmetic exactly. Use it for every sum, difference, ratio or percentage.", fn_schema=Calc),
    ]
