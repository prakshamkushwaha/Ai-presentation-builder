import { useState } from "react";
import type { Deck, Slide } from "../types";
import { exportPdf, exportPptx, generateDeck, regenerateSlide } from "../services/api";

function blankSlide(): Slide {
  return { layout: "bullets", title: "New slide", bullets: ["Click to edit"] };
}

export function useDeck() {
  const [topic, setTopic] = useState("Launching a campus tech club");
  const [tone, setTone] = useState("Professional");
  const [numSlides, setNumSlides] = useState(6);

  const [deck, setDeck] = useState<Deck | null>(null);
  const [selected, setSelected] = useState(0);
  const [editMode, setEditMode] = useState(false);

  const [isGenerating, setIsGenerating] = useState(false);
  const [loadingSlideIdx, setLoadingSlideIdx] = useState<number | null>(null);
  const [isExporting, setIsExporting] = useState<"pptx" | "pdf" | null>(null);
  const [error, setError] = useState("");

  const [pptxUrl, setPptxUrl] = useState<string | null>(null);
  const [pdfUrl, setPdfUrl] = useState<string | null>(null);

  const slides = deck?.slides ?? [];
  const hasDeck = slides.length > 0;

  async function handleGenerate() {
    if (!topic.trim() || isGenerating) return;
    setIsGenerating(true);
    setError("");
    try {
      const result = await generateDeck(topic, tone, numSlides);
      setDeck(result.deck);
      setPptxUrl(result.pptxUrl);
      setPdfUrl(result.pdfUrl);
      setSelected(0);
    } catch (e) {
      setError(`Draft failed — ${(e as Error).message}. Try again.`);
    } finally {
      setIsGenerating(false);
    }
  }

  async function handleRegenerateSlide(index: number) {
    if (!deck || loadingSlideIdx !== null) return;
    setLoadingSlideIdx(index);
    setError("");
    try {
      const updated = await regenerateSlide(topic, tone, deck.slides, index);
      setDeck((prev) => {
        if (!prev) return prev;
        const nextSlides = prev.slides.map((s, i) =>
          i === index ? { ...s, ...updated, layout: s.layout } : s
        );
        return { ...prev, slides: nextSlides };
      });
      // Regenerating invalidates the previously exported files for this deck.
      setPptxUrl(null);
      setPdfUrl(null);
    } catch (e) {
      setError(`Couldn't redraw that slide — ${(e as Error).message}`);
    } finally {
      setLoadingSlideIdx(null);
    }
  }

  function updateSlideField(index: number, field: keyof Slide, value: unknown) {
    setDeck((prev) => {
      if (!prev) return prev;
      const nextSlides = prev.slides.map((s, i) =>
        i === index ? { ...s, [field]: value } : s
      );
      return { ...prev, slides: nextSlides };
    });
    setPptxUrl(null);
    setPdfUrl(null);
  }

  function addSlide() {
    setDeck((prev) => {
      if (!prev) return prev;
      const next = [...prev.slides];
      next.splice(selected + 1, 0, blankSlide());
      return { ...prev, slides: next };
    });
    setSelected((s) => s + 1);
    setPptxUrl(null);
    setPdfUrl(null);
  }

  function deleteSlide(index: number) {
    setDeck((prev) => {
      if (!prev) return prev;
      return { ...prev, slides: prev.slides.filter((_, i) => i !== index) };
    });
    setSelected((s) => Math.max(0, Math.min(s, slides.length - 2)));
    setPptxUrl(null);
    setPdfUrl(null);
  }

  function moveSlide(index: number, dir: 1 | -1) {
    setDeck((prev) => {
      if (!prev) return prev;
      const next = [...prev.slides];
      const target = index + dir;
      if (target < 0 || target >= next.length) return prev;
      [next[index], next[target]] = [next[target], next[index]];
      return { ...prev, slides: next };
    });
    setSelected((s) => (s === index ? s + dir : s === index + dir ? s - dir : s));
    setPptxUrl(null);
    setPdfUrl(null);
  }

  async function handleExport(format: "pptx" | "pdf") {
    if (!deck || isExporting) return;
    setIsExporting(format);
    setError("");
    try {
      const url = format === "pptx" ? await exportPptx(deck) : await exportPdf(deck);
      if (format === "pptx") setPptxUrl(url);
      else setPdfUrl(url);
      window.open(url, "_blank");
    } catch (e) {
      setError(`Export failed — ${(e as Error).message}`);
    } finally {
      setIsExporting(null);
    }
  }

  return {
    topic,
    setTopic,
    tone,
    setTone,
    numSlides,
    setNumSlides,
    deck,
    slides,
    hasDeck,
    selected,
    setSelected,
    editMode,
    setEditMode,
    isGenerating,
    loadingSlideIdx,
    isExporting,
    error,
    pptxUrl,
    pdfUrl,
    handleGenerate,
    handleRegenerateSlide,
    updateSlideField,
    addSlide,
    deleteSlide,
    moveSlide,
    handleExport,
  };
}
