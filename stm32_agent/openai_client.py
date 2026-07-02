import os
import openai

class OpenAIClient:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY not set")
        openai.api_key = self.api_key
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.embed_model = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

    def chat(self, messages, max_tokens=800):
        # messages: list of {role, content}
        resp = openai.ChatCompletion.create(model=self.model, messages=messages, max_tokens=max_tokens)
        return resp.choices[0].message.content

    def embed(self, texts):
        resp = openai.Embedding.create(model=self.embed_model, input=texts)
        return [d["embedding"] for d in resp["data"]]
