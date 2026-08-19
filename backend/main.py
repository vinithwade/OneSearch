# main.py
import time
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue, Range
from sentence_transformers import SentenceTransformer
from vision_extractor import extract_outfit_from_image, GarmentItem

app = FastAPI(
    title="Fashion Vision AI & D2C Vector Search Engine",
    description="Searches pre-indexed daily D2C brand catalogs in < 200ms",
    version="4.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load persistent Qdrant & CLIP once into memory
print("Loading Search Engine & Qdrant database...")
client = QdrantClient(path="./qdrant_data")
embedding_model = SentenceTransformer("clip-ViT-B-32")
COLLECTION_NAME = "fashion_catalog"

def search_indexed_d2c_catalog(garment: GarmentItem, max_price: Optional[float] = None, top_k: int = 2):
    """Executes high-speed vector search against the thousands of daily indexed products."""
    query_text = (
        f"{garment.silhouette_cut} {garment.garment_type} in {' '.join(garment.color_palette)}. "
        f"Fabric: {garment.fabric_texture}. Style: {' '.join(garment.aesthetic_tags)}."
    )
    
    query_vector = embedding_model.encode(query_text, normalize_embeddings=True).tolist()
    
    filter_conditions = [
        FieldCondition(key="in_stock", match=MatchValue(value=True)),
        FieldCondition(key="category", match=MatchValue(value=garment.category.lower()))
    ]
    
    if max_price:
        filter_conditions.append(FieldCondition(key="price", range=Range(lte=max_price)))
        
    response = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        query_filter=Filter(must=filter_conditions),
        limit=top_k,
        with_payload=True
    )
    
    matches = []
    for hit in response.points:
        matches.append({
            "similarity_score": round(hit.score, 4),
            "product": hit.payload
        })
    return matches

@app.post("/api/v1/search-by-outfit")
async def search_by_outfit(
    file: UploadFile = File(...),
    max_price: Optional[float] = Query(None, description="Optional maximum price filter"),
    top_k: int = Query(2, description="Number of matches per garment")
):
    start_time = time.time()
    image_bytes = await file.read()
    
    # 1. Vision AI: Extract structured attributes
    outfit = extract_outfit_from_image(image_bytes)
    
    # 2. Instant Vector Search across pre-indexed database
    results_by_garment = []
    for item in outfit.items:
        matches = search_indexed_d2c_catalog(garment=item, max_price=max_price, top_k=top_k)
        results_by_garment.append({
            "garment_attributes": item.model_dump(),
            "matches": matches
        })
        
    latency_ms = int((time.time() - start_time) * 1000)
    
    return {
        "success": True,
        "occasion_summary": outfit.occasion_summary,
        "total_garments_detected": len(outfit.items),
        "results": results_by_garment,
        "latency_ms": latency_ms
    }