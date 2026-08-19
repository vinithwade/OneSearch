# pipeline.py
import time
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue, Range
from sentence_transformers import SentenceTransformer
from vision_extractor import extract_outfit_from_image, GarmentItem

# 1. Initialize components
print("Initializing search engine & loading models...")
client = QdrantClient(path="./qdrant_data")
model = SentenceTransformer("all-MiniLM-L6-v2")
COLLECTION_NAME = "fashion_catalog"

def search_matching_d2c_products(garment: GarmentItem, max_price: float = None, top_k: int = 2):
    """Converts extracted garment attributes into vector search queries with filters."""
    
    # 1. Construct semantic query string
    query_text = (
        f"{garment.silhouette_cut} {garment.garment_type} in {' '.join(garment.color_palette)}. "
        f"Fabric: {garment.fabric_texture}. Aesthetic: {' '.join(garment.aesthetic_tags)}."
    )
    
    # 2. Generate dense vector
    query_vector = model.encode(query_text, normalize_embeddings=True).tolist()
    
    # 3. Build metadata filter (in-stock & matching category)
    filter_conditions = [
        FieldCondition(key="in_stock", match=MatchValue(value=True)),
        FieldCondition(key="category", match=MatchValue(value=garment.category.lower()))
    ]
    
    if max_price:
        filter_conditions.append(FieldCondition(key="price", range=Range(lte=max_price)))
        
    query_filter = Filter(must=filter_conditions)
    
    # 4. Search Qdrant
    response = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        query_filter=query_filter,
        limit=top_k,
        with_payload=True
    )
    
    matches = []
    for hit in response.points:
        matches.append({
            "score": round(hit.score, 4),
            "title": hit.payload["title"],
            "brand": hit.payload["brand"],
            "price": hit.payload["price"],
            "url": hit.payload["product_url"],
            "cut": hit.payload["silhouette_cut"],
            "fabric": hit.payload["fabric_texture"]
        })
    return matches

def run_outfit_finder(image_path: str):
    start_time = time.time()
    
    # Step A: Vision AI extraction
    print(f"\n1. Deconstructing image: '{image_path}'...")
    outfit = extract_outfit_from_image(image_path)
    print(f"   Occasion: {outfit.occasion_summary}")
    print(f"   Found {len(outfit.items)} garments.\n")
    
    # Step B: Vector search per garment
    print("2. Searching D2C Catalog for closest matches...")
    print("=" * 65)
    
    for i, garment in enumerate(outfit.items, 1):
        print(f"\n[Garment #{i}: {garment.silhouette_cut.upper()} {garment.garment_type.upper()} ({garment.category})]")
        matches = search_matching_d2c_products(garment, top_k=2)
        
        if not matches:
            print("  No in-stock matches found for this category.")
            continue
            
        for rank, match in enumerate(matches, 1):
            print(f"  Match #{rank} (Similarity: {match['score'] * 100:.1f}%):")
            print(f"    - Product: {match['title']} by {match['brand']}")
            print(f"    - Price: ₹{match['price']}")
            print(f"    - Cut/Fabric: {match['cut']} | {match['fabric']}")
            print(f"    - Link: {match['url']}")
            
    total_time = int((time.time() - start_time) * 1000)
    print("=" * 65)
    print(f"Total Pipeline Latency: {total_time}ms")

if __name__ == "__main__":
    run_outfit_finder("test_outfit.jpg")