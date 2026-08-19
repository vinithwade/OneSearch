# scrape_and_index.py
import requests
import re
from bs4 import BeautifulSoup
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer

# 1. Initialize Qdrant and CLIP model
print("Connecting to Qdrant & loading Multimodal CLIP...")
client = QdrantClient(path="./qdrant_data")
model = SentenceTransformer("clip-ViT-B-32")
COLLECTION_NAME = "fashion_catalog"
VECTOR_DIM = 512

if not client.collection_exists(COLLECTION_NAME):
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=VECTOR_DIM, distance=Distance.COSINE),
    )

def clean_html_description(html_text: str) -> str:
    """Strips HTML tags from product descriptions to get clean fabric & fit text."""
    if not html_text:
        return ""
    soup = BeautifulSoup(html_text, "html.parser")
    clean_text = soup.get_text(separator=" ").strip()
    return re.sub(r"\s+", " ", clean_text)

def categorize_product(title: str, product_type: str) -> str:
    """Classifies garment into topwear, bottomwear, outerwear, or accessories."""
    text = (title + " " + product_type).lower()
    if any(w in text for w in ["jacket", "bomber", "coat", "overshirt", "hoodie", "cardigan", "blazer"]):
        return "outerwear"
    elif any(w in text for w in ["pant", "trouser", "cargo", "jean", "denim", "short", "jogger"]):
        return "bottomwear"
    elif any(w in text for w in ["tee", "t-shirt", "shirt", "top", "mock", "turtleneck", "sweater", "polo"]):
        return "topwear"
    elif any(w in text for w in ["belt", "cap", "hat", "bag", "sunglass", "socks", "wallet"]):
        return "accessories"
    return "topwear"

def scrape_shopify_brand(brand_name: str, domain_url: str, limit: int = 30):
    """Fetches live products from any Shopify-powered D2C store."""
    endpoint = f"{domain_url.rstrip('/')}/products.json?limit={limit}"
    headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}

    print(f"\n--- Scraping live catalog from {brand_name} ({domain_url}) ---")
    try:
        res = requests.get(endpoint, headers=headers, timeout=10)
        if res.status_code != 200:
            print(f"Failed to fetch {brand_name}: Status Code {res.status_code}")
            return []

        data = res.json()
        raw_products = data.get("products", [])
        print(f"Found {len(raw_products)} live products from {brand_name}.")

        extracted_items = []
        for p in raw_products:
            # Check availability
            variants = p.get("variants", [])
            is_available = any(v.get("available", False) for v in variants)
            
            # Get price from first variant
            price = float(variants[0].get("price", 0)) if variants else 0.0
            
            # Get main image
            images = p.get("images", [])
            image_url = images[0].get("src") if images else ""
            if not image_url:
                continue  # Skip items without images

            title = p.get("title", "")
            handle = p.get("handle", "")
            body_html = p.get("body_html", "")
            description = clean_html_description(body_html)
            product_type = p.get("product_type", "")
            category = categorize_product(title, product_type)

            product_url = f"{domain_url.rstrip('/')}/products/{handle}"

            extracted_items.append({
                "id": p.get("id"),
                "title": title,
                "brand": brand_name,
                "category": category,
                "garment_type": product_type or title.split()[-1],
                "silhouette_cut": "relaxed streetwear fit",
                "fabric_texture": description[:100] or "premium quality fabric",
                "color": "neutral tones",
                "aesthetic": "modern streetwear indie",
                "price": price,
                "in_stock": is_available,
                "image_url": image_url,
                "product_url": product_url
            })

        return extracted_items

    except Exception as e:
        print(f"Error scraping {brand_name}: {e}")
        return []

def index_scraped_products(products: list):
    """Encodes scraped products with CLIP and upserts into Qdrant."""
    if not products:
        return

    print(f"\nGenerating CLIP embeddings for {len(products)} scraped items...")
    points = []
    
    texts = [
        f"{p['title']} by {p['brand']}. Category: {p['category']}. {p['fabric_texture']}."
        for p in products
    ]
    
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)
    
    for prod, vec in zip(products, vectors):
        points.append(
            PointStruct(
                id=prod["id"],
                vector=vec.tolist(),
                payload=prod
            )
        )
        
    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"Successfully added {len(points)} live D2C products to Qdrant!")

# 3. Execution
if __name__ == "__main__":
    # You can add any Shopify-powered fashion brand website URL here
    TARGET_BRANDS = [
        {"name": "Snitch", "url": "https://www.snitch.co.in"},
        {"name": "Almost Gods", "url": "https://almostgods.com"},
        {"name": "Bluorng", "url": "https://bluorng.com"}
    ]

    all_scraped_items = []
    for brand in TARGET_BRANDS:
        items = scrape_shopify_brand(brand["name"], brand["url"], limit=15)
        all_scraped_items.extend(items)

    if all_scraped_items:
        index_scraped_products(all_scraped_items)