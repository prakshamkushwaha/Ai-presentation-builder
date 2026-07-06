import type { Slide } from "../types";
import { EditableText } from "../components/EditableText";

interface SlideCanvasProps {
  slide: Slide;
  index: number;
  total: number;
  editable: boolean;
  onUpdate: (index: number, field: keyof Slide, value: unknown) => void;
}

export function SlideCanvas({ slide, index, total, editable, onUpdate }: SlideCanvasProps) {
  const set = (field: keyof Slide) => (val: string) => onUpdate(index, field, val);

  const setBullet = (i: number) => (val: string) =>
    onUpdate(
      index,
      "bullets",
      (slide.bullets || []).map((b, bi) => (bi === i ? val : b))
    );

  const setSideBullet = (side: "leftBullets" | "rightBullets", i: number) => (val: string) =>
    onUpdate(
      index,
      side,
      (slide[side] || []).map((b, bi) => (bi === i ? val : b))
    );

  return (
    <div className="slide-canvas">
      <div className="bg-noise" />

      {slide.layout === "title" && (
        <div className="slide-inner slide-title-layout">
          <div className="eyebrow">PRESENTATION</div>
          <EditableText tag="div" className="big-title" value={slide.title} editable={editable} onCommit={set("title")} />
          {slide.subtitle && (
            <EditableText tag="div" className="subtitle" value={slide.subtitle} editable={editable} onCommit={set("subtitle")} />
          )}
          <div className="footer-label">
            {String(index + 1).padStart(2, "0")} / {String(total).padStart(2, "0")}
          </div>
        </div>
      )}

      {slide.layout === "section" && (
        <div className="slide-inner slide-section-layout">
          <div className="ghost-number">{String(index + 1).padStart(2, "0")}</div>
          <EditableText tag="div" className="section-title" value={slide.title} editable={editable} onCommit={set("title")} />
          <div className="accent-rule" />
        </div>
      )}

      {slide.layout === "bullets" && (
        <div className="slide-inner">
          <div className="eyebrow">{String(index + 1).padStart(2, "0")}</div>
          <EditableText tag="div" className="slide-title-txt" value={slide.title} editable={editable} onCommit={set("title")} />
          <ul className="bullet-list">
            {(slide.bullets || []).map((b, i) => (
              <li key={i}>
                <span className="bullet-index">{String(i + 1).padStart(2, "0")}</span>
                <EditableText tag="span" className="bullet-text" value={b} editable={editable} onCommit={setBullet(i)} />
              </li>
            ))}
          </ul>
        </div>
      )}

      {slide.layout === "twoColumn" && (
        <div className="slide-inner">
          <div className="eyebrow">{String(index + 1).padStart(2, "0")}</div>
          <EditableText tag="div" className="slide-title-txt" value={slide.title} editable={editable} onCommit={set("title")} />
          <div className="two-col">
            <div className="col">
              <EditableText tag="div" className="col-heading" value={slide.leftHeading || ""} editable={editable} onCommit={set("leftHeading")} />
              <ul className="bullet-list plain">
                {(slide.leftBullets || []).map((b, i) => (
                  <li key={i}>
                    <EditableText tag="span" className="bullet-text" value={b} editable={editable} onCommit={setSideBullet("leftBullets", i)} />
                  </li>
                ))}
              </ul>
            </div>
            <div className="col-divider" />
            <div className="col">
              <EditableText tag="div" className="col-heading" value={slide.rightHeading || ""} editable={editable} onCommit={set("rightHeading")} />
              <ul className="bullet-list plain">
                {(slide.rightBullets || []).map((b, i) => (
                  <li key={i}>
                    <EditableText tag="span" className="bullet-text" value={b} editable={editable} onCommit={setSideBullet("rightBullets", i)} />
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {slide.layout === "quote" && (
        <div className="slide-inner slide-quote-layout">
          <EditableText
            tag="div"
            className="quote-text"
            value={editable ? slide.quote || "" : `"${slide.quote || ""}"`}
            editable={editable}
            onCommit={set("quote")}
          />
          <div className="rule-short" />
          <EditableText
            tag="div"
            className="attribution"
            value={editable ? slide.attribution || "" : `— ${slide.attribution || ""}`}
            editable={editable}
            onCommit={set("attribution")}
          />
        </div>
      )}

      {slide.layout === "chart" && (
        <div className="slide-inner">
          <div className="eyebrow">{String(index + 1).padStart(2, "0")}</div>
          <EditableText tag="div" className="slide-title-txt" value={slide.title} editable={editable} onCommit={set("title")} />
          <div className="chart-placeholder">
            <span className="chart-placeholder-label">
              {(slide.chartType || "bar").toUpperCase()} CHART — {slide.seriesName || "series"}
            </span>
            <span className="chart-placeholder-note">Rendered in the exported PPTX / PDF</span>
          </div>
        </div>
      )}

      {slide.layout === "image" && (
        <div className="slide-inner">
          <div className="eyebrow">{String(index + 1).padStart(2, "0")}</div>
          <EditableText tag="div" className="slide-title-txt" value={slide.title} editable={editable} onCommit={set("title")} />
          <div className="image-placeholder">
            <span className="image-placeholder-label">IMAGE</span>
            <EditableText
              tag="span"
              className="image-placeholder-prompt"
              value={slide.imagePrompt || ""}
              editable={editable}
              onCommit={set("imagePrompt")}
            />
          </div>
        </div>
      )}

      {slide.layout === "closing" && (
        <div className="slide-inner slide-title-layout">
          <div className="eyebrow">THANK YOU</div>
          <EditableText tag="div" className="big-title" value={slide.title} editable={editable} onCommit={set("title")} />
          {slide.bullets && slide.bullets.length > 0 && (
            <ul className="bullet-list closing-list">
              {slide.bullets.map((b, i) => (
                <li key={i}>
                  <span className="bullet-index">{String(i + 1).padStart(2, "0")}</span>
                  <EditableText tag="span" className="bullet-text" value={b} editable={editable} onCommit={setBullet(i)} />
                </li>
              ))}
            </ul>
          )}
          <div className="footer-label">DRAFT — END</div>
        </div>
      )}
    </div>
  );
}
