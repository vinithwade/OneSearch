// src/lib/sizeTranslator.ts

export interface MeasurementGuide {
    chest?: number; // inches
    waist?: number; // inches
    length?: number; // inches
  }
  
  // 1. Reference Standard Brands Size Mapping
  export const REFERENCE_BRANDS: Record<string, Record<string, MeasurementGuide>> = {
    Zara: {
      S: { chest: 36, waist: 30 },
      M: { chest: 39, waist: 32 },
      L: { chest: 42, waist: 34 },
      XL: { chest: 45, waist: 36 },
    },
    "H&M": {
      S: { chest: 36, waist: 30 },
      M: { chest: 38, waist: 32 },
      L: { chest: 41, waist: 34 },
      XL: { chest: 44, waist: 36 },
    },
    Uniqlo: {
      S: { chest: 37, waist: 30 },
      M: { chest: 40, waist: 32 },
      L: { chest: 43, waist: 34 },
      XL: { chest: 46, waist: 36 },
    },
  };
  
  // 2. D2C Indie Brands Sizing & Silhouette Charts
  export const D2C_BRANDS_CHARTS: Record<string, {
    fitType: string;
    sizes: Record<string, MeasurementGuide>;
  }> = {
    "Jaywalking": {
      fitType: "Heavy Boxy Oversized (Runs +3 inches larger)",
      sizes: {
        S: { chest: 42, waist: 30 },
        M: { chest: 44, waist: 32 },
        L: { chest: 47, waist: 34 },
        XL: { chest: 50, waist: 36 },
      },
    },
    "Almost Gods": {
      fitType: "Drop-Shoulder Oversized",
      sizes: {
        S: { chest: 41, waist: 30 },
        M: { chest: 43, waist: 32 },
        L: { chest: 46, waist: 34 },
        XL: { chest: 49, waist: 36 },
      },
    },
    "Rare Rabbit": {
      fitType: "Tailored European Slim-Fit (Runs 1 size snug)",
      sizes: {
        S: { chest: 37, waist: 29 },
        M: { chest: 39, waist: 31 },
        L: { chest: 41, waist: 33 },
        XL: { chest: 43, waist: 35 },
      },
    },
    "Bluetorino": {
      fitType: "Relaxed Korean Street Fit",
      sizes: {
        S: { chest: 39, waist: 30 },
        M: { chest: 41, waist: 32 },
        L: { chest: 44, waist: 34 },
        XL: { chest: 47, waist: 36 },
      },
    },
  };
  
  // 3. Size Translation Logic
  export function translateSize(
    referenceBrand: string,
    referenceSize: string,
    targetBrand: string
  ): { recommendedSize: string; note: string; targetChest: number } {
    const userMeasurements = REFERENCE_BRANDS[referenceBrand]?.[referenceSize] || { chest: 39, waist: 32 };
    const userChest = userMeasurements.chest || 39;
  
    const targetChart = D2C_BRANDS_CHARTS[targetBrand] || D2C_BRANDS_CHARTS["Jaywalking"];
    
    let bestSize = "M";
    let minDiff = 999;
    let targetChestVal = 44;
  
    for (const [size, guide] of Object.entries(targetChart.sizes)) {
      const diff = Math.abs((guide.chest || 40) - userChest);
      if (diff < minDiff) {
        minDiff = diff;
        bestSize = size;
        targetChestVal = guide.chest || 40;
      }
    }
  
    let note = `Since ${referenceBrand} size ${referenceSize} is ~${userChest}" chest, we recommend Size ${bestSize} in ${targetBrand} (${targetChart.fitType}).`;
  
    return {
      recommendedSize: bestSize,
      note: note,
      targetChest: targetChestVal,
    };
  }