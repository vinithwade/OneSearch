# add_diverse_catalog.py
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct
from sentence_transformers import SentenceTransformer

client = QdrantClient(path="./qdrant_data")
model = SentenceTransformer("clip-ViT-B-32")
COLLECTION_NAME = "fashion_catalog"

# New diverse collection including burgundy shirts, overshirts, caps, and trousers
new_inventory = [
    # --- BURGUNDY & DIVERSE SHIRTS (TOPWEAR) ---
    {
        "id": 501,
        "title": "Burgundy Solid Twill Button-Down Shirt",
        "brand": "Snitch",
        "category": "topwear",
        "garment_type": "shirt",
        "silhouette_cut": "regular tailored fit",
        "fabric_texture": "100% woven cotton twill",
        "color": "burgundy wine red maroon",
        "aesthetic": "smart casual clean aesthetic",
        "price": 1299.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://www.snitch.co.in/products/burgundy-twill-shirt"
    },
    {
        "id": 502,
        "title": "Wine Red Relaxed Linen Cotton Shirt",
        "brand": "Almost Gods",
        "category": "topwear",
        "garment_type": "shirt",
        "silhouette_cut": "relaxed breezy fit",
        "fabric_texture": "breathable linen cotton blend",
        "color": "wine red deep maroon",
        "aesthetic": "minimalist smart autumn",
        "price": 2899.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://almostgods.com/products/wine-linen-shirt"
    },
    {
        "id": 503,
        "title": "Deep Maroon Corduroy Overshirt",
        "brand": "Rare Rabbit",
        "category": "topwear",
        "garment_type": "shirt",
        "silhouette_cut": "relaxed boxy overshirt",
        "fabric_texture": "soft ribbed corduroy",
        "color": "maroon burgundy",
        "aesthetic": "vintage retro casual",
        "price": 3299.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1598033129183-c4f50c736f10?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://rarerabbit.com/products/corduroy-overshirt"
    },

    # --- HEADWEAR & ACCESSORIES ---
    {
        "id": 504,
        "title": "Beige Cotton Canvas Baseball Cap",
        "brand": "Bluorng",
        "category": "accessories",
        "garment_type": "cap",
        "silhouette_cut": "classic 6-panel curved brim",
        "fabric_texture": "heavy washed cotton canvas",
        "color": "beige sand tan",
        "aesthetic": "streetwear minimalist clean",
        "price": 1499.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1588850561407-ed78c282e89b?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://bluorng.com/products/beige-canvas-cap"
    },
    {
        "id": 505,
        "title": "Minimalist Matte Black Chrono Watch",
        "brand": "Rare Rabbit",
        "category": "accessories",
        "garment_type": "watch",
        "silhouette_cut": "slim minimal dial",
        "fabric_texture": "leather strap stainless steel",
        "color": "black silver",
        "aesthetic": "smart modern minimal",
        "price": 3499.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1524805444758-089113d48a6d?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://rarerabbit.com/products/chrono-watch"
    }
]

print(f"Adding {len(new_inventory)} new shirts, caps, and accessories into Qdrant...")
points = []

for item in new_inventory:
    searchable_text = (
        f"{item['silhouette_cut']} {item['garment_type']} in {item['color']} color. "
        f"Fabric: {item['fabric_texture']}. Style: {item['aesthetic']} by {item['brand']}."
    )
    vector = model.encode(searchable_text, normalize_embeddings=True).tolist()
    points.append(PointStruct(id=item["id"], vector=vector, payload=item))

client.upsert(collection_name=COLLECTION_NAME, points=points)
print("Successfully added burgundy shirts and accessories to your database!")