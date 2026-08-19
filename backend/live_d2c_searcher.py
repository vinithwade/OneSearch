# live_d2c_searcher.py
import asyncio
import httpx
from typing import List, Dict
from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim
from vision_extractor import GarmentItem

# Load Multimodal CLIP model
model = SentenceTransformer("clip-ViT-B-32")

# Active D2C stores
D2C_STORES = [
    {"name": "Snitch", "base_url": "https://www.snitch.co.in"},
    {"name": "Almost Gods", "base_url": "https://almostgods.com"},
    {"name": "Bluorng", "base_url": "https://bluorng.com"},
]

async def query_shopify_store(client: httpx.AsyncClient, brand: dict, keyword: str) -> List[Dict]:
    """Queries a brand's search endpoint with a specific keyword."""
    url = f"{brand['base_url'].rstrip('/')}/search/suggest.json"
    params = {
        "q": keyword,
        "resources[type]": "product",
        "resources[limit]": 6,
        "resources[options][unavailable_products]": "hide"
    }
    headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}

    try:
        response = await client.get(url, params=params, headers=headers, timeout=3.5)
        if response.status_code != 200:
            return []

        data = response.json()
        raw_products = data.get("resources", {}).get("results", {}).get("products", [])

        candidates = []
        for p in raw_products:
            # Extract price
            try:
                price = float(p.get("price", 0))
            except ValueError:
                price = 0.0

            image_url = p.get("image", "")
            if not image_url:
                continue
            if image_url.startswith("//"):
                image_url = "https:" + image_url

            handle = p.get("handle", "")
            product_url = f"{brand['base_url'].rstrip('/')}/products/{handle}" if handle else p.get("url", "")

            candidates.append({
                "id": str(p.get("id")),
                "title": p.get("title", ""),
                "brand": brand["name"],
                "price": price,
                "image_url": image_url,
                "product_url": product_url,
                "body": p.get("body", "") or p.get("title", "")
            })

        return candidates

    except Exception:
        return []

async def fetch_live_d2c_matches(garment: GarmentItem, max_price: float = None, top_k: int = 2) -> List[Dict]:
    """Searches multiple keywords across all D2C stores, deduplicates, and ranks with CLIP."""
    
    # 1. Gather all search keyword variations
    keywords = garment.search_keywords if garment.search_keywords else []
    # Add fallback color + garment type
    fallback_kw = f"{garment.color_palette[0] if garment.color_palette else ''} {garment.garment_type}".strip()
    if fallback_kw not in keywords:
        keywords.append(fallback_kw)

    print(f"Searching live stores for: {keywords}")

    # 2. Query all stores with all keyword variations concurrently
    async with httpx.AsyncClient() as http_client:
        tasks = []
        for brand in D2C_STORES:
            for kw in keywords[:3]:  # Run top 3 keyword variants
                tasks.append(query_shopify_store(http_client, brand, kw))
                
        results_lists = await asyncio.gather(*tasks)

    # 3. Deduplicate products by unique Product ID
    seen_ids = set()
    unique_candidates = []
    for sublist in results_lists:
        for item in sublist:
            if item["id"] not in seen_ids:
                seen_ids.add(item["id"])
                unique_candidates.append(item)

    if not unique_candidates:
        print("No live products found across stores for these keywords.")
        return []

    # 4. Optional Budget Filter
    if max_price:
        filtered = [c for c in unique_candidates if c["price"] <= max_price]
        if filtered:
            unique_candidates = filtered

    # 5. Semantic Reranking with Multimodal CLIP
    target_description = (
        f"{garment.silhouette_cut} {garment.garment_type} in {' '.join(garment.color_palette)}. "
        f"Fabric: {garment.fabric_texture}. Aesthetics: {' '.join(garment.aesthetic_tags)}."
    )
    target_vec = model.encode(target_description, normalize_embeddings=True)

    candidate_texts = [
        f"{c['title']} by {c['brand']}. {c['body']}"
        for c in unique_candidates
    ]
    candidate_vecs = model.encode(candidate_texts, normalize_embeddings=True)

    # Calculate Cosine Similarities
    scores = cos_sim(target_vec, candidate_vecs)[0].tolist()

    # Pair candidates with their similarity scores and sort descending
    scored_candidates = []
    for cand, score in zip(unique_candidates, scores):
        cand["similarity_score"] = round(float(score), 4)
        scored_candidates.append(cand)

    scored_candidates.sort(key=lambda x: x["similarity_score"], reverse=True)

    # Format top-k results
    top_matches = []
    for item in scored_candidates[:top_k]:
        top_matches.append({
            "similarity_score": item["similarity_score"],
            "product": {
                "id": item["id"],
                "title": item["title"],
                "brand": item["brand"],
                "category": garment.category,
                "garment_type": garment.garment_type,
                "silhouette_cut": garment.silhouette_cut,
                "fabric_texture": garment.fabric_texture,
                "color": ", ".join(garment.color_palette),
                "aesthetic": ", ".join(garment.aesthetic_tags),
                "price": item["price"],
                "in_stock": True,
                "image_url": item["image_url"],
                "product_url": item["product_url"]
            }
        })

    return top_matches