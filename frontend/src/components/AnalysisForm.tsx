import { useState, type FormEvent } from "react";
import type { ChannelType } from "../types/analysis";

interface AnalysisFormProps {
  loading: boolean;
  onSubmit: (content: string, channel: ChannelType) => void;
}

const CHANNEL_OPTIONS: { value: ChannelType; label: string }[] = [
  { value: "whatsapp", label: "WhatsApp" },
  { value: "sms", label: "SMS" },
  { value: "email", label: "E-mail" },
  { value: "url", label: "Link (URL)" },
  { value: "message", label: "Outro texto" },
];

export function AnalysisForm({ loading, onSubmit }: AnalysisFormProps) {
  const [channel, setChannel] = useState<ChannelType>("whatsapp");
  const [content, setContent] = useState("");

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!content.trim() || loading) return;
    onSubmit(content, channel);
  }

  function fillPhishingExample() {
    setChannel("sms");
    setContent(
      "ÚLTIMO AVISO: Sua conta será suspensa hoje. Informe seu CPF e código SMS em https://nubank.com.br.suporte-seguro.xyz/verificar"
    );
  }

  function fillSafeExample() {
    setChannel("whatsapp");
    setContent("Oi! Tudo bem? Podemos confirmar nosso horário amanhã às 14h?");
  }

  return (
    <form className="card form-card" onSubmit={handleSubmit}>
      <div className="form-heading"><span className="step-label">ANÁLISE DE CONTEÚDO</span><h2>Verifique um conteúdo</h2><p>Escolha o canal e cole o conteúdo para identificar possíveis sinais de golpe.</p></div>
      <div className="form-group">
        <span className="field-label">
          Onde você recebeu?
        </span>
        <div className="channel-pills" role="group" aria-label="Canal de origem">
          {CHANNEL_OPTIONS.map((opt) => (
            <button
              key={opt.value}
              type="button"
              className={`pill-btn ${channel === opt.value ? "pill-btn--active" : ""}`}
              onClick={() => setChannel(opt.value)}
              aria-pressed={channel === opt.value}
            >
              {opt.label}
            </button>
          ))}
        </div>
      </div>

      <div className="form-group">
        <label htmlFor="content-input" className="field-label">
          Cole a mensagem ou o link suspeito
        </label>
        <textarea
          id="content-input"
          className="text-input"
          rows={5}
          maxLength={5000}
          placeholder="Ex.: Cole aqui o texto do SMS, WhatsApp, e-mail ou o endereço do site..."
          value={content}
          onChange={(e) => setContent(e.target.value)}
          required
        />
        <div className="input-footer">
          <span className="hint-text">
            Sua mensagem não é salva em texto claro. Links nunca são abertos pelo sistema.
          </span>
          <span className="char-count">{content.length}/5000</span>
        </div>
      </div>

      <div className="form-actions">
        <div className="example-actions">
          <button
            type="button"
            className="link-btn"
            onClick={fillPhishingExample}
            disabled={loading}
          >
            Testar exemplo suspeito
          </button>
          <button
            type="button"
            className="link-btn"
            onClick={fillSafeExample}
            disabled={loading}
          >
            Testar exemplo comum
          </button>
        </div>

        <button
          type="submit"
          className="primary-btn"
          disabled={loading || !content.trim()}
        >
          {loading ? "Analisando..." : "Analisar agora"}
        </button>
      </div>
    </form>
  );
}
