# Multimodal RAG Interior Design Recommendation Agent

A Streamlit app that redesigns a room from a single photo plus a
natural-language brief. It retrieves similar interior designs from a
Chroma vector knowledge base using **multimodal RAG** (image + text
embeddings), then asks an LLM to turn that grounding into a
personalized, explainable, budget-aware recommendation.

## How it works

```
User (Streamlit UI)
  -> uploads room photo + text prompt
  -> image_processing.analyze_room()      [vision LLM: room type, furniture, layout...]
  -> embeddings.embed_image() / embed_text()
  -> retriever.hybrid_retrieve()          [queries both Chroma collections, fuses results]
  -> vector_store (ChromaDB)              [design_images + design_text collections]
  -> recommendation_agent.RecommendationAgent.generate()  [LangChain + LLM -> JSON]
  -> Streamlit dashboard (style, palette, furniture, lighting, budget, reasons)
```

`rag_pipeline.py` wires these stages together as
`InteriorDesignRAGPipeline.run(image, prompt, filters)`.

## Project structure

```
Interior-Design-Agent/
├── app.py                     # Streamlit UI
├── config.py                  # env/config management
├── requirements.txt
├── rag_pipeline.py             # end-to-end orchestration
├── retriever.py                # hybrid multimodal retrieval
├── recommendation_agent.py     # LangChain LLM recommendation chain
├── prompt_templates.py         # vision + recommendation prompts
├── image_processing.py         # image loading, colors, vision analysis
├── embeddings.py                # OpenCLIP + Sentence-Transformers
├── vector_store.py             # ChromaDB collections + index builder
├── utils.py                    # logging, metadata loading, JSON parsing
├── data/
│   ├── images/                 # add your own room photos here (see its README)
│   └── metadata.csv            # sample 16-record knowledge base
├── chroma_db/                  # generated vector index (git-ignored)
├── assets/                     # logos/screenshots, optional
├── notebooks/
│   └── pipeline_test.ipynb     # manual stage-by-stage smoke test
├── .env.example
└── .gitignore
```

## Setup

### 1. Create and activate a virtual environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

The first run will download the CLIP and Sentence-Transformer model
weights, so it needs an internet connection even though inference
itself runs locally.

### 3. Configure your API key

```bash
cp .env.example .env
```

Open `.env` and set `OPENAI_API_KEY`. The vision analysis step and the
recommendation agent both call an OpenAI chat model (`gpt-4o-mini` by
default) — swap `LLM_MODEL` / `VISION_MODEL` in `.env` if you'd rather
point `ChatOpenAI` at a different OpenAI-compatible endpoint.

### 4. Add reference photos and build the index

The sample `data/metadata.csv` ships with 16 rows spanning living
rooms, bedrooms, kitchens, and offices across several styles, but no
bundled photos (see `data/images/README.md` for why). Add your own
images named to match the `image_path` column, then run:

```bash
python vector_store.py
```

This embeds every record with both OpenCLIP (image) and
Sentence-Transformers (text) and upserts them into two persistent
Chroma collections under `chroma_db/`. Re-run it any time you edit
`metadata.csv` or add photos. Rows without a matching photo are still
indexed on the text side, so the app works even before you've sourced
every image.

### 5. Run the app

```bash
streamlit run app.py
```

Upload a room photo, describe what you want, optionally set filters
(room type, style, max budget) in the sidebar, and generate a
recommendation. Results include the detected room analysis, the
synthesized recommendation with per-item reasoning, a JSON download,
and the retrieved reference designs it was grounded in.

### Optional: step through the pipeline in a notebook

`notebooks/pipeline_test.ipynb` runs image loading, room analysis,
retrieval, and recommendation generation as separate cells — useful
for debugging one stage at a time before touching the UI.

## Extending this project

- **Bigger knowledge base**: replace `data/metadata.csv` with a larger
  licensed interior-design dataset; the schema (`id, image_path,
  caption, room_type, style, color_palette, furniture, materials,
  lighting, budget`) is the only contract `vector_store.py` relies on.
- **Furniture shopping integration**: extend
  `recommendation_agent.py`'s output schema with shoppable line items,
  then add a cart/checkout view in `app.py`.
- **3D room visualization**: feed `room_analysis` + `recommendation`
  into an image-generation step to render a "redesigned" preview.
- **Swap the LLM**: `recommendation_agent.py` and `image_processing.py`
  both construct a single `ChatOpenAI` instance — point `LLM_MODEL` /
  `VISION_MODEL` at any OpenAI-compatible endpoint, or swap in a
  different LangChain chat model class if you move to Llama 3 or
  Mistral via a local server.
