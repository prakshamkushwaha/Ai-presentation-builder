import { motion } from "framer-motion";
import { ChevronUp, ChevronDown, X, Plus } from "lucide-react";
import type { Slide } from "../types";
import { SlideCanvas } from "../layouts/SlideCanvas";

interface SidebarProps {
  slides: Slide[];
  selected: number;
  onSelect: (i: number) => void;
  onMove: (i: number, dir: 1 | -1) => void;
  onDelete: (i: number) => void;
  onAdd: () => void;
}

export function Sidebar({ slides, selected, onSelect, onMove, onDelete, onAdd }: SidebarProps) {
  return (
    <div className="sidebar">
      {slides.map((s, i) => (
        <motion.div
          key={i}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: i * 0.03 }}
        >
          <div className={"thumb-wrap" + (i === selected ? " active" : "")} onClick={() => onSelect(i)}>
            <span className="thumb-label">{String(i + 1).padStart(2, "0")}</span>
            <div className="thumb-scale">
              <SlideCanvas slide={s} index={i} total={slides.length} editable={false} onUpdate={() => {}} />
            </div>
          </div>
          <div className="thumb-actions">
            <button onClick={() => onMove(i, -1)} disabled={i === 0}>
              <ChevronUp size={13} />
            </button>
            <button onClick={() => onMove(i, 1)} disabled={i === slides.length - 1}>
              <ChevronDown size={13} />
            </button>
            <button onClick={() => onDelete(i)}>
              <X size={13} />
            </button>
          </div>
        </motion.div>
      ))}
      <button className="add-slide-btn" onClick={onAdd}>
        <Plus size={13} /> Add slide
      </button>
    </div>
  );
}
