import hashlib
import json

import chromadb
from llama_index.core import Settings, StorageContext, VectorStoreIndex
from llama_index.core.llms import MockLLM
from llama_index.core.schema import TextNode
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore

from src.config import doc
from src.config import embed as model
from src.llama.models import Chunk
from src.retrieval.index import cache, load_index


def embedder(): return OllamaEmbedding(model_name=model, query_instruction="search_query: ", text_instruction="search_document: ")

def make_nodes(chunks, vectors):
    hide = ["i", "page"]
    return [TextNode(id_=str(i), text=c.text, metadata={"i": i, "page": c.page}, excluded_embed_metadata_keys=hide, excluded_llm_metadata_keys=hide, embedding=v.tolist()) for i, (c, v) in enumerate(zip(map(Chunk.model_validate, chunks), vectors))]

def load_store(name="table"):
    chunks, vectors = load_index(name)
    nodes = make_nodes(chunks, vectors)
    key = hashlib.sha1((json.dumps(chunks) + model).encode()).hexdigest()[:10]
    col = chromadb.PersistentClient(path=str(cache / "chroma")).get_or_create_collection(f"{doc}_{name}_{key}", metadata={"hnsw:space": "cosine"})
    Settings.embed_model, Settings.llm = embedder(), MockLLM()
    store = ChromaVectorStore(chroma_collection=col)
    if col.count() == len(chunks): return chunks, nodes, col, VectorStoreIndex.from_vector_store(store)
    return chunks, nodes, col, VectorStoreIndex(nodes, storage_context=StorageContext.from_defaults(vector_store=store))
