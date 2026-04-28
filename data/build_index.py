# data/build_index.py

import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document


def build_catalog_index(catalog_path: str, index_path: str) -> None:
    with open(catalog_path, encoding="utf-8") as f:
        products = json.load(f)

    docs = []
    for p in products:
        # Build a rich text description for embedding
        tags_str = ", ".join(p.get("tags", []))
        text = (
            f"{p['name']} by {p['brand']}. "
            f"Category: {p['category']}. "
            f"Age range: {p['age_range']}. "
            f"Tags: {tags_str}. "
            f"Price: {p['price_aed']} AED."
        )
        docs.append(Document(page_content=text, metadata=p))

    print(f"  Embedding {len(docs)} products with all-MiniLM-L6-v2 (local)...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    vectorstore = FAISS.from_documents(docs, embeddings)
    vectorstore.save_local(index_path)
    print(f"[OK] Index built: {len(docs)} products saved to '{index_path}'")


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    catalog_path = base / "catalog.json"
    index_path = base / "faiss_index"

    if not catalog_path.exists():
        raise FileNotFoundError(
            f"catalog.json not found at {catalog_path}. "
            "Run 'python data/generate_catalog.py' first."
        )

    build_catalog_index(str(catalog_path), str(index_path))
