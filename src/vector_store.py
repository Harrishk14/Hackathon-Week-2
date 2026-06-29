import os
import json
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

# Load environmental variables from .env
load_dotenv()

class TNGovVectorStore:
    def __init__(self, chunks_path="../data/processed_chunks.json", index_dir="../db/faiss_index"):
        self.chunks_path = chunks_path
        self.index_dir = index_dir
        
        # Initialize OpenAI Embeddings using text-embedding-3-small (cost-effective & high performance)
        if not os.getenv("OPENAI_API_KEY"):
            raise ValueError("OPENAI_API_KEY not found in environment. Check your .env file.")
            
        self.embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    def build_index(self):
        if not os.path.exists(self.chunks_path):
            print(f"Error: Processed chunks not found at {self.chunks_path}. Run Phase 2 first.")
            return

        print(f"Reading processed chunks from {self.chunks_path}...")
        with open(self.chunks_path, 'r', encoding='utf-8') as f:
            chunks_data = json.load(f)

        print(f"Converting {len(chunks_data)} text snippets into LangChain Document formats...")
        documents = []
        for chunk in chunks_data:
            # Reconstruct into LangChain Document structures matching text + metadata maps
            doc = Document(
                page_content=chunk["text"],
                metadata=chunk["metadata"]
            )
            documents.append(doc)

        print("Generating embeddings via OpenAI and building FAISS matrix index...")
        # This will securely call OpenAI to vectorize the texts and construct the FAISS index structure
        db = FAISS.from_documents(documents, self.embeddings)

        # Save index locally to disk
        print(f"Saving FAISS index locally into folder directory: {self.index_dir}...")
        db.save_local(self.index_dir)
        print("Successfully generated and locked FAISS vector store database locally!")

if __name__ == "__main__":
    store = TNGovVectorStore()
    store.build_index()