import { AnimatePresence, motion } from "framer-motion";
import { useDeck } from "../hooks/useDeck";
import { Toolbar } from "../components/Toolbar";
import { Sidebar } from "../components/Sidebar";
import { StageToolbar } from "../components/StageToolbar";
import { SlideCanvas } from "../layouts/SlideCanvas";

export function BuilderPage() {
  const {
    topic,
    setTopic,
    tone,
    setTone,
    numSlides,
    setNumSlides,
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
  } = useDeck();

  return (
    <div className="draft-app">
      <div className="app-header">
        <div className="app-title">
          Praksham<span>.</span> AI PRESENTATION BUILDER
        </div>
        <div className="app-tag">Content that you like will be generated</div>
      </div>

      <Toolbar
        topic={topic}
        setTopic={setTopic}
        numSlides={numSlides}
        setNumSlides={setNumSlides}
        tone={tone}
        setTone={setTone}
        isGenerating={isGenerating}
        hasDeck={hasDeck}
        onGenerate={handleGenerate}
      />

      {error && <div className="error-banner">{error}</div>}

      {!hasDeck && !isGenerating && (
        <div className="empty-state">Enter a topic above and hit Generate Deck — slides will appear here.</div>
      )}

      {(hasDeck || isGenerating) && (
        <div className="workspace">
          {hasDeck && (
            <Sidebar
              slides={slides}
              selected={selected}
              onSelect={setSelected}
              onMove={moveSlide}
              onDelete={deleteSlide}
              onAdd={addSlide}
            />
          )}

          <div className="stage-col">
            {hasDeck && (
              <StageToolbar
                slide={slides[selected]}
                selected={selected}
                total={slides.length}
                editMode={editMode}
                setEditMode={setEditMode}
                loadingSlideIdx={loadingSlideIdx}
                onRegenerateSlide={handleRegenerateSlide}
                isExporting={isExporting}
                onExport={handleExport}
                pptxUrl={pptxUrl}
                pdfUrl={pdfUrl}
              />
            )}
            <div className={"stage-frame" + (isGenerating ? " drafting" : "")}>
              <AnimatePresence mode="wait">
                {hasDeck && (
                  <motion.div
                    key={selected}
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    transition={{ duration: 0.25 }}
                    style={{ position: "absolute", inset: 0 }}
                  >
                    <SlideCanvas
                      slide={slides[selected]}
                      index={selected}
                      total={slides.length}
                      editable={editMode}
                      onUpdate={updateSlideField}
                    />
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
