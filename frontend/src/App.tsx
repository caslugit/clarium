import { useEffect, useRef, useState } from "react";
import { analyzeContent, fetchHealth } from "./api/client";
import { AnalysisForm } from "./components/AnalysisForm";
import { RiskReport } from "./components/RiskReport";
import { Icon } from "./components/Icon";
import type { AnalyzeResponse, ChannelType, HealthResponse } from "./types/analysis";

export default function App() {
  const [health, setHealth] = useState<HealthResponse | null>();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [report, setReport] = useState<AnalyzeResponse | null>(null);
  const help = useRef<HTMLDialogElement>(null);
  const result = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const refresh = () => fetchHealth().then(setHealth).catch(() => setHealth(null));
    refresh();
    window.addEventListener("focus", refresh);
    return () => window.removeEventListener("focus", refresh);
  }, []);

  useEffect(() => {
    if (report) {
      result.current?.focus({preventScroll:true});
      result.current?.scrollIntoView({block:"start"});
    }
  }, [report]);

  function reset() {
    setError("");
    setReport(null);
  }

  async function analyze(content: string, channel: ChannelType) {
    reset();
    setLoading(true);
    try {
      setReport(await analyzeContent(content, channel));
    } catch (err) {
      setError(err instanceof TypeError ? "Sem conexão com o servidor. Confira se o Clarium está em execução."
        : err instanceof Error ? err.message : "Tente novamente em alguns instantes.");
    } finally {
      setLoading(false);
    }
  }

  return <>
    <header><div className="wrap bar">
      <div className="brand">
        <svg width="34" height="38" viewBox="0 0 34 38" aria-hidden="true">
          <path fill="#08785d" d="M17 1 33 7v10q0 12-16 20Q1 29 1 17V7z"/>
          <path d="M24 13a9 9 0 1 0 0 10" stroke="white" strokeWidth="4" fill="none" strokeLinecap="round"/>
          <circle cx="23" cy="18" r="2.6" fill="#a3f2cb"/>
        </svg>Clarium
      </div>
      <button className="help" onClick={()=>help.current?.showModal()}><Icon name="help"/>Como funciona</button>
      <span role="status" className={health ? "status online" : "status"}>
        {health === undefined ? "Conectando…" : !health ? "Sem conexão" : health.ai_available ? "IA local ativa" : "Regras locais ativas"}
      </span>
    </div></header>
    <main className="wrap">
      <h1>Verificador de golpes</h1>
      <p className="intro">Confira se uma mensagem ou um link tem sinais de fraude antes de clicar.</p>
      <AnalysisForm loading={loading} onSubmit={analyze} onEdit={reset} error={error}/>
      {report && <div ref={result} tabIndex={-1} className="result" aria-label="Resultado da análise" role="region">
        <RiskReport report={report}/>
        <button className="back" onClick={()=>document.getElementById("content-input")?.focus()}>Voltar ao verificador</button>
      </div>}
    </main>
    <footer className="wrap">Mesmo com risco baixo, confirme pedidos de dinheiro ou dados pelos canais oficiais.</footer>
    <dialog ref={help} aria-labelledby="guide">
      <button aria-label="Fechar" onClick={()=>help.current?.close()}><Icon name="close"/></button>
      <h2 id="guide">Como funciona</h2>
      <ol>
        <li>Selecione o canal de origem ou escolha Link para verificar apenas um endereço.</li>
        <li>Remova dados pessoais, cole o conteúdo e selecione Analisar agora.</li>
        <li>Confira os indícios e as recomendações. A pontuação soma sinais de risco e não representa uma probabilidade de fraude.</li>
      </ol>
      <p>O Clarium examina o texto sem abrir os links. Quando disponível, a IA recebe o conteúdo para explicar o resultado. As regras definem a pontuação.</p>
      <p>O banco guarda um resumo criptográfico e metadados da análise. Comentários de avaliação ficam salvos em texto.</p>
    </dialog>
  </>;
}
