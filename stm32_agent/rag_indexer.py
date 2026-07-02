"""RAG indexer using OpenAI embeddings + FAISS"""
import os
import json
import numpy as np
import faiss
from tqdm import tqdm
from .openai_client import OpenAIClient


def build_index(docs_dir, index_path='data/faiss.index', meta_path='data/meta.json'):
    # convenience wrapper: use knowledge_ingest to collect texts
    from .knowledge_ingest import ingest_docs
    ingest_docs(docs_dir, index_path=index_path, meta_path=meta_path)


def build_index_from_texts(texts, metas, index_path='data/faiss.index', meta_path='data/meta.json'):
    if not texts:
        raise RuntimeError('no texts to index')
    client = OpenAIClient()
    embeddings = []
    B = 16
    for i in tqdm(range(0, len(texts), B)):
        batch = texts[i:i+B]
        emb = client.embed(batch)
        embeddings.extend(emb)
    arr = np.array(embeddings).astype('float32')
    dim = arr.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(arr)
    os.makedirs(os.path.dirname(index_path) or '.', exist_ok=True)
    faiss.write_index(index, index_path)
    with open(meta_path, 'w', encoding='utf-8') as fh:
        json.dump([{'text': t, **m} for t, m in zip(texts, metas)], fh, ensure_ascii=False, indent=2)
    print(f'Indexed {len(texts)} passages')
