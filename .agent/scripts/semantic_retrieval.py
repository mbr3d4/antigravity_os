import os
import sys
import json
import logging
from pathlib import Path

# Tentativa de importação graceful para evitar crash caso a lib não esteja instalada no ambiente
try:
    import chromadb
    from chromadb.utils import embedding_functions
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class SemanticEngine:
    def __init__(self, workspace_root="."):
        self.workspace_root = Path(workspace_root)
        self.chroma_db_dir = self.workspace_root / ".agent" / "data" / "chroma_db"
        self.knowledge_dir = self.workspace_root / "knowledge" # Based on the KI system
        
        if CHROMA_AVAILABLE:
            self.chroma_db_dir.mkdir(parents=True, exist_ok=True)
            self.client = chromadb.PersistentClient(path=str(self.chroma_db_dir))
            
            # Utilizando mini-LM por padrão para busca RAG rápida
            self.emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
            self.collection = self.client.get_or_create_collection(
                name="antigravity_knowledge",
                embedding_function=self.emb_fn
            )
        else:
            logging.warning("ChromaDB or sentence-transformers not found. Running in MOCK Mode for architectural validation.")

    def vectorize_knowledge(self):
        """Scans the knowledge directory and ingests KIs into ChromaDB"""
        if not CHROMA_AVAILABLE:
            logging.info("[MOCK] Vectorizing KIs into semantic space...")
            return True
            
        if not self.knowledge_dir.exists():
            logging.error(f"Knowledge directory not found: {self.knowledge_dir}")
            return False

        documents = []
        metadatas = []
        ids = []

        # Iterate over Knowledge Items
        for ki_dir in self.knowledge_dir.iterdir():
            if not ki_dir.is_dir(): continue
            
            meta_file = ki_dir / "metadata.json"
            if meta_file.exists():
                with open(meta_file, 'r') as f:
                    meta = json.load(f)
                    
                # The text to embed will be the summary + title
                text_content = f"{meta.get('title', '')}. {meta.get('summary', '')}"
                
                documents.append(text_content)
                metadatas.append({"type": "KI", "title": meta.get('title', '')})
                ids.append(f"KI_{ki_dir.name}")
                
        if documents:
            self.collection.upsert(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            logging.info(f"Successfully vectorized {len(documents)} Knowledge Items into ChromaDB.")
        else:
            logging.info("No Knowledge Items found to vectorize.")
            
        return True

    def search_incidents(self, query_text, top_k=3):
        """Semantic search over the embedded knowledge base, boosted by Operational Utility"""
        # Load utility scores
        utility_map = {}
        registry_path = self.workspace_root / ".agent" / "registry" / "knowledge_registry.json"
        if registry_path.exists():
            try:
                with open(registry_path, 'r') as f:
                    reg = json.load(f)
                    for k_id, k_data in reg.get("knowledge_items", {}).items():
                        utility_map[k_id] = k_data.get("utility_score", 0.0)
            except Exception as e:
                logging.warning(f"Could not load knowledge registry: {e}")

        if not CHROMA_AVAILABLE:
            logging.info(f"[MOCK] Semantic Search query: '{query_text}'")
            # Apply mock utility
            u_score = utility_map.get("PM-001", 0.0)
            logging.info(f"[MOCK] PM-001 Utility Boost applied: {u_score}")
            return {
                "distances": [[0.12 - (u_score * 0.1), 0.25, 0.30]],
                "documents": [
                    ["[MOCK] OOMKilled Node Pressure", "[MOCK] PVC Full", "[MOCK] RabbitMQ Quorum Loss"]
                ],
                "metadatas": [
                    [{"title": "OOM Node", "utility_score": u_score}, {"title": "PVC"}, {"title": "RabbitHA"}]
                ]
            }
            
        results = self.collection.query(
            query_texts=[query_text],
            n_results=top_k
        )
        
        # Re-rank based on utility score (lower distance is better in Chroma usually, assuming L2)
        # We artificially reduce the distance by the utility score * weight.
        if results and results.get("ids") and results.get("distances"):
            for i in range(len(results["ids"][0])):
                doc_id = results["ids"][0][i]
                u_score = utility_map.get(doc_id, 0.0)
                if u_score > 0.0:
                    old_dist = results["distances"][0][i]
                    # Reduce distance by 20% of its value if utility is 1.0
                    new_dist = old_dist * (1.0 - (u_score * 0.2)) 
                    results["distances"][0][i] = new_dist
                    logging.info(f"Boosted {doc_id} distance from {old_dist:.4f} to {new_dist:.4f} due to utility={u_score}")
                    
        logging.info(f"Search for '{query_text}' yielded {len(results['documents'][0])} results.")
        return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Antigravity Semantic Retrieval Engine")
    parser.add_argument("--action", choices=["vectorize", "search"], required=True)
    parser.add_argument("--query", type=str, help="The natural language string to search semantically.")
    
    args = parser.parse_args()
    engine = SemanticEngine()
    
    if args.action == "vectorize":
        engine.vectorize_knowledge()
    elif args.action == "search":
        if not args.query:
            logging.error("Missing --query argument for search.")
            sys.exit(1)
        res = engine.search_incidents(args.query)
        print(json.dumps(res, indent=2))
