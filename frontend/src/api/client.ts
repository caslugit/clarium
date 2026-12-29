import type {
  AnalyzeResponse,
  ChannelType,
  FeedbackRating,
  FeedbackResponse,
  HealthResponse,
} from "../types/analysis";

const API_BASE = "/api/v1";

export async function fetchHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE}/health`);
  if (!response.ok) {
    throw new Error("Não foi possível verificar o status do servidor.");
  }
  return response.json() as Promise<HealthResponse>;
}

export async function analyzeContent(
  content: string,
  channel: ChannelType
): Promise<AnalyzeResponse> {
  const response = await fetch(`${API_BASE}/analyze`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ content, channel }),
  });

  if (!response.ok) {
    let message = "Não foi possível concluir a análise.";
    try {
      const errData = (await response.json()) as { detail?: string };
      if (errData.detail) {
        message = errData.detail;
      }
    } catch {
      // Ignora erro de parse caso a resposta não seja JSON
    }
    throw new Error(message);
  }

  return response.json() as Promise<AnalyzeResponse>;
}

export async function submitFeedback(
  analysisId: string,
  rating: FeedbackRating,
  comment?: string
): Promise<FeedbackResponse> {
  const response = await fetch(`${API_BASE}/feedback`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      analysis_id: analysisId,
      rating,
      comment: comment?.trim() || undefined,
    }),
  });

  if (!response.ok) {
    throw new Error("Não foi possível enviar seu feedback.");
  }

  return response.json() as Promise<FeedbackResponse>;
}
