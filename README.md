# AI Presentation Builder

Type a topic, pick a tone and slide count, and get a full deck: AI-written
content laid out with fixed, designed slide templates, exported to both
`.pptx` and `.pdf`.

## How it works

```
User Prompt
    │
    ▼
Frontend (React + Vite + TS)
    │
    ▼
FastAPI Backend
    │
    ▼
AI generates outline            (ai.generate_outline)
    │
    ▼
Generate slide content          (ai.generate_slide_content, per slide)
    │
    ▼
Generate charts                 (chart_generator.py, matplotlib)
    │
    ▼
Generate images                 (image_generator.py, placeholder art)
    │
    ▼
Build PPT                       (ppt_generator.py, python-pptx)
    │
    ▼
Build PDF                       (pdf_generator.py, reportlab)
    │
    ▼
Return download links
```

The AI only ever writes structured JSON content — titles, bullets, chart
data, image prompts. It never makes design decisions. All visual design
(the "blueprint / drafting board" identity: corner registration ticks,
mono annotations, serif titles) lives in the fixed template code, so
every deck looks consistent regardless of topic.

## Project layout

```
ai-presentation-builder/
│
├── frontend/            React + Vite + TypeScript editor
│   └── src/
│       ├── components/  Toolbar, Sidebar, StageToolbar, EditableText
│       ├── pages/       BuilderPage (composes everything)
│       ├── hooks/       useDeck — all app state + API orchestration
│       ├── services/    api.ts — fetch wrapper around the backend
│       ├── layouts/     SlideCanvas — renders each slide layout
│       └── assets/      styles.css
│
├── backend/             FastAPI app
│   ├── app.py           App entrypoint, CORS, static file serving
│   ├── routes.py        /api/generate, /api/regenerate-slide, /api/export/*
│   ├── ai.py            Calls to the Anthropic API (outline + content)
│   ├── pipeline.py       Orchestrates the full generate → export flow
│   ├── ppt_generator.py PPTX export (python-pptx)
│   ├── pdf_generator.py PDF export (reportlab)
│   ├── chart_generator.py  Chart rendering (matplotlib)
│   ├── image_generator.py  Image slide art (placeholder — see below)
│   └── models.py         Deck / Slide data shapes
│
├── uploads/              (reserved for future file-upload features)
├── outputs/              Generated .pptx / .pdf / chart / image files land here
└── README.md
```

## Setup

### Backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate   # optional but recommended
pip install -r requirements.txt
cp .env.example .env
# edit .env and set ANTHROPIC_API_KEY
python app.py
```

The API runs at `http://localhost:5000`. Generated files are served at
`http://localhost:5000/outputs/<filename>`.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

The app runs at `http://localhost:5173`.

## API reference

| Method | Path                   | Purpose                                                              |
|--------|------------------------|-----------------------------------------------------------------------|
| POST   | `/api/generate`        | Full pipeline: outline → content → charts → images → pptx → pdf → links |
| POST   | `/api/regenerate-slide`| Rewrite a single slide's content, keeping its layout                 |
| POST   | `/api/export/pptx`     | Rebuild the `.pptx` from an edited deck                               |
| POST   | `/api/export/pdf`      | Rebuild the `.pdf` from an edited deck                                |
| GET    | `/api/health`          | Health check                                                          |

## Notes / next steps

- **Image generation is a placeholder.** `image_generator.py` currently draws
  a gradient card with the image prompt as a caption, so the pipeline works
  end to end with zero extra setup. Swap in a real image API (OpenAI,
  Stability, Google) by replacing the body of `generate_image()` — the
  function signature (`prompt, output_dir` → file path) is designed to drop
  in a real provider without touching the exporters.
- **Charts** use real data returned by the AI (or illustrative numbers if the
  topic has no real data to draw on). In `.pptx` these become native,
  editable PowerPoint charts; in `.pdf` they're rendered as images.
- **Editing**: toggling "Edit Text" makes the current slide's fields directly
  editable in the browser; edits invalidate the last export so re-exporting
  always reflects the latest content.
- Fonts used in the exported files (Cambria/Calibri/Consolas) are chosen from
  PowerPoint's safe font list so they render identically on the user's own
  machine, even though the in-browser editor uses different display fonts
  (Fraunces/Inter/IBM Plex Mono).
