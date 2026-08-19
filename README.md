# OneSearch — Vision AI & Multimodal D2C Fashion Search Engine

A mobile-first visual search platform that takes any outfit screenshot (Instagram / Pinterest), deconstructs garments into structured attributes using Gemini Vision AI, and performs vector similarity search across D2C fashion brand inventories using Multimodal CLIP & Qdrant.

## Architecture
- **Frontend:** Next.js (React 19), Tailwind CSS, Framer Motion
- **Backend:** FastAPI (Python)
- **Vision Model:** Google Gemini Flash (Structured JSON Outputs)
- **Embedding Model:** Multimodal CLIP (`clip-ViT-B-32`)
- **Vector Database:** Qdrant
