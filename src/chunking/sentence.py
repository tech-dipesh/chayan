def make_sentence(pages):
    from llama_index.core.node_parser import SentenceSplitter
    split = SentenceSplitter(chunk_size=140, chunk_overlap=20, tokenizer=str.split).split_text
    return [{"page": p["page"], "text": t} for p in pages for t in split(p["text"]) if len(t) > 50]
