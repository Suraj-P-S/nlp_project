# nlp_pipeline/semantic_search.py
import sqlite3
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import os
import pickle

# Paths & model
MODEL_NAME = "all-MiniLM-L6-v2"   # Compact and effective model
INDEX_PATH = "outputs/indexes/faiss.index"
MAPPING_PATH = "outputs/indexes/emb_map.pkl"
DB_PATH = "data/papers.db"

class SemanticSearch:
    def __init__(self, model_name=MODEL_NAME):
        print("Loading model...")
        self.model = SentenceTransformer(model_name)
        self.index = None
        self.paper_ids = []
        self.titles = {}
        print("Model loaded.")

    def build_index(self, batch_size=128):
        print("Building FAISS index...")
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT id, abstract, title FROM papers WHERE abstract IS NOT NULL")
        rows = cur.fetchall()
        conn.close()

        texts = [row[1] for row in rows]
        self.paper_ids = [row[0] for row in rows]
        self.titles = {row[0]: row[2] for row in rows}

        # Compute embeddings in batches
        embeddings = self.model.encode(
            texts, convert_to_numpy=True, show_progress_bar=True, batch_size=batch_size
        )
        d = embeddings.shape[1]

        # Create FAISS index
        index = faiss.IndexFlatL2(d)
        index.add(embeddings.astype('float32'))
        os.makedirs(os.path.dirname(INDEX_PATH), exist_ok=True)
        faiss.write_index(index, INDEX_PATH)

        # Save mapping (paper_id ↔ vector index)
        mapping = {"paper_ids": self.paper_ids, "titles": self.titles}
        with open(MAPPING_PATH, "wb") as f:
            pickle.dump(mapping, f)

        print(f"Saved FAISS index ({INDEX_PATH}) and mapping ({MAPPING_PATH}).")

    def _load_index(self):
        if self.index is None:
            print("Loading FAISS index...")
            self.index = faiss.read_index(INDEX_PATH)
            with open(MAPPING_PATH, "rb") as f:
                mapping = pickle.load(f)
            self.paper_ids = mapping["paper_ids"]
            self.titles = mapping["titles"]
            print("FAISS index loaded.")

    def search(self, query, top_k=5):
        self._load_index()
        q_emb = self.model.encode([query], convert_to_numpy=True)
        D, I = self.index.search(q_emb.astype('float32'), top_k)
        results = []
        for score, idx in zip(D[0], I[0]):
            pid = self.paper_ids[idx]
            results.append({
                "paper_id": pid,
                "score": float(score),
                "title": self.titles.get(pid)
            })
        return results

# Command-line usage
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", action="store_true", help="Build the FAISS index")
    parser.add_argument("--query", type=str, help="Query for semantic search")
    parser.add_argument("--top_k", type=int, default=5, help="Number of results")
    args = parser.parse_args()

    ss = SemanticSearch()

    if args.build:
        ss.build_index()
    elif args.query:
        results = ss.search(args.query, top_k=args.top_k)
        print("Search results:")
        for r in results:
            print(r)
    else:
        print("Use --build to create index or --query to search.")
