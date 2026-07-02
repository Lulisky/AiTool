"""Document ingestion: text & PDF -> slices with metadata"""
import os
import json
from pdfminer.high_level import extract_text


def extract_text_from_file(path):
    if path.lower().endswith('.pdf'):
        try:
            return extract_text(path)
        except Exception:
            return ''
    else:
        with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
            return fh.read()


def slice_text(text, min_len=50):
    parts = []
    for para in text.split('\n\n'):
        s = para.strip()
        if len(s) >= min_len:
            parts.append(s)
    return parts


def ingest_docs(docs_dir, index_path='data/faiss.index', meta_path='data/meta.json'):
    """Simple ingestion: extract text files and save metadata. Indexing performed by rag_indexer.
    This function writes out a simple meta JSON with slices, and delegates to rag_indexer for embeddings.
    """
    from .rag_indexer import build_index

    texts = []
    metas = []
    for root, _, files in os.walk(docs_dir):
        for fn in files:
            if not fn.lower().endswith(('.pdf', '.txt', '.md')):
                continue
            p = os.path.join(root, fn)
            txt = extract_text_from_file(p)
            slices = slice_text(txt)
            for i, s in enumerate(slices):
                texts.append(s)
                metas.append({'source': p, 'slice_index': i})
    os.makedirs(os.path.dirname(meta_path) or '.', exist_ok=True)
    with open(meta_path, 'w', encoding='utf-8') as fh:
        json.dump(metas, fh, ensure_ascii=False, indent=2)
    # delegate to rag_indexer
    build_index_from_texts(texts, metas, index_path, meta_path)


def build_index_from_texts(texts, metas, index_path, meta_path):
    from .rag_indexer import build_index_from_texts as _b
    _b(texts, metas, index_path, meta_path)
