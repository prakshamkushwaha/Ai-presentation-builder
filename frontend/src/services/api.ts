import type { Deck, GenerateResponse, Slide } from "../types";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:5000";

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || body.error || `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

/** Full pipeline: outline -> slide content -> charts -> images -> pptx -> pdf -> links. */
export async function generateDeck(topic: string, tone: string, numSlides: number) {
  const res = await fetch(`${API_BASE}/api/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ topic, tone, numSlides }),
  });
  const data = await handle<GenerateResponse>(res);
  return {
    deck: data.deck,
    pptxUrl: `${API_BASE}${data.pptxUrl}`,
    pdfUrl: `${API_BASE}${data.pdfUrl}`,
  };
}

export async function regenerateSlide(
  topic: string,
  tone: string,
  slides: Slide[],
  index: number
) {
  const res = await fetch(`${API_BASE}/api/regenerate-slide`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ topic, tone, slides, index }),
  });
  return handle<Slide>(res);
}

export async function exportPptx(deck: Deck) {
  const res = await fetch(`${API_BASE}/api/export/pptx`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(deck),
  });
  const data = await handle<{ pptxUrl: string }>(res);
  return `${API_BASE}${data.pptxUrl}`;
}

export async function exportPdf(deck: Deck) {
  const res = await fetch(`${API_BASE}/api/export/pdf`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(deck),
  });
  const data = await handle<{ pdfUrl: string }>(res);
  return `${API_BASE}${data.pdfUrl}`;
}
