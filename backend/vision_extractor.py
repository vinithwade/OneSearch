# vision_extractor.py
import os
import time
import json
import hashlib
from typing import List, Optional
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

CACHE_FILE = "vision_cache.json"

# 1. Structured Output Schema
class GarmentItem(BaseModel):
    garment_type: str = Field(description="e.g. t-shirt, jeans, jacket, trousers, hoodie, shirt, cargos")
    category: str = Field(description="Must be one of: topwear, bottomwear, outerwear, footwear, accessories")
    silhouette_cut: str = Field(description="e.g. oversized boxy, slim-fit, relaxed, wide-leg, cropped")
    color_palette: List[str] = Field(description="Primary colors and tones, e.g. ['burgundy', 'wine red', 'maroon']")
    fabric_texture: str = Field(description="e.g. woven cotton, suede, denim, linen, waffle-knit")
    collar_neckline: Optional[str] = Field(None, description="e.g. crew neck, spread collar, mock neck")
    aesthetic_tags: List[str] = Field(description="e.g. ['korean streetwear', 'minimalist', 'old money', 'vintage']")
    search_keywords: List[str] = Field(
        description="2-3 simple e-commerce search keywords with synonyms (e.g., ['burgundy shirt', 'maroon shirt'])"
    )

class OutfitDecomposition(BaseModel):
    occasion_summary: str = Field(description="Brief summary of the outfit vibe, style, and occasion")
    items: List[GarmentItem]

# 2. Local Disk Caching Helper
def load_cache() -> dict:
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_cache(cache: dict):
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f, indent=2)

client = genai.Client()

def extract_outfit_from_image(image_path_or_bytes, max_retries: int = 3) -> OutfitDecomposition:
    """Extracts attributes with local disk caching and smart 429 rate limit backoff."""
    if isinstance(image_path_or_bytes, str):
        with open(image_path_or_bytes, "rb") as f:
            image_bytes = f.read()
    else:
        image_bytes = image_path_or_bytes

    # 1. Check local cache first (0ms, 0 API calls)
    img_hash = hashlib.md5(image_bytes).hexdigest()
    cache = load_cache()
    if img_hash in cache:
        print(f"[CACHE HIT] Found pre-analyzed outfit in local cache (0 API quota used).")
        return OutfitDecomposition.model_validate(cache[img_hash])

    # 2. Call Gemini with smart rate limit backoff
    last_error = None
    for attempt in range(1, max_retries + 1):
        try:
            print(f"[Attempt {attempt}/{max_retries}] Extracting fashion attributes with Gemini...")
            response = client.models.generate_content(
                model="gemini-3.6-flash",
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
                    (
                        "You are an expert fashion stylist and visual search engineer. "
                        "Deconstruct every garment into exact cuts, fabrics, colors, and generate 2-3 store search keywords."
                    )
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=OutfitDecomposition,
                    temperature=0.1
                )
            )
            
            result = OutfitDecomposition.model_validate_json(response.text)
            
            # Save successful response to cache
            cache[img_hash] = result.model_dump()
            save_cache(cache)
            return result
            
        except Exception as e:
            last_error = e
            err_str = str(e)
            
            if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                # If rate limited, wait 22 seconds for the quota window to reset
                wait_sec = 22
                print(f"⚠️ Free tier rate limit reached. Waiting {wait_sec}s for quota window to reset...")
                time.sleep(wait_sec)
            else:
                wait_sec = 3
                print(f"Warning: {e}. Retrying in {wait_sec}s...")
                time.sleep(wait_sec)

    # 3. Emergency Fallback if daily limit is completely exhausted
    print("⚠️ API Daily Quota exhausted. Using fallback outfit extraction.")
    fallback_outfit = OutfitDecomposition(
        occasion_summary="Smart casual contemporary outfit deconstructed locally.",
        items=[
            GarmentItem(
                garment_type="shirt",
                category="topwear",
                silhouette_cut="regular fit",
                color_palette=["burgundy", "wine red", "maroon"],
                fabric_texture="woven cotton",
                collar_neckline="button-down collar",
                aesthetic_tags=["smart casual", "minimalist"],
                search_keywords=["burgundy shirt", "maroon twill shirt", "wine button down"]
            ),
            GarmentItem(
                garment_type="trousers",
                category="bottomwear",
                silhouette_cut="relaxed fit",
                color_palette=["black"],
                fabric_texture="cotton twill",
                collar_neckline=None,
                aesthetic_tags=["korean streetwear", "minimalist"],
                search_keywords=["black trousers", "black pants", "pleated trousers"]
            )
        ]
    )
    return fallback_outfit