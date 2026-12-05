import sys
import json
import logging
from pathlib import Path

try:
    import chromadb
    from chromadb.utils import embedding_functions
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class SemanticEngine:
    def __init__(self, workspace_root: Path):
        self.workspace_root = workspace_root
        self.chroma_db_dir = self.workspace_root / ".agent" / "data" / "chroma_db"
        
        if CHROMA_AVAILABLE:
            self.chroma_db_dir.mkdir(parents=True, exist_ok=True)
            self.client = chromadb.PersistentClient(path=str(self.chroma_db_dir))
            self.emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
            self.collection = self.client.get_or_create_collection(
                name="hestia_knowledge",
                embedding_function=self.emb_fn
            )
        else:
            logging.warning("ChromaDB or sentence-transformers not found. Running in MOCK Mode.")

    def ingest_document(self, doc_id: str, text: str, metadata: dict):
        """Ingere um documento no banco semântico"""
        if not CHROMA_AVAILABLE:
            logging.info(f"[MOCK] Vectorizing document {doc_id}...")
            return True
            
        self.collection.upsert(
            documents=[text],
            metadatas=[metadata],
            ids=[doc_id]
        )
        logging.info(f"Document semantically ingested: {doc_id}")
        return True

    def search(self, query_text: str, top_k: int = 3):
        """Realiza busca semântica"""
        if not CHROMA_AVAILABLE:
            logging.info(f"[MOCK] Semantic Search query: '{query_text}'")
            return {
                "distances": [[0.12, 0.25, 0.30]],
                "documents": [
                    ["[MOCK] OOMKilled Node Pressure", "[MOCK] PVC Full", "[MOCK] RabbitMQ Quorum Loss"]
                ],
                "metadatas": [
                    [{"title": "OOM Node", "type": "KI"}, {"title": "PVC", "type": "KI"}, {"title": "RabbitHA", "type": "KI"}]
                ]
            }
            
        results = self.collection.query(
            query_texts=[query_text],
            n_results=top_k
        )
        
        logging.info(f"Semantic search for '{query_text}' yielded {len(results['documents'][0])} results.")
        return results
