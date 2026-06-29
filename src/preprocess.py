import os
import json
from langchain_text_splitters import RecursiveCharacterTextSplitter

class TNGovPreprocessor:
    def __init__(self, input_path="../data/scraped_services.json", output_path="../data/processed_chunks.json"):
        self.input_path = input_path
        self.output_path = output_path
        # Optimized chunk size to keep entire department schemes/service definitions unified
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,
            chunk_overlap=150,
            length_function=len,
            separators=["\n\n", "\n", " | ", ". ", " ", ""]
        )

    def process_data(self):
        if not os.path.exists(self.input_path):
            print(f"Error: Raw data file not found at {self.input_path}. Run Phase 1 first.")
            return

        print(f"Loading raw data from {self.input_path}...")
        with open(self.input_path, 'r', encoding='utf-8') as f:
            raw_records = json.load(f)

        processed_chunks = []
        print(f"Beginning semantic processing across {len(raw_records)} pages...")

        for record in raw_records:
            dept = record.get("department", "General")
            url = record.get("url", "")
            content = record.get("content", "")

            if not content.strip():
                continue

            # Break page content down into contextually bounded chunks
            chunks = self.text_splitter.split_text(content)

            for i, chunk_text in enumerate(chunks):
                # Enrich each chunk with strict tracking metadata
                processed_chunks.append({
                    "id": f"{url.split('/')[-1]}_chunk_{i}",
                    "text": chunk_text,
                    "metadata": {
                        "department": dept,
                        "source_url": url,
                        "chunk_index": i
                    }
                })

        # Save out the transformed data
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        with open(self.output_path, 'w', encoding='utf-8') as f:
            json.dump(processed_chunks, f, ensure_ascii=False, indent=4)

        print(f"\nPhase 2 Complete! Generated {len(processed_chunks)} optimized metadata-enriched chunks.")
        print(f"Saved payload schema to: {self.output_path}")

if __name__ == "__main__":
    preprocessor = TNGovPreprocessor()
    preprocessor.process_data()