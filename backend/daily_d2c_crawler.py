# daily_d2c_crawler.py
import requests
import time
import re
from bs4 import BeautifulSoup
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer

# 1. Master List of D2C Brand Shopify Endpoints
D2C_BRAND_REGISTRY = [
    {"name": "Fabindia", "url": "https://www.fabindia.com/"},
    {"name": "Manyavar", "url": "https://www.manyavar.com/"},
    {"name": "Biba", "url": "https://www.biba.in/"},
    {"name": "W for Woman", "url": "https://www.wforwoman.com/collections/set"},
    {"name": "Raw Mango", "url": "https://rawmango.com/"},
    {"name": "Kalki Fashion", "url": "https://www.kalkifashion.com/"},
    {"name": "Sabyasachi", "url": "https://sabyasachi.com/"},
    {"name": "Manish Malhotra", "url": "https://manishmalhotra.in/"},
    {"name": "Anita Dongre", "url": "https://www.anitadongre.com/"},
    {"name": "Ritu Kumar", "url": "https://ritukumar.com/"},
    {"name": "House of Masaba", "url": "https://www.houseofmasaba.com/"},
    {"name": "Tarun Tahiliani", "url": "https://taruntahiliani.com/collections/womenswear-tt"},
    {"name": "Rare Rabbit", "url": "https://thehouseofrare.com/"},
    {"name": "Bombay Shirt Company", "url": "https://bombayshirts.com/"},
    {"name": "Nicobar", "url": "https://www.nicobar.com/"},
    {"name": "Snitch", "url": "https://www.snitch.com/"},
    {"name": "The Souled Store", "url": "https://www.thesouledstore.com/"},
    {"name": "Bonkers Corner", "url": "https://www.bonkerscorner.com/"},
    {"name": "Bewakoof", "url": "https://www.bewakoof.com/"},
    {"name": "Wrogn", "url": "https://wrogn.com/"},
    {"name": "Flying Machine", "url": "https://flyingmachine.nnnow.com/"},
    {"name": "Spykar", "url": "https://spykar.com/collections/men"},
    {"name": "Killer Jeans", "url": "https://www.killerjeans.com/"},
    {"name": "Mufti", "url": "https://www.muftijeans.in/"},
    {"name": "Raymond", "url": "https://www.raymond.in/"},
    {"name": "Louis Philippe", "url": "https://louisphilippe.abfrl.in/"},
    {"name": "Peter England", "url": "https://peterengland.abfrl.in/"},
    {"name": "Allen Solly", "url": "https://allensolly.abfrl.in/"},
    {"name": "Westside", "url": "https://westside.com/"},
    {"name": "Blissclub", "url": "https://blissclub.com/"},
    {"name": "Zivame", "url": "https://www.zivame.com/"},
    {"name": "Clovia", "url": "https://www.clovia.com/"},
    {"name": "Soch", "url": "https://www.soch.com/in/"},
    {"name": "Aurelia", "url": "https://shopforaurelia.com/collections/festive"},
    {"name": "Libas", "url": "https://www.libas.in/"},
    {"name": "Global Desi", "url": "https://www.globaldesi.in/"},
    {"name": "AND India", "url": "https://www.andindia.com/"},
    {"name": "Nalli Silks", "url": "https://www.nalli.com/"},
    {"name": "Jaypore", "url": "https://www.jaypore.com/"},
    {"name": "Mulmul", "url": "https://shopmulmul.com/"},
    {"name": "Koskii", "url": "https://www.koskii.com/"},
    {"name": "Blackberrys", "url": "https://blackberrys.com/"},
    {"name": "Indian Terrain", "url": "https://indianterrain.com/"},
    {"name": "Monte Carlo", "url": "https://www.montecarlo.in/"},
    {"name": "Cantabil", "url": "https://cantabilshop.com/"},
    {"name": "HRX", "url": "https://www.hrxbrand.com/"},
    {"name": "Shiv Naresh", "url": "https://www.shivnaresh.in/"},
    {"name": "Wildcraft", "url": "https://wildcraft.com/"},
    {"name": "Bluorng", "url": "https://bluorng.com/"},
    {"name": "Jaywalking", "url": "https://www.jaywalking.in/"},
    {"name": "Urban Monkey", "url": "https://www.urbanmonkey.com/"},
    {"name": "Torani", "url": "https://www.torani.in/"},
    {"name": "Gaurav Gupta", "url": "https://gauravguptastudio.com/"},
    {"name": "Rahul Mishra", "url": "https://rahulmishra.in/"},
    {"name": "Powerlook", "url": "https://www.powerlook.in/"},
]

