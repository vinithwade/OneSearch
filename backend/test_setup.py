# test_setup.py
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

print("1. Loading embedding model (first run will download ~250MB)...")
model = SentenceTransformer("all-MiniLM-L6-v2")

# Test embedding generation
sample_text = "Oversized beige heavy cotton t-shirt"
vector = model.encode(sample_text)
print(f"2. Embedding generated successfully! Vector dimension: {len(vector)}")

# Test in-memory vector database
print("3. Testing local in-memory Qdrant client...")
client = QdrantClient(":memory:")
print("Environment is ready to go!")