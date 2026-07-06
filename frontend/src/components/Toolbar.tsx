import { Sparkles } from "lucide-react";
import { TONE_OPTIONS } from "../types";

interface ToolbarProps {
  topic: string;
  setTopic: (v: string) => void;
  numSlides: number;
  setNumSlides: (v: number) => void;
  tone: string;
  setTone: (v: string) => void;
  isGenerating: boolean;
  hasDeck: boolean;
  onGenerate: () => void;
}

export function Toolbar({
  topic,
  setTopic,
  numSlides,
  setNumSlides,
  tone,
  setTone,
  isGenerating,
  hasDeck,
  onGenerate,
}: ToolbarProps) {
  return (
    <div className="toolbar">
      <input
        type="text"
        placeholder="What's the presentation about?"
        value={topic}
        onChange={(e) => setTopic(e.target.value)}
        disabled={isGenerating}
      />
      <select value={numSlides} onChange={(e) => setNumSlides(Number(e.target.value))} disabled={isGenerating}>
        {[4, 5, 6, 7, 8, 9, 10].map((n) => (
          <option key={n} value={n}>
            {n} slides
          </option>
        ))}
      </select>
      <select value={tone} onChange={(e) => setTone(e.target.value)} disabled={isGenerating}>
        {TONE_OPTIONS.map((t) => (
          <option key={t} value={t}>
            {t}
          </option>
        ))}
      </select>
      <button className="gen-btn" onClick={onGenerate} disabled={isGenerating}>
        <Sparkles size={14} />
        {isGenerating ? "Drafting…" : hasDeck ? "Regenerate deck" : "Generate deck"}
      </button>
    </div>
  );
}
