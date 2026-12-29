import { useEffect, useState } from "react";
import { analyzeContent, fetchHealth } from "./api/client";
import { AnalysisForm } from "./components/AnalysisForm";
import { RiskReport } from "./components/RiskReport";
import type { AnalyzeResponse, ChannelType, HealthResponse } from "./types/analysis";

export function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [report, setReport] = useState<AnalyzeResponse | null>(null);

  useEffect(() => {
    fetchHealth()
      .then(setHealth)
      .catch(() => setHealth(null));
  }, []);

  async function handleAnalyze(content: string, channel: ChannelType) {
    setLoading(true);
    setError(null);
    try {
      const result = await analyzeContent(content, channel);
      setReport(result);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Ocorreu um erro inesperado ao analisar o conteúdo."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page-shell">
      <header className="site-header">
        <div className="header-inner">
          <div>
            <span className="brand-tag"><svg viewBox="0 0 32 36" aria-hidden="true"><path d="M16 2 29 7v10c0 8-6 13-13 17C9 30 3 25 3 17V7Z" fill="none" stroke="currentColor" strokeWidth="2.5"/><path d="m9 18 5 5 9-11" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/></svg> Clarium <small>· Segurança digital</small></span>
            <h1>Verificador de Golpes e Links Suspeitos</h1>
            <p className="header-desc">
              Cole uma mensagem de WhatsApp, SMS, e-mail ou um link antes de clicar.
              Explicamos os sinais de risco em linguagem simples e sem abrir páginas externas.
            </p>
          </div>
            <div className="header-status">
              <span className="status-chip">
                <span className={`status-dot ${health ? "" : "status-dot--offline"}`} />
                {health ? (health.ai_available ? "IA local online" : "Regras locais ativas") : "API indisponível"}
              </span>
            </div>
        </div>
      </header>

      <main className="main-content">
        <AnalysisForm loading={loading} onSubmit={handleAnalyze} />

        {error && (
          <div className="alert-error" role="alert">
            <strong>Não foi possível analisar:</strong> {error}
          </div>
        )}

        {report && <RiskReport report={report} />}
      </main>

      <footer className="site-footer">
        <p>
          Processamento local e privado • Os resultados indicam sinais de risco, não
          substituem a confirmação pelos canais oficiais da instituição.
        </p>
      </footer>
    </div>
  );
}

export default App;
