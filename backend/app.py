import os

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from routes import router

OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "../outputs")
UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "../uploads")
FRONTEND_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173").split(",")
    if origin.strip()
]

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(title="AI Presentation Builder API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Generated .pptx / .pdf / chart / image files are served directly from here,
# so the frontend can just link to the URLs returned by /api/generate.
app.mount("/outputs", StaticFiles(directory=OUTPUT_DIR), name="outputs")

app.include_router(router, prefix="/api")


@app.get("/")
def root():
    return {"service": "ai-presentation-builder", "status": "running"}


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", os.environ.get("FLASK_PORT", 5000)))
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=False)