# 2. Connect to Qdrant & CLIP
print("Initializing Qdrant and CLIP embedding engine...")
client = QdrantClient(path="./qdrant_data")
model = SentenceTransformer("clip-ViT-B-32")
COLLECTION_NAME = "fashion_catalog"
VECTOR_DIM = 512

def setup_collection():
    """Initializes or ensures collection exists with 512 dimensions."""
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=VECTOR_DIM, distance=Distance.COSINE),
        )

def clean_html(raw_html: str) -> str:
    if not raw_html:
        return ""
    soup = BeautifulSoup(raw_html, "html.parser")
    return re.sub(r"\s+", " ", soup.get_text(separator=" ")).strip()

def detect_category(title: str, product_type: str) -> str:
    text = (title + " " + product_type).lower()
    if any(w in text for w in ["jacket", "bomber", "coat", "overshirt", "hoodie", "cardigan", "blazer"]):
        return "outerwear"
    elif any(w in text for w in ["pant", "trouser", "cargo", "jean", "denim", "short", "jogger"]):
        return "bottomwear"
    elif any(w in text for w in ["tee", "t-shirt", "shirt", "top", "mock", "turtleneck", "sweater", "polo"]):
        return "topwear"
    elif any(w in text for w in ["cap", "hat", "belt", "bag", "sunglass", "socks", "wallet", "beanie"]):
        return "accessories"
    return "topwear"

def scrape_entire_brand_catalog(brand: dict, max_pages: int = 3) -> list:
    """Paginates through a brand's full catalog fetching all available products."""
    all_products = []
    headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}

    print(f"\nCrawling brand: {brand['name']} ({brand['url']})...")
    
    for page in range(1, max_pages + 1):
        url = f"{brand['url'].rstrip('/')}/products.json?limit=250&page={page}"
        try:
            res = requests.get(url, headers=headers, timeout=12)
            if res.status_code != 200:
                break
            
            data = res.json()
            products = data.get("products", [])
            if not products:
                break  # Reached end of catalog

            for p in products:
                variants = p.get("variants", [])
                is_in_stock = any(v.get("available", False) for v in variants)
                price = float(variants[0].get("price", 0)) if variants else 0.0

                images = p.get("images", [])
                if not images:
                    continue
                image_url = images[0].get("src")

                title = p.get("title", "")
                handle = p.get("handle", "")
                body = clean_html(p.get("body_html", ""))
                product_type = p.get("product_type", "")
                category = detect_category(title, product_type)
                product_url = f"{brand['url'].rstrip('/')}/products/{handle}"

                all_products.append({
                    "id": p.get("id"),
                    "title": title,
                    "brand": brand["name"],
                    "category": category,
                    "garment_type": product_type or title.split()[-1],
                    "silhouette_cut": "relaxed fit",
                    "fabric_texture": body[:120] or "premium quality fabric",
                    "color": "diverse shades",
                    "aesthetic": "streetwear modern",
                    "price": price,
                    "in_stock": is_in_stock,
                    "image_url": image_url,
                    "product_url": product_url
                })

            print(f"  - Page {page}: fetched {len(products)} products.")
            time.sleep(0.5)  # Polite crawling delay

        except Exception as e:
            print(f"  - Error fetching {brand['name']} page {page}: {e}")
            break

    return all_products

def run_daily_crawl():
    """Main job that scrapes all D2C brands, generates embeddings, and saves to Qdrant."""
    setup_collection()
    start_time = time.time()
    
    total_scraped = []
    for brand in D2C_BRAND_REGISTRY:
        brand_items = scrape_entire_brand_catalog(brand, max_pages=2)
        total_scraped.extend(brand_items)

    print(f"\nTotal products gathered from all brands: {len(total_scraped)}")
    if not total_scraped:
        return

    # Batch Vectorization and Indexing into Qdrant
    print("Generating 512-dim CLIP embeddings in batches of 64...")
    batch_size = 64
    for i in range(0, len(total_scraped), batch_size):
        batch = total_scraped[i:i + batch_size]
        
        texts = [
            f"{p['title']} by {p['brand']}. Category: {p['category']}. {p['fabric_texture']}."
            for p in batch
        ]
        
        vectors = model.encode(texts, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=False)
        
        points = [
            PointStruct(id=prod["id"], vector=vec.tolist(), payload=prod)
            for prod, vec in zip(batch, vectors)
        ]
        
        client.upsert(collection_name=COLLECTION_NAME, points=points)
        print(f"  - Indexed {min(i + batch_size, len(total_scraped))} / {len(total_scraped)} products...")

    total_duration = time.time() - start_time
    print(f"\n[SUCCESS] Daily crawl finished in {total_duration:.2f} seconds.")
    print(f"Qdrant database is updated with fresh products, prices, and stock!")

if __name__ == "__main__":
    run_daily_crawl()