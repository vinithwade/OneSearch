// src/app/page.tsx
"use client";

import React, { useState, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Upload,
  Sparkles,
  Ruler,
  ExternalLink,
  Shirt,
  SlidersHorizontal,
  CheckCircle2,
  X,
  RefreshCw,
  Zap,
  ShoppingBag,
  Layers,
  ArrowRight,
  Sliders,
} from "lucide-react";
import { searchByOutfitImage, OutfitSearchResponse, ProductDetails, MatchResult } from "@/lib/api";
import { translateSize, REFERENCE_BRANDS } from "@/lib/sizeTranslator";

const SAMPLE_PRESETS = [
  {
    name: "Autumn Suede Look",
    url: "https://images.unsplash.com/photo-1548883354-7622d03aca27?w=800&auto=format&fit=crop&q=80",
    description: "Suede bomber jacket with dark tones"
  },
  {
    name: "Burgundy Classic",
    url: "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=800&auto=format&fit=crop&q=80",
    description: "Solid twill button-down shirt look"
  },
  {
    name: "Korean Minimalist",
    url: "https://images.unsplash.com/photo-1618354691373-d851c5c3a990?w=800&auto=format&fit=crop&q=80",
    description: "Black mock-neck with wide trousers"
  }
];

export default function LuxuryFashionDiscovery() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [maxPrice, setMaxPrice] = useState<number>(6000);
  const [loading, setLoading] = useState<boolean>(false);
  const [searchResponse, setSearchResponse] = useState<OutfitSearchResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedCategoryFilter, setSelectedCategoryFilter] = useState<string>("all");

  // Sizing Modal State
  const [activeModalProduct, setActiveModalProduct] = useState<ProductDetails | null>(null);
  const [refBrand, setRefBrand] = useState<string>("Zara");
  const [refSize, setRefSize] = useState<string>("M");

  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setSearchResponse(null);
      setError(null);
    }
  };

  const handlePresetSelect = async (presetUrl: string) => {
    try {
      setLoading(true);
      setError(null);
      setPreviewUrl(presetUrl);
      
      const response = await fetch(presetUrl);
      const blob = await response.blob();
      const file = new File([blob], "preset_look.jpg", { type: "image/jpeg" });
      setSelectedFile(file);
      
      const data = await searchByOutfitImage(file, maxPrice, 2);
      setSearchResponse(data);
    } catch (err: any) {
      setError(err.message || "Failed to load preset.");
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!selectedFile) return;
    setLoading(true);
    setError(null);

    try {
      const data = await searchByOutfitImage(selectedFile, maxPrice, 2);
      setSearchResponse(data);
    } catch (err: any) {
      setError(
        err.message ||
          "Failed to connect to backend. Ensure `uvicorn main:app --reload` is running on port 8000."
      );
    } finally {
      setLoading(false);
    }
  };

  const sizeResult = activeModalProduct
    ? translateSize(refBrand, refSize, activeModalProduct.brand)
    : null;

  const filteredResults = searchResponse
    ? searchResponse.results.filter((res) =>
        selectedCategoryFilter === "all"
          ? true
          : res.garment_attributes.category.toLowerCase() === selectedCategoryFilter.toLowerCase()
      )
    : [];

  const hasResults = Boolean(searchResponse);

  return (
    <div className="min-h-screen bg-[#09090b] text-neutral-100 font-sans selection:bg-amber-500 selection:text-black">
      {/* Background Glow */}
      <div className="fixed top-0 left-1/2 -translate-x-1/2 w-[700px] h-[350px] bg-gradient-to-b from-orange-500/10 via-amber-500/5 to-transparent blur-3xl pointer-events-none -z-10" />

      {/* Top Header */}
      <header className="sticky top-0 z-40 backdrop-blur-xl bg-[#09090b]/80 border-b border-white/5 px-4 sm:px-8 py-3.5 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-orange-500 to-amber-400 p-[1px] shadow-lg shadow-orange-500/20">
            <div className="w-full h-full bg-black rounded-[11px] flex items-center justify-center">
              <Sparkles className="w-4 h-4 text-orange-400" />
            </div>
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xs sm:text-sm font-bold tracking-tight text-white uppercase font-mono">
                VISION AI // STYLIST
              </h1>
              <span className="px-1.5 py-0.2 rounded text-[9px] font-bold bg-amber-500/10 text-amber-400 border border-amber-500/20">
                MVP v4.0
              </span>
            </div>
            <p className="text-[10px] text-neutral-400">Multimodal CLIP & D2C Vector Search</p>
          </div>
        </div>

        <div className="hidden sm:flex items-center gap-2 text-[11px] text-neutral-400 bg-white/[0.03] px-3 py-1.5 rounded-full border border-white/5">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
          <span>Live Catalog Synchronized</span>
        </div>
      </header>

      {/* Main Container with Dynamic Split-Screen Layout */}
      <main className="w-full px-4 sm:px-8 pt-6 pb-24">
        {/* Hero Title (Fades out subtly when results appear to give space) */}
        {!hasResults && (
          <motion.section
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center space-y-2 pb-6 max-w-xl mx-auto"
          >
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/[0.04] border border-white/10 text-[11px] text-neutral-300 mb-1">
              <Zap className="w-3 h-3 text-amber-400" />
              <span>Instant D2C matches for any Instagram screenshot</span>
            </div>
            <h2 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
              Find the Outfit. <span className="bg-gradient-to-r from-orange-400 to-amber-300 bg-clip-text text-transparent">Exact Cut & Fit.</span>
            </h2>
          </motion.section>
        )}

        {/* Dynamic Animated Grid */}
        <div
          className={`transition-all duration-500 ease-out ${
            hasResults
              ? "max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-8 items-start"
              : "max-w-xl mx-auto"
          }`}
        >
          {/* LEFT SIDE: Upload & Filter Studio (Animates smoothly from Center to Left) */}
          <motion.div
            layout
            transition={{ type: "spring", stiffness: 300, damping: 28 }}
            className={`w-full ${hasResults ? "lg:col-span-5 xl:col-span-4 lg:sticky lg:top-20" : ""}`}
          >
            <div className="bg-gradient-to-b from-neutral-900/90 to-neutral-950 border border-white/10 rounded-3xl p-5 shadow-2xl space-y-5 backdrop-blur-xl">
              {/* Header */}
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-neutral-300 flex items-center gap-2">
                  <Upload className="w-4 h-4 text-orange-400" />
                  {hasResults ? "Source Image" : "1. Upload or Drop Photo"}
                </span>
                {previewUrl && (
                  <button
                    onClick={() => {
                      setSelectedFile(null);
                      setPreviewUrl(null);
                      setSearchResponse(null);
                    }}
                    className="text-xs text-neutral-400 hover:text-white transition-colors"
                  >
                    Reset
                  </button>
                )}
              </div>

              {/* Upload Dropzone */}
              <div
                onClick={() => fileInputRef.current?.click()}
                className={`relative rounded-2xl overflow-hidden cursor-pointer transition-all duration-300 ${
                  previewUrl
                    ? "border border-white/20 bg-black aspect-[4/3]"
                    : "border-2 border-dashed border-white/10 hover:border-orange-500/40 bg-white/[0.02] py-12"
                }`}
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={handleImageSelect}
                />

                {previewUrl ? (
                  <div className="relative w-full h-full flex items-center justify-center">
                    <img
                      src={previewUrl}
                      alt="Look Preview"
                      className="w-full h-full object-contain"
                    />

                    {/* Laser Scanning Animation */}
                    {loading && (
                      <motion.div
                        initial={{ top: "0%" }}
                        animate={{ top: "100%" }}
                        transition={{ repeat: Infinity, duration: 1.6, ease: "linear" }}
                        className="absolute left-0 right-0 h-1 bg-gradient-to-r from-transparent via-orange-400 to-transparent shadow-[0_0_15px_3px_rgba(251,146,60,0.8)] pointer-events-none"
                      />
                    )}

                    <div className="absolute bottom-2.5 right-2.5 bg-black/80 backdrop-blur-md text-[10px] px-2.5 py-1 rounded-full text-neutral-200 border border-white/10">
                      Tap to change
                    </div>
                  </div>
                ) : (
                  <div className="text-center space-y-3 px-4">
                    <div className="w-12 h-12 mx-auto rounded-2xl bg-white/5 border border-white/10 flex items-center justify-center text-orange-400 shadow-inner">
                      <Upload className="w-5 h-5" />
                    </div>
                    <div>
                      <p className="text-xs font-semibold text-neutral-200">
                        Upload an outfit photo or screenshot
                      </p>
                      <p className="text-[11px] text-neutral-500 mt-0.5">
                        JPG, PNG, WebP supported
                      </p>
                    </div>
                  </div>
                )}
              </div>

              {/* Sample Presets (When no image is uploaded) */}
              {!previewUrl && (
                <div className="space-y-2 pt-1 border-t border-white/5">
                  <span className="text-[10px] uppercase font-bold tracking-wider text-neutral-400">
                    Or Try Sample Presets:
                  </span>
                  <div className="grid grid-cols-3 gap-2">
                    {SAMPLE_PRESETS.map((p, idx) => (
                      <button
                        key={idx}
                        onClick={(e) => {
                          e.stopPropagation();
                          handlePresetSelect(p.url);
                        }}
                        className="text-left p-2 rounded-xl bg-white/[0.03] hover:bg-white/[0.07] border border-white/5 hover:border-orange-500/30 transition-all text-[11px] group"
                      >
                        <p className="font-semibold text-neutral-200 group-hover:text-orange-400 truncate">
                          {p.name}
                        </p>
                        <p className="text-[9px] text-neutral-500 truncate">{p.description}</p>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {/* Budget Filter */}
              <div className="bg-black/40 rounded-2xl p-3.5 border border-white/5 space-y-2">
                <div className="flex justify-between items-center text-xs">
                  <span className="text-neutral-400 flex items-center gap-1.5 font-medium">
                    <Sliders className="w-3.5 h-3.5 text-orange-400" />
                    Budget Filter
                  </span>
                  <span className="font-mono font-bold text-xs text-orange-400">
                    Up to ₹{maxPrice.toLocaleString("en-IN")}
                  </span>
                </div>
                <input
                  type="range"
                  min={1000}
                  max={10000}
                  step={500}
                  value={maxPrice}
                  onChange={(e) => setMaxPrice(Number(e.target.value))}
                  className="w-full accent-orange-500 h-1.5 bg-neutral-800 rounded-lg cursor-pointer"
                />
              </div>

              {/* Action Button */}
              <button
                disabled={!selectedFile || loading}
                onClick={handleSearch}
                className={`w-full py-3.5 px-5 rounded-2xl font-bold text-xs sm:text-sm flex items-center justify-center gap-2 transition-all shadow-xl ${
                  !selectedFile || loading
                    ? "bg-neutral-800 text-neutral-500 cursor-not-allowed"
                    : "bg-gradient-to-r from-orange-500 via-amber-500 to-yellow-400 hover:opacity-95 text-black shadow-orange-500/25 active:scale-[0.99]"
                }`}
              >
                {loading ? (
                  <>
                    <RefreshCw className="w-4 h-4 animate-spin text-black" />
                    <span>Analyzing & Searching D2C Brands...</span>
                  </>
                ) : (
                  <>
                    <Sparkles className="w-4 h-4" />
                    <span>Deconstruct & Match</span>
                  </>
                )}
              </button>
            </div>

            {/* Error Message */}
            {error && (
              <div className="mt-4 p-4 rounded-2xl bg-red-950/60 border border-red-800/80 text-red-200 text-xs flex items-start gap-2.5">
                <span className="text-base">⚠️</span>
                <div>
                  <p className="font-bold">Search Error</p>
                  <p className="text-red-300 mt-0.5">{error}</p>
                </div>
              </div>
            )}
          </motion.div>

          {/* RIGHT SIDE: Matches & Lookbook (Smoothly slides in from the right) */}
          <AnimatePresence>
            {hasResults && (
              <motion.div
                initial={{ opacity: 0, x: 50 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 50 }}
                transition={{ duration: 0.35, ease: "easeOut" }}
                className="w-full lg:col-span-7 xl:col-span-8 space-y-6"
              >
                {/* Occasion Summary */}
                <div className="bg-gradient-to-br from-orange-950/40 via-neutral-900/80 to-neutral-900/40 border border-orange-500/30 rounded-3xl p-5 shadow-xl space-y-1.5 backdrop-blur-md">
                  <div className="flex items-center justify-between">
                    <span className="flex items-center gap-1.5 text-orange-400 text-xs font-bold uppercase tracking-wider font-mono">
                      <Sparkles className="w-3.5 h-3.5" />
                      Vision AI Deconstruction
                    </span>
                    <span className="text-[10px] text-neutral-400 font-mono">
                      {searchResponse?.latency_ms}ms response
                    </span>
                  </div>
                  <p className="text-xs sm:text-sm text-neutral-200 leading-relaxed font-medium">
                    {searchResponse?.occasion_summary}
                  </p>
                </div>

                {/* Category Filter Pills */}
                <div className="flex items-center gap-2 overflow-x-auto pb-1 scrollbar-none">
                  {["all", "topwear", "outerwear", "bottomwear", "accessories"].map((cat) => (
                    <button
                      key={cat}
                      onClick={() => setSelectedCategoryFilter(cat)}
                      className={`px-3.5 py-1.5 rounded-full text-[11px] font-semibold uppercase tracking-wider transition-all whitespace-nowrap ${
                        selectedCategoryFilter === cat
                          ? "bg-white text-black shadow-md"
                          : "bg-white/[0.04] text-neutral-400 hover:text-white border border-white/5"
                      }`}
                    >
                      {cat}
                    </button>
                  ))}
                </div>

                {/* Detected Garments List */}
                <div className="space-y-6">
                  {filteredResults.map((itemResult, idx) => {
                    const garment = itemResult.garment_attributes;
                    return (
                      <motion.div
                        key={idx}
                        initial={{ opacity: 0, y: 15 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: idx * 0.08 }}
                        className="bg-neutral-900/70 border border-white/10 rounded-3xl p-5 space-y-4 shadow-xl backdrop-blur-md"
                      >
                        {/* Garment Header */}
                        <div className="flex items-start justify-between border-b border-white/5 pb-3">
                          <div>
                            <div className="flex items-center gap-2">
                              <span className="text-[10px] font-mono font-bold uppercase px-2 py-0.5 rounded bg-orange-500/10 text-orange-400 border border-orange-500/20">
                                {garment.category}
                              </span>
                              <h3 className="text-sm font-bold text-white capitalize">
                                {garment.silhouette_cut} {garment.garment_type}
                              </h3>
                            </div>
                            <p className="text-[11px] text-neutral-400 mt-1 flex flex-wrap gap-x-3 gap-y-0.5">
                              <span>Fabric: <strong className="text-neutral-200">{garment.fabric_texture}</strong></span>
                              <span>Colors: <strong className="text-neutral-200">{garment.color_palette.join(", ")}</strong></span>
                            </p>
                          </div>
                          <div className="w-8 h-8 rounded-full bg-white/[0.04] flex items-center justify-center text-neutral-400">
                            <Shirt className="w-4 h-4" />
                          </div>
                        </div>

                        {/* Product Match Cards */}
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                          {itemResult.matches.length === 0 ? (
                            <div className="col-span-full py-4 text-center text-xs text-neutral-500 italic bg-black/20 rounded-2xl border border-white/5">
                              No in-stock matches found within budget limit.
                            </div>
                          ) : (
                            itemResult.matches.map((match: MatchResult, mIdx: number) => {
                              const prod = match.product;
                              const matchPct = (match.similarity_score * 100).toFixed(1);

                              return (
                                <div
                                  key={mIdx}
                                  className="group bg-black/50 border border-white/5 hover:border-orange-500/30 rounded-2xl p-3 flex flex-col justify-between transition-all duration-300 hover:shadow-lg hover:shadow-orange-500/5"
                                >
                                  <div>
                                    {/* Thumbnail */}
                                    <div className="relative w-full aspect-[4/3] rounded-xl overflow-hidden bg-neutral-950 border border-white/10 mb-2.5">
                                      <img
                                        src={prod.image_url}
                                        alt={prod.title}
                                        className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                                      />
                                      <div className="absolute top-2 right-2 px-2 py-0.5 bg-emerald-950/90 border border-emerald-500/30 text-[10px] font-bold text-emerald-400 rounded-full flex items-center gap-1 backdrop-blur-md">
                                        <CheckCircle2 className="w-2.5 h-2.5" />
                                        {matchPct}% Match
                                      </div>
                                    </div>

                                    {/* Meta */}
                                    <span className="text-[10px] font-mono font-bold text-orange-400 uppercase tracking-wider">
                                      {prod.brand}
                                    </span>
                                    <h4 className="text-xs font-bold text-white line-clamp-1 mt-0.5">
                                      {prod.title}
                                    </h4>
                                    <p className="text-[10px] text-neutral-400 line-clamp-1 mt-0.5">
                                      {prod.silhouette_cut} • {prod.fabric_texture}
                                    </p>
                                  </div>

                                  <div className="flex items-center justify-between pt-2.5 border-t border-white/5 mt-2">
                                    <span className="text-xs font-bold text-white font-mono">
                                      ₹{prod.price.toLocaleString("en-IN")}
                                    </span>

                                    <div className="flex items-center gap-1.5">
                                      <button
                                        onClick={() => setActiveModalProduct(prod)}
                                        className="px-2 py-1 rounded-xl bg-white/[0.05] hover:bg-white/[0.1] text-neutral-300 border border-white/10 text-[10px] font-semibold flex items-center gap-1 transition-colors"
                                      >
                                        <Ruler className="w-3 h-3 text-amber-400" />
                                        Size
                                      </button>

                                      <a
                                        href={prod.product_url}
                                        target="_blank"
                                        rel="noreferrer"
                                        className="px-2.5 py-1 rounded-xl bg-gradient-to-r from-orange-500 to-amber-500 hover:opacity-90 text-black text-[10px] font-bold flex items-center gap-1 transition-all shadow-md"
                                      >
                                        <span>Buy</span>
                                        <ExternalLink className="w-2.5 h-2.5" />
                                      </a>
                                    </div>
                                  </div>
                                </div>
                              );
                            })
                          )}
                        </div>
                      </motion.div>
                    );
                  })}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </main>

      {/* Sizing Modal */}
      <AnimatePresence>
        {activeModalProduct && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 bg-black/80 backdrop-blur-md flex items-end sm:items-center justify-center p-0 sm:p-4"
          >
            <motion.div
              initial={{ y: "100%" }}
              animate={{ y: 0 }}
              exit={{ y: "100%" }}
              transition={{ type: "spring", damping: 25, stiffness: 300 }}
              className="bg-neutral-900 border border-white/10 w-full max-w-md rounded-t-3xl sm:rounded-3xl p-6 space-y-5 shadow-2xl"
            >
              <div className="flex items-center justify-between border-b border-white/10 pb-4">
                <div className="flex items-center gap-2.5">
                  <div className="w-8 h-8 rounded-xl bg-orange-500/10 border border-orange-500/20 flex items-center justify-center">
                    <Ruler className="w-4 h-4 text-orange-400" />
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-white">Size Translation Engine</h3>
                    <p className="text-[11px] text-neutral-400">
                      Measurement Mapping for {activeModalProduct.brand}
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => setActiveModalProduct(null)}
                  className="w-8 h-8 rounded-full bg-white/5 hover:bg-white/10 flex items-center justify-center text-neutral-400 hover:text-white transition-colors"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              {/* Target Item Pill */}
              <div className="bg-black/40 p-3.5 rounded-2xl border border-white/5 flex items-center gap-3.5">
                <img
                  src={activeModalProduct.image_url}
                  alt={activeModalProduct.title}
                  className="w-12 h-14 object-cover rounded-xl border border-white/10"
                />
                <div>
                  <p className="text-[9px] text-orange-400 uppercase font-bold font-mono">
                    {activeModalProduct.brand}
                  </p>
                  <p className="font-bold text-white text-xs line-clamp-1">
                    {activeModalProduct.title}
                  </p>
                  <p className="text-[10px] text-neutral-400">
                    Fit Silhouette: {activeModalProduct.silhouette_cut}
                  </p>
                </div>
              </div>

              {/* Brand & Size Selectors */}
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-[11px] text-neutral-400 font-medium block mb-1.5">
                    Brand you usually wear:
                  </label>
                  <select
                    value={refBrand}
                    onChange={(e) => setRefBrand(e.target.value)}
                    className="w-full bg-black/60 border border-white/10 rounded-xl px-3 py-2 text-xs text-white focus:outline-none focus:border-orange-500"
                  >
                    {Object.keys(REFERENCE_BRANDS).map((b) => (
                      <option key={b} value={b}>
                        {b}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="text-[11px] text-neutral-400 font-medium block mb-1.5">
                    Your usual size:
                  </label>
                  <select
                    value={refSize}
                    onChange={(e) => setRefSize(e.target.value)}
                    className="w-full bg-black/60 border border-white/10 rounded-xl px-3 py-2 text-xs text-white focus:outline-none focus:border-orange-500"
                  >
                    {["S", "M", "L", "XL"].map((s) => (
                      <option key={s} value={s}>
                        Size {s}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Translation Card */}
              {sizeResult && (
                <div className="bg-gradient-to-br from-orange-950/60 via-black to-black border border-orange-500/40 rounded-2xl p-4 space-y-2 shadow-inner">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-neutral-300">
                      Recommended in {activeModalProduct.brand}:
                    </span>
                    <span className="text-base font-black text-amber-400 px-3 py-1 bg-amber-500/10 border border-amber-500/40 rounded-xl font-mono">
                      Size {sizeResult.recommendedSize}
                    </span>
                  </div>
                  <p className="text-xs text-neutral-300 leading-relaxed pt-2 border-t border-white/5">
                    {sizeResult.note}
                  </p>
                </div>
              )}

              <button
                onClick={() => setActiveModalProduct(null)}
                className="w-full py-3 bg-white hover:bg-neutral-200 text-black font-bold rounded-2xl text-xs transition-colors shadow-lg"
              >
                Apply & Close
              </button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}