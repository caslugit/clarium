export type ChannelType = "whatsapp" | "sms" | "email" | "url" | "message";

export type RiskLevel = "baixo" | "moderado" | "alto" | "critico";

export interface Evidence {
  code: string;
  category: string;
  title: string;
  description: string;
  weight: number;
  sample: string;
}

export interface AIAnalysis {
  available: boolean;
  provider?: string | null;
  model?: string | null;
  summary?: string | null;
  manipulation_tactics: string[];
  guidance: string[];
  unavailable_reason?: string | null;
}

export interface AnalyzeResponse {
  analysis_id: string;
  channel: ChannelType;
  risk_level: RiskLevel;
  score: number;
  rules_version: string;
  evidences: Evidence[];
  extracted_urls: string[];
  limitations: string[];
  recommendations: string[];
  ai_analysis: AIAnalysis;
}

export interface HealthResponse {
  status: string;
  rules_version: string;
  ai_available: boolean;
}

export type FeedbackRating = "helpful" | "false_positive" | "missed_threat";

export interface FeedbackResponse {
  status: string;
  feedback_id: number;
  message: string;
}
