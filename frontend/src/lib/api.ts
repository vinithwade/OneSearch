// src/lib/api.ts

export interface ProductDetails {
    id: number;
    title: string;
    brand: string;
    category: string;
    garment_type: string;
    silhouette_cut: string;
    fabric_texture: string;
    color: string;
    aesthetic: string;
    price: number;
    in_stock: boolean;
    product_url: string;
  }
  
  export interface MatchResult {
    similarity_score: number;
    product: ProductDetails;
  }
  
  export interface GarmentAttributes {
    garment_type: string;
    category: string;
    silhouette_cut: string;
    color_palette: string[];
    fabric_texture: string;
    collar_neckline?: string;
    aesthetic_tags: string[];
  }
  
  export interface GarmentSearchResult {
    garment_attributes: GarmentAttributes;
    matches: MatchResult[];
  }
  
  export interface OutfitSearchResponse {
    success: boolean;
    occasion_summary: string;
    total_garments_detected: number;
    results: GarmentSearchResult[];
    latency_ms: number;
  }
  
  const BACKEND_URL = "http://127.0.0.1:8000";
  
  export async function searchByOutfitImage(
    imageFile: File,
    maxPrice?: number,
    topK: number = 2
  ): Promise<OutfitSearchResponse> {
    const formData = new FormData();
    formData.append("file", imageFile);
  
    let url = `${BACKEND_URL}/api/v1/search-by-outfit?top_k=${topK}`;
    if (maxPrice) {
      url += `&max_price=${maxPrice}`;
    }
  
    const response = await fetch(url, {
      method: "POST",
      body: formData,
    });
  
    if (!response.ok) {
      const errText = await response.text();
      throw new Error(`API Error (${response.status}): ${errText}`);
    }
  
    return response.json();
  }



  // Add `image_url: string;` to ProductDetails in src/lib/api.ts:
export interface ProductDetails {
    id: number;
    title: string;
    brand: string;
    category: string;
    garment_type: string;
    silhouette_cut: string;
    fabric_texture: string;
    color: string;
    aesthetic: string;
    price: number;
    in_stock: boolean;
    image_url: string;
    product_url: string;
    
  }
  