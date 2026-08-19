# reindex_master.py
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer

# 1. Connect to Qdrant & Load CLIP
print("Resetting database with clean master catalog...")
client = QdrantClient(path="./qdrant_data")
model = SentenceTransformer("clip-ViT-B-32")
COLLECTION_NAME = "fashion_catalog"
VECTOR_DIM = 512

if client.collection_exists(COLLECTION_NAME):
    client.delete_collection(COLLECTION_NAME)

client.create_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(size=VECTOR_DIM, distance=Distance.COSINE),
)

master_catalog = [
    # --- TOPWEAR: SHIRTS & TEES ---
    {
        "id": 1,
        "title": "Burgundy Solid Twill Button-Down Shirt",
        "brand": "Snitch",
        "category": "topwear",
        "garment_type": "shirt",
        "silhouette_cut": "regular fit",
        "fabric_texture": "100% woven cotton twill",
        "color": "burgundy wine red maroon",
        "aesthetic": "smart casual clean",
        "price": 1299.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://www.snitch.co.in/products/burgundy-twill-shirt"
    },
    {
        "id": 2,
        "title": "Wine Red Relaxed Linen Cotton Shirt",
        "brand": "Almost Gods",
        "category": "topwear",
        "garment_type": "shirt",
        "silhouette_cut": "relaxed breezy fit",
        "fabric_texture": "breathable linen cotton",
        "color": "wine red deep maroon",
        "aesthetic": "minimalist smart autumn",
        "price": 2899.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://almostgods.com/products/wine-linen-shirt"
    },
    {
        "id": 3,
        "title": "Minimalist Black Mock-Neck Tee",
        "brand": "Uniqlo",
        "category": "topwear",
        "garment_type": "mock neck top",
        "silhouette_cut": "slim-fit tailored",
        "fabric_texture": "fine knit ribbed cotton",
        "color": "jet black",
        "aesthetic": "minimalist old money clean",
        "price": 1490.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1583743814966-8936f5b7be1a?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://example.com/products/mock-neck-black"
    },

    # --- OUTERWEAR: JACKETS ---
    {
        "id": 4,
        "title": "Tobacco Suede Bomber Jacket",
        "brand": "Jaywalking",
        "category": "outerwear",
        "garment_type": "jacket",
        "silhouette_cut": "relaxed classic fit",
        "fabric_texture": "premium suede leather",
        "color": "tobacco brown chestnut",
        "aesthetic": "vintage retro smart casual",
        "price": 5499.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1548883354-7622d03aca27?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://example.com/products/tobacco-suede-bomber"
    },

    # --- BOTTOMWEAR: TROUSERS ---
    {
        "id": 5,
        "title": "Pleated Wide-Leg Cotton Trousers",
        "brand": "Bluetorino",
        "category": "bottomwear",
        "garment_type": "trousers",
        "silhouette_cut": "wide-leg relaxed drape",
        "fabric_texture": "heavy cotton twill",
        "color": "matte black",
        "aesthetic": "korean fashion modern streetwear",
        "price": 2899.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://example.com/products/wide-black-trousers"
    },

    # --- ACCESSORIES: CAPS & BELTS ---
    {
        "id": 6,
        "title": "Beige Cotton Canvas Baseball Cap",
        "brand": "Bluorng",
        "category": "accessories",
        "garment_type": "cap",
        "silhouette_cut": "classic 6-panel curved brim",
        "fabric_texture": "heavy washed cotton canvas",
        "color": "beige sand tan",
        "aesthetic": "streetwear minimalist",
        "price": 1499.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1588850561407-ed78c282e89b?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://bluorng.com/products/beige-canvas-cap"
    },
    {
        "id": 7,
        "title": "Slim Italian Leather Belt with Silver Buckle",
        "brand": "Rare Rabbit",
        "category": "accessories",
        "garment_type": "belt",
        "silhouette_cut": "classic thin",
        "fabric_texture": "smooth genuine leather",
        "color": "black silver",
        "aesthetic": "classic minimalist",
        "price": 1299.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1624222247344-550fb60583dc?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://example.com/products/leather-belt-silver"
    }
]

print(f"Indexing {len(master_catalog)} items...")
points = []

for item in master_catalog:
    searchable_text = (
        f"{item['silhouette_cut']} {item['garment_type']} in {item['color']} color. "
        f"Fabric: {item['fabric_texture']}. Style: {item['aesthetic']} by {item['brand']}."
    )
    vector = model.encode(searchable_text, normalize_embeddings=True).tolist()
    points.append(PointStruct(id=item["id"], vector=vector, payload=item))

client.upsert(collection_name=COLLECTION_NAME, points=points)
print("Master Catalog indexed successfully!")