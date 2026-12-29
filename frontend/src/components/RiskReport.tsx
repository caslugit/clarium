import type { AnalyzeResponse, RiskLevel } from "../types/analysis";
import { AiStatusBadge } from "./AiStatusBadge";
import { FeedbackBox } from "./FeedbackBox";

interface RiskReportProps {
  report: AnalyzeResponse;
}

const RISK_META: Record<
  RiskLevel,
  { label: string; summary: string; className: string }
> = {
  baixo: {
    label: "Risco Baixo",
    summary: "Poucos ou nenhum sinal automático encontrado. Ainda assim, mantenha cautela.",
    className: "risk--low",
  },
  moderado: {
    label: "Risco Moderado",
    summary: "Há indícios que merecem atenção antes de clicar ou responder.",
    className: "risk--moderate",
  },
  alto: {
    label: "Risco Alto",
    summary: "Vários sinais típicos de golpe ou engenharia social foram identificados.",
    className: "risk--high",
  },
  critico: {
    label: "Risco Crítico",
    summary: "Forte combinação de indícios de fraude. Evite interagir com este conteúdo.",
    className: "risk--critical",
  },
};

export function RiskReport({ report }: RiskReportProps) {
  const meta = RISK_META[report.risk_level] ?? RISK_META.moderado;

  return (
    <section className="card report-card" aria-live="polite">
      <div className={`risk-banner ${meta.className}`}>
        <div>
          <span className="risk-kicker">Resultado da Análise</span>
          <h2 className="risk-title">{meta.label}</h2>
          <p className="risk-subtitle">{meta.summary}</p>
        </div>
        <div className="score-box" aria-label={`Pontuação de indícios: ${report.score} de 100`}>
          <span className="score-number">{report.score}</span>
          <span className="score-max">/ 100</span>
        </div>
      </div>

      <AiStatusBadge aiAnalysis={report.ai_analysis} />

      {report.ai_analysis.available && report.ai_analysis.summary && (
        <div className="report-section ai-section">
          <h3>Explicação em linguagem simples (IA local)</h3>
          <p>{report.ai_analysis.summary}</p>

          {report.ai_analysis.manipulation_tactics.length > 0 && (
            <>
              <h4>Possíveis táticas de manipulação</h4>
              <ul className="clean-list">
                {report.ai_analysis.manipulation_tactics.map((tactic, idx) => (
                  <li key={idx}>{tactic}</li>
                ))}
              </ul>
            </>
          )}
        </div>
      )}

      <div className="report-section">
        <h3>Indícios encontrados ({report.evidences.length})</h3>
        {report.evidences.length === 0 ? (
          <p className="muted-text">
            Nenhum padrão suspeito conhecido foi detectado pelas regras automáticas.
          </p>
        ) : (
          <ul className="evidence-list">
            {report.evidences.map((ev) => (
              <li key={ev.code} className="evidence-item">
                <div className="evidence-header">
                  <strong>{ev.title}</strong>
                  <span className="evidence-weight">+{ev.weight} pts</span>
                </div>
                <p>{ev.description}</p>
                {ev.sample && (
                  <div className="evidence-sample">
                    Trecho observado: <code>{ev.sample}</code>
                  </div>
                )}
              </li>
            ))}
          </ul>
        )}
      </div>

      {report.extracted_urls.length > 0 && (
        <div className="report-section">
          <h3>Links identificados (exibidos como texto seguro)</h3>
          <ul className="clean-list">
            {report.extracted_urls.map((url, idx) => (
              <li key={idx}>
                <code className="safe-url">{url}</code>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="report-section recommendations-box">
        <h3>O que fazer para se proteger</h3>
        <ul className="clean-list">
          {report.recommendations.map((rec, idx) => (
            <li key={idx}>{rec}</li>
          ))}
          {report.ai_analysis.available &&
            report.ai_analysis.guidance.map((g, idx) => <li key={`ai-${idx}`}>{g}</li>)}
        </ul>
      </div>

      <div className="report-section limitations-box">
        <h3>Limitações importantes</h3>
        <ul className="clean-list">
          {report.limitations.map((lim, idx) => (
            <li key={idx}>{lim}</li>
          ))}
        </ul>
      </div>

      <FeedbackBox analysisId={report.analysis_id} />
    </section>
  );
}
