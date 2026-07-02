"""Retriever abstraction. Default: FAISS + OpenAI embeddings. DeepSeek adapter placeholder."""
import os
import json
import numpy as np
import faiss
from .openai_client import OpenAIClient

class Retriever:
    def __init__(self, index_path='data/faiss.index', meta_path='data/meta.json', client: OpenAIClient=None):
        self.client = client or OpenAIClient()
        self.index_path = index_path
        self.meta_path = meta_path
        if os.path.exists(index_path):
            self.index = faiss.read_index(index_path)
            with open(meta_path, 'r', encoding='utf-8') as fh:
                self.meta = json.load(fh)
        else:
            self.index = None
            self.meta = []

    def get_topk(self, query, top_k=3):
        if self.index is None:
            return []
        q_emb = self.client.embed([query])[0]
        qv = np.array([q_emb]).astype('float32')
        D, I = self.index.search(qv, top_k)
        results = []
        for idx in I[0]:
            if idx < 0 or idx >= len(self.meta):
                continue
            entry = self.meta[idx]
            results.append(entry.get('text', '') + f"\n(source: {entry.get('source')}#slice-{entry.get('slice_index')})")
        return results

# DeepSeek adapter placeholder
class DeepSeekRetriever(Retriever):
    def __init__(self, endpoint=None, api_key=None):
        # placeholder: implement DeepSeek calls if endpoint/key provided
        raise NotImplementedError('DeepSeek integration not implemented in this sprint')
