import { useRef, useState } from "react";
import type { ChannelType } from "../types/analysis";
import { Icon } from "./Icon";

const channels: [ChannelType,string][] = [
  ["whatsapp","WhatsApp"], ["sms","SMS"], ["email","E-mail"], ["url","Link"], ["message","Outro"],
];

interface Props {
  loading: boolean;
  error: string;
  onSubmit: (content:string, channel:ChannelType)=>void;
  onEdit: ()=>void;
}

export function AnalysisForm({loading, error, onSubmit, onEdit}: Props) {
  const [channel, setChannel] = useState<ChannelType>("whatsapp");
  const [content, setContent] = useState("");
  const [notice, setNotice] = useState("");
  const input = useRef<HTMLTextAreaElement>(null);
  const link = channel === "url";

  function edit(value:string, source = channel) {
    onEdit();
    setChannel(source);
    setContent(value);
    setNotice("");
  }

  async function paste() {
    input.current?.focus();
    try {
      const text = await navigator.clipboard.readText();
      if (input.current?.value) return;
      if (text.length > 5000) setNotice("O texto excede 5.000 caracteres. Cole um trecho menor.");
      else if (!text.trim()) setNotice("Copie uma mensagem ou um link primeiro.");
      else edit(text);
    } catch {
      setNotice("Use Ctrl+V ou toque e segure no campo para colar.");
    }
  }

  function example(suspicious:boolean) {
    if (content.trim() && !window.confirm("Substituir o conteúdo pelo exemplo?")) return;
    if (suspicious) edit("URGENTE! Sua conta será suspensa hoje. Informe seu CPF e código SMS em http://suporte.example/login", "sms");
    else edit("Oi! Tudo bem? Podemos confirmar nosso horário amanhã às 14h?", "whatsapp");
    input.current?.focus();
  }

  return <div className="columns">
    <form className="card" onSubmit={event=>{
      event.preventDefault();
      if (content.trim() && !loading) onSubmit(content.trim(), channel);
      else if (!loading) {
        setNotice("Insira uma mensagem ou um link para analisar.");
        input.current?.focus();
      }
    }}>
      <fieldset disabled={loading}>
        <legend>Onde você recebeu?</legend>
        <div className="channels">
          {channels.map(([key,label])=><button key={key} type="button" aria-pressed={channel===key}
            onClick={()=>edit(content,key)}><Icon name={key}/>{label}</button>)}
        </div>
        <label htmlFor="content-input">{link ? "Endereço do site" : "Mensagem recebida"}</label>
        <div className="editor">
          <textarea ref={input} id="content-input" maxLength={5000} spellCheck={false} aria-describedby="hint"
            placeholder={link ? "Cole o link aqui…" : "Cole aqui a mensagem que você quer verificar…"}
            value={content} onChange={e=>edit(e.target.value)}/>
          <div className="tools">
            {content ? <button type="button" onClick={()=>{edit(""); input.current?.focus();}}><Icon name="close"/>Limpar</button>
              : <button type="button" onClick={paste}><Icon name="paste"/>Colar</button>}
            <span>{content.length.toLocaleString("pt-BR")} / 5.000</span>
          </div>
        </div>
        <small id="hint"><Icon name="lock"/>Remova senhas, códigos e dados pessoais antes de enviar.</small>
        {(error || notice) && <p role="alert">{error || notice}</p>}
        <button className="submit" type="submit"><Icon name="search"/>{loading ? "Analisando…" : "Analisar agora"}</button>
      </fieldset>
    </form>
    <aside>
      <section className="privacy">
        <div className="art" aria-hidden="true"/>
        <h2>Sua privacidade importa</h2>
        <p>O Clarium verifica o conteúdo sem abrir links e sem salvar a mensagem original no banco de dados.</p>
      </section>
      <section className="examples card">
        <h2>Teste com um exemplo</h2>
        <button disabled={loading} onClick={()=>example(true)}><Icon name="warning"/>Mensagem suspeita<Icon name="arrow"/></button>
        <button disabled={loading} onClick={()=>example(false)}><Icon name="check"/>Mensagem comum<Icon name="arrow"/></button>
      </section>
    </aside>
  </div>;
}
