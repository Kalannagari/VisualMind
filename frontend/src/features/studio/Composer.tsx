"use client";
import { useRef, useState, type FormEvent } from "react";
import { ArrowRight, Paperclip, X } from "lucide-react";
import { FilePreview } from "./FilePreview";
import { Examples } from "./Examples";

export type RequestData = { topic: string; level: string; file?: File };
export function Composer({
  submit,
  busy = false,
  uploads = false,
}: {
  submit: (request: RequestData) => void;
  busy?: boolean;
  uploads?: boolean;
}) {
  const [topic, setTopic] = useState("");
  const [level, setLevel] = useState("Beginner");
  const [file, setFile] = useState<File>();
  const [error, setError] = useState("");
  const input = useRef<HTMLTextAreaElement>(null);
  function send(e: FormEvent) {
    e.preventDefault();
    if (!topic.trim() && !file) {
      setError("Enter a topic or question to start.");
      input.current?.focus();
      return;
    }
    setError("");
    submit({ topic: topic.trim(), level, file });
  }
  return (
    <>
      <form onSubmit={send} className="composer">
        <label htmlFor="topic">What would you like to understand?</label>
        <textarea
          ref={input}
          id="topic"
          maxLength={8000}
          value={topic}
          onChange={(e) => {
            setTopic(e.target.value);
            setError("");
          }}
          placeholder="Ask a question, enter a concept, or paste some code…"
        />
        {topic && (
          <button
            type="button"
            className="clear"
            aria-label="Clear input"
            onClick={() => {
              setTopic("");
              input.current?.focus();
            }}
          >
            <X size={16} />
          </button>
        )}
        {error && <p role="alert">{error}</p>}
        {file && <FilePreview file={file} />}{" "}
        {file && (
          <button type="button" onClick={() => setFile(undefined)}>
            Remove {file.name}
          </button>
        )}
        <div className="tools">
          <label
            className="file"
            title={
              uploads
                ? "Attach a PDF, image or text file"
                : "File storage is unavailable on this installation"
            }
          >
            <Paperclip size={18} />
            <span className="sr-only">Attach file</span>
            <input
              disabled={!uploads || busy}
              type="file"
              accept=".pdf,.png,.jpg,.jpeg,.txt"
              onChange={(e) => {
                setFile(e.target.files?.[0]);
                e.target.value = "";
              }}
            />
          </label>
          <select
            aria-label="Learning level"
            value={level}
            onChange={(e) => setLevel(e.target.value)}
          >
            {["Beginner", "Intermediate", "Advanced"].map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
          <button className="primary" disabled={busy}>
            {busy ? "Preparing…" : "Explain visually"}
            <ArrowRight size={17} />
          </button>
        </div>
      </form>
      <Examples
        choose={(value) => {
          setTopic(value);
          setError("");
          input.current?.focus();
        }}
      />
    </>
  );
}
