"use client";
import { useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Composer, type RequestData } from "@/features/studio/Composer";
import { api, type Brief, ApiError } from "@/lib/api";
export default function Home() {
  const router = useRouter();
  const [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  const previous = useRef<{
    signature: string;
    key: string;
    upload_id?: string;
  } | null>(null);
  async function submit({ topic, level, file }: RequestData) {
    setBusy(true);
    setError("");
    try {
      const signature = JSON.stringify([
        topic,
        level,
        file?.name,
        file?.size,
        file?.lastModified,
      ]);
      if (previous.current?.signature !== signature)
        previous.current = { signature, key: crypto.randomUUID() };
      const attempt = previous.current;
      let upload_id = attempt.upload_id;
      if (file && !upload_id) {
        const body = new FormData();
        body.append("file", file);
        upload_id = (
          await api<{ id: string }>("/uploads", { method: "POST", body })
        ).id;
        attempt.upload_id = upload_id;
      }
      const lesson = await api<Brief>("/lessons", {
        method: "POST",
        body: JSON.stringify({
          topic: topic || "Explain this document",
          level,
          request_key: attempt.key,
          upload_id,
        }),
      });
      router.push("/learn?id=" + lesson.id);
    } catch (e) {
      setError(
        e instanceof ApiError
          ? e.message
          : "Could not reach VisualMind. Please try again.",
      );
      setBusy(false);
    }
  }
  return (
    <main>
      <section className="hero">
        <h1>
          Understand Anything. <em>Visually.</em>
        </h1>
        <p>Turn complex ideas into simple, interactive visual explanations.</p>
      </section>
      {error && (
        <div role="alert" className="panel">
          {error} <Link href="/account">Open account</Link>
        </div>
      )}
      <Composer submit={submit} busy={busy} uploads />
      <Link href="/preview" className="secondary">
        Open sample workspace
      </Link>
    </main>
  );
}
