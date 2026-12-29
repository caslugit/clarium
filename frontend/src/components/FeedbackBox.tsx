import { useEffect, useState } from "react";
import { submitFeedback } from "../api/client";
import type { FeedbackRating } from "../types/analysis";

interface FeedbackBoxProps {
  analysisId: string;
}

export function FeedbackBox({ analysisId }: FeedbackBoxProps) {
  const [submitted, setSubmitted] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [comment, setComment] = useState("");

  useEffect(() => {
    setSubmitted(false);
    setError(null);
    setComment("");
  }, [analysisId]);

  async function handleSend(rating: FeedbackRating) {
    if (sending || submitted) return;
    setSending(true);
    setError(null);
    try {
      await submitFeedback(analysisId, rating, comment);
      setSubmitted(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao enviar feedback.");
    } finally {
      setSending(false);
    }
  }

  if (submitted) {
    return (
      <div className="feedback-box feedback-done" role="status">
        Obrigado! Seu feedback foi registrado para revisão humana.
      </div>
    );
  }

  return (
    <div className="feedback-box">
      <h3>Esta análise ajudou? (Opcional)</h3>
      <p className="muted-text">
        Seu retorno ajuda a melhorar as regras após revisão humana. Não envie dados pessoais.
      </p>

      <input
        type="text"
        className="feedback-input"
        maxLength={300}
        placeholder="Comentário opcional (até 300 caracteres, sem dados pessoais)"
        value={comment}
        onChange={(e) => setComment(e.target.value)}
        disabled={sending}
      />

      <div className="feedback-actions">
        <button
          type="button"
          className="pill-btn"
          onClick={() => handleSend("helpful")}
          disabled={sending}
        >
          Sim, ajudou
        </button>
        <button
          type="button"
          className="pill-btn"
          onClick={() => handleSend("false_positive")}
          disabled={sending}
        >
          Pareceu alarme falso
        </button>
        <button
          type="button"
          className="pill-btn"
          onClick={() => handleSend("missed_threat")}
          disabled={sending}
        >
          Não detectou um golpe
        </button>
      </div>

      {error && <p className="feedback-error">{error}</p>}
    </div>
  );
}
