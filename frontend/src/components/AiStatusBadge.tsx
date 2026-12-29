import type { AIAnalysis } from "../types/analysis";

interface AiStatusBadgeProps {
  aiAnalysis: AIAnalysis;
}

export function AiStatusBadge({ aiAnalysis }: AiStatusBadgeProps) {
  if (aiAnalysis.available) {
    return (
      <div className="ai-badge ai-badge--online" role="status">
        <span className="ai-dot ai-dot--online" aria-hidden="true" />
        <span>
          IA local ativa ({aiAnalysis.model ?? "Ollama"}) — análise contextual incluída
        </span>
      </div>
    );
  }

  return (
    <div className="ai-badge ai-badge--offline" role="status">
      <span className="ai-dot ai-dot--offline" aria-hidden="true" />
      <span>
        {aiAnalysis.unavailable_reason ??
          "IA local indisponível no momento. Resultado gerado pelo motor de regras."}
      </span>
    </div>
  );
}
