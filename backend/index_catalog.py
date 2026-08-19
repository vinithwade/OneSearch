# index_catalog.py
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer

client = QdrantClient(path="./qdrant_data")
model = SentenceTransformer("clip-ViT-B-32")
VECTOR_DIM = 512
COLLECTION_NAME = "fashion_catalog"

if client.collection_exists(COLLECTION_NAME):
    client.delete_collection(COLLECTION_NAME)

client.create_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(size=VECTOR_DIM, distance=Distance.COSINE),
)

# Realistic catalog with accurate brown suede jackets, black tops, and trousers
catalog = [
    # --- OUTERWEAR (BROWN SUEDE & EARTH TONES) ---
    {
        "id": 1,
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
    {
        "id": 2,
        "title": "Camel Tan Suede Zip Overshirt",
        "brand": "Almost Gods",
        "category": "outerwear",
        "garment_type": "jacket",
        "silhouette_cut": "boxy relaxed crop",
        "fabric_texture": "soft brushed suede",
        "color": "tan camel brown",
        "aesthetic": "minimalist smart casual autumn",
        "price": 4899.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1520975916090-3105956dac38?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://example.com/products/tan-suede-overshirt"
    },
    {
        "id": 3,
        "title": "Chestnut Brown Corduroy Trucker Jacket",
        "brand": "Rare Rabbit",
        "category": "outerwear",
        "garment_type": "jacket",
        "silhouette_cut": "regular tailored fit",
        "fabric_texture": "heavy ribbed corduroy",
        "color": "dark chestnut brown",
        "aesthetic": "vintage preppy autumn",
        "price": 3999.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1544441893-675973e31985?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://example.com/products/corduroy-trucker"
    },
    {
        "id": 4,
        "title": "Vintage Washed Denim Jacket",
        "brand": "Bluorng",
        "category": "outerwear",
        "garment_type": "jacket",
        "silhouette_cut": "oversized drop shoulder",
        "fabric_texture": "heavywashed rigid denim",
        "color": "faded light blue",
        "aesthetic": "streetwear vintage 90s",
        "price": 4200.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1576995853123-5a10305d93c0?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://example.com/products/denim-jacket"
    },

    # --- TOPWEAR ---
    {
        "id": 5,
        "title": "Minimalist Black Mock-Neck Tee",
        "brand": "Uniqlo",
        "category": "topwear",
        "garment_type": "mock neck top",
        "silhouette_cut": "slim-fit tailored",
        "fabric_texture": "fine knit ribbed cotton",
        "color": "jet black",
        "aesthetic": "minimalist old money clean aesthetic",
        "price": 1490.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1583743814966-8936f5b7be1a?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://example.com/products/mock-neck-black"
    },
    {
        "id": 6,
        "title": "Seamless Ribbed Turtleneck Sweater",
        "brand": "Zara",
        "category": "topwear",
        "garment_type": "turtleneck sweater",
        "silhouette_cut": "snug slim fit",
        "fabric_texture": "fine merino wool blend",
        "color": "solid black",
        "aesthetic": "smart casual minimalist",
        "price": 2290.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1620799140408-edc6dcb6d633?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://example.com/products/black-turtleneck"
    },

    # --- BOTTOMWEAR ---
    {
        "id": 7,
        "title": "Pleated Wide-Leg Cotton Trousers",
        "brand": "Bluetorino",
        "category": "bottomwear",
        "garment_type": "trousers",
        "silhouette_cut": "wide-leg relaxed drape",
        "fabric_texture": "heavy cotton twill",
        "color": "matte black",
        "aesthetic": "korean fashion modern streetwear minimalist",
        "price": 2899.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://example.com/products/wide-black-trousers"
    },

    # --- ACCESSORIES ---
    {
        "id": 8,
        "title": "Slim Italian Leather Belt with Silver Buckle",
        "brand": "Rare Rabbit",
        "category": "accessories",
        "garment_type": "belt",
        "silhouette_cut": "classic thin",
        "fabric_texture": "smooth genuine leather",
        "color": "black silver",
        "aesthetic": "classic minimalist smart",
        "price": 1299.0,
        "in_stock": True,
        "image_url": "https://images.unsplash.com/photo-1624222247344-550fb60583dc?w=600&auto=format&fit=crop&q=80",
        "product_url": "https://example.com/products/leather-belt-silver"
    }
]

print(f"Indexing {len(catalog)} products with accurate imagery and descriptions...")
points = []

for item in catalog:
    searchable_text = (
        f"{item['silhouette_cut']} {item['garment_type']} in {item['color']} color. "
        f"Fabric: {item['fabric_texture']}. Style: {item['aesthetic']} by {item['brand']}."
    )
    vector = model.encode(searchable_text, normalize_embeddings=True).tolist()
    points.append(PointStruct(id=item["id"], vector=vector, payload=item))

client.upsert(collection_name=COLLECTION_NAME, points=points)
print("Catalog updated successfully!")