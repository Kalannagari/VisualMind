"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
type Quiz = {
  kind: string;
  question: string;
  choices: string[];
  answer: string;
  explanation: string;
};
type Answer = { question: string; answer: string; quiz: Quiz[] };
export function Questions({
  id,
  chapter,
  scene,
}: {
  id: string;
  chapter: string;
  scene?: string;
}) {
  const [items, setItems] = useState<Answer[]>([]),
    [question, setQuestion] = useState(""),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    api<Answer[]>("/lessons/" + id + "/questions")
      .then((rows) => {
        if (active) setItems(rows);
      })
      .catch((e) => {
        if (active) setError(e.message);
      });
    return () => {
      active = false;
    };
  }, [id]);
  async function ask(text: string, mode: string) {
    if (!text.trim() || busy) return;
    setBusy(true);
    setError("");
    try {
      const reply = await api<Answer>("/lessons/" + id + "/questions", {
        method: "POST",
        body: JSON.stringify({
          question: text,
          mode,
          scene_id: scene,
          chapter_id: chapter,
        }),
      });
      setItems((prev) => [...prev, { ...reply, question: text }]);
      setQuestion("");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="panel">
      <h2>Ask about this scene</h2>
      <div className="controls">
        {Object.entries({
          simpler: "Explain more simply",
          detail: "More detail",
          example: "Show an example",
          quiz: "Knowledge check",
        }).map(([mode, text]) => (
          <button key={mode} disabled={busy} onClick={() => ask(text, mode)}>
            {text}
          </button>
        ))}
      </div>
      {items.map((a, i) => (
        <article key={i}>
          <h3>{a.question}</h3>
          <p>{a.answer}</p>
          {a.quiz.map((q, j) => (
            <div key={j}>
              <strong>{q.question}</strong>
              {q.choices.length > 0 ? (
                <ul>
                  {q.choices.map((c) => (
                    <li key={c}>{c}</li>
                  ))}
                </ul>
              ) : (
                <input aria-label="Your answer" />
              )}
              <details>
                <summary>Check answer</summary>
                <p>
                  {q.answer} — {q.explanation}
                </p>
              </details>
            </div>
          ))}
        </article>
      ))}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void ask(question, "question");
        }}
      >
        <label>
          Follow-up question{" "}
          <input
            maxLength={1200}
            required
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
          />
        </label>
        <button className="primary" disabled={busy}>
          {busy ? "Answering…" : "Ask question"}
        </button>
      </form>
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
