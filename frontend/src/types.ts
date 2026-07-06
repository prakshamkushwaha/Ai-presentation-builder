export type SlideLayout =
  | "title"
  | "bullets"
  | "twoColumn"
  | "quote"
  | "section"
  | "chart"
  | "image"
  | "closing";

export type ChartType = "bar" | "line" | "pie";

export interface Slide {
  layout: SlideLayout;
  title: string;
  subtitle?: string;
  bullets?: string[];
  leftHeading?: string;
  leftBullets?: string[];
  rightHeading?: string;
  rightBullets?: string[];
  quote?: string;
  attribution?: string;
  chartType?: ChartType;
  chartTitle?: string;
  categories?: string[];
  seriesName?: string;
  seriesValues?: number[];
  imagePrompt?: string;
  caption?: string;
}

export interface Deck {
  topic: string;
  tone: string;
  slides: Slide[];
}

export const TONE_OPTIONS = ["Professional", "Playful", "Bold & Minimal", "Academic"] as const;
export type Tone = (typeof TONE_OPTIONS)[number];

export interface GenerateResponse {
  deck: Deck;
  pptxUrl: string;
  pdfUrl: string;
}
