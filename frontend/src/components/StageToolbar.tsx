import { Pencil, Check, RefreshCw, Download } from "lucide-react";
import type { Slide } from "../types";

interface StageToolbarProps {
  slide: Slide;
  selected: number;
  total: number;
  editMode: boolean;
  setEditMode: (v: boolean) => void;
  loadingSlideIdx: number | null;
  onRegenerateSlide: (i: number) => void;
  isExporting: "pptx" | "pdf" | null;
  onExport: (format: "pptx" | "pdf") => void;
  pptxUrl: string | null;
  pdfUrl: string | null;
}

export function StageToolbar({
  slide,
  selected,
  total,
  editMode,
  setEditMode,
  loadingSlideIdx,
  onRegenerateSlide,
  isExporting,
  onExport,
  pptxUrl,
  pdfUrl,
}: StageToolbarProps) {
  return (
    <div className="stage-toolbar">
      <span className="slide-meta">
        Slide {String(selected + 1).padStart(2, "0")} / {String(total).padStart(2, "0")} · {slide.layout}
      </span>
      <div className="actions">
        <button className={editMode ? "on" : ""} onClick={() => setEditMode(!editMode)}>
          {editMode ? <Check size={13} /> : <Pencil size={13} />}
          {editMode ? "Done editing" : "Edit text"}
        </button>
        <button onClick={() => onRegenerateSlide(selected)} disabled={loadingSlideIdx !== null}>
          <RefreshCw size={13} className={loadingSlideIdx === selected ? "animate-spin" : ""} />
          {loadingSlideIdx === selected ? "Redrawing…" : "Regenerate slide"}
        </button>
        <button onClick={() => onExport("pptx")} disabled={isExporting !== null}>
          <Download size={13} />
          {isExporting === "pptx" ? "Building…" : pptxUrl ? "Download .pptx" : "Export .pptx"}
        </button>
        <button onClick={() => onExport("pdf")} disabled={isExporting !== null}>
          <Download size={13} />
          {isExporting === "pdf" ? "Building…" : pdfUrl ? "Download .pdf" : "Export .pdf"}
        </button>
      </div>
    </div>
  );
}
