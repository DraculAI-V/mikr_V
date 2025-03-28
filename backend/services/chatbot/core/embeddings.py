from langchain.embeddings.base import Embeddings

class CustomSentenceTransformerEmbeddings(Embeddings):
    def __init__(self, model):
        self.model = model
        self.query_prompt_name = "s2p_query"

    def embed_documents(self, texts):
        return self.model.encode(texts, batch_size=16, show_progress_bar=True, device="cuda").tolist()
    
    def embed_query(self, texts):
        return self.model.encode(texts, prompt_name=self.query_prompt_name).tolist()
