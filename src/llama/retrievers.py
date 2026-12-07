import numpy as np
from llama_index.core.retrievers import QueryFusionRetriever
from llama_index.retrievers.bm25 import BM25Retriever

from src.llama.store import load_store
from src.retrieval.embed import embed_texts


def make_retrievers(name, k=5):
    chunks, nodes, col, index = load_store(name)
    dense = index.as_retriever(similarity_top_k=k)
    keyword = BM25Retriever.from_defaults(nodes=nodes, similarity_top_k=k)
    mixed = QueryFusionRetriever([dense, keyword], similarity_top_k=k, num_queries=1, mode="reciprocal_rerank", use_async=False)
    def hits(found): return [{**chunks[int(n.node.metadata["i"])], "score": float(n.score or 0)} for n in found]
    def chroma(q):
        v = embed_texts([q], "search_query: ")[0]
        r = col.query(query_embeddings=[(v / np.linalg.norm(v)).tolist()], n_results=k)
        return [{**chunks[int(i)], "score": 1 - d} for i, d in zip(r["ids"][0], r["distances"][0])]
    return {"chroma": chroma, "li-dense": lambda q: hits(dense.retrieve(q)), "li-bm25": lambda q: hits(keyword.retrieve(q)), "li-hybrid": lambda q: hits(mixed.retrieve(q))}
