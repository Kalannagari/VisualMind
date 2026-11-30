"use client";
import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { Workspace, Processing } from "@/features/studio/Shell";
import { Questions } from "@/features/studio/Questions";
import { Player } from "@/features/player/Player";
import { api, type Lesson, type Chapter } from "@/lib/api";
function LessonView({ lesson }: { lesson: Lesson }) {
  const frames = lesson.chapters.flatMap<{
    ch: Chapter;
    scene: Chapter["scenes"][number] | undefined;
  }>((ch) =>
    ch.scenes.length
      ? ch.scenes.map((scene) => ({ ch, scene }))
      : [{ ch, scene: undefined }],
  );
  const storageKey = "visualmind:scene:" + lesson.id;
  const [step, setStep] = useState(() => {
    try {
      const index = Number(localStorage.getItem(storageKey));
      return Number.isInteger(index) && index >= 0 && index < frames.length
        ? index
        : 0;
    } catch {
      return 0;
    }
  });
  useEffect(() => {
    try {
      localStorage.setItem(storageKey, String(step));
    } catch {
      /* Storage is optional. */
    }
  }, [step, storageKey]);
  if (!frames.length) return <p>No chapters are available.</p>;
  const { ch, scene } = frames[step];
  return (
    <>
      <p>
        {lesson.level} · {lesson.chapters.length} chapters
      </p>
      <h1>{lesson.title}</h1>
      <p>{lesson.overview}</p>
      <details>
        <summary>Learning objectives</summary>
        <ul>
          {lesson.objectives?.map((o) => (
            <li key={o}>{o}</li>
          ))}
        </ul>
      </details>
      <Workspace
        navigation={
          <>
            <h2>Chapters</h2>
            {frames.map(({ ch, scene }, i) => (
              <button
                key={scene?.id ?? ch.id}
                aria-current={i === step}
                onClick={() => setStep(i)}
              >
                {ch.sequence}. {scene?.title ?? ch.title}
              </button>
            ))}
            <progress
              aria-label="Scene progress"
              value={step + 1}
              max={frames.length}
            />
          </>
        }
        canvas={
          <>
            <Player scene={scene} fallback={ch.steps.join(" ")} />
            <div className="controls">
              <button disabled={!step} onClick={() => setStep(step - 1)}>
                Previous scene
              </button>
              <button
                disabled={step === frames.length - 1}
                onClick={() => setStep(step + 1)}
              >
                Next scene
              </button>
            </div>
          </>
        }
        explanation={
          <>
            <h2>{ch.title}</h2>
            <p>{scene?.explanation}</p>
            {ch.steps.map((s, i) => (
              <p key={i}>{s}</p>
            ))}
            <h3>Key concepts</h3>
            <p>{ch.concepts.join(" · ")}</p>
            <h3>Example</h3>
            <p>{ch.example}</p>
            <h3>Takeaway</h3>
            <p>{ch.takeaway}</p>
          </>
        }
      />
      <Questions id={lesson.id} chapter={ch.id} scene={scene?.id} />
    </>
  );
}
function Learn() {
  const id = useSearchParams().get("id"),
    [lesson, setLesson] = useState<Lesson>(),
    [error, setError] = useState(""),
    [retry, setRetry] = useState(0);
  useEffect(() => {
    if (!id) return;
    let active = true;
    let timer: ReturnType<typeof setTimeout>;
    let events: EventSource | undefined;
    async function load() {
      try {
        const data = await api<Lesson>("/lessons/" + encodeURIComponent(id!));
        if (!active) return;
        setLesson(data);
        setError("");
        if (data.status === "PENDING" || data.status === "PROCESSING") {
          if (!events) {
            events = new EventSource(
              "/api/v1/lessons/" + encodeURIComponent(id!) + "/events",
            );
            events.onmessage = (e) => {
              if (!active) return;
              const msg = JSON.parse(e.data);
              if (["FAILED", "COMPLETED"].includes(msg.status)) {
                events?.close();
                void load();
                return;
              }
              setLesson((old) =>
                old
                  ? {
                      ...old,
                      stage: msg.stage,
                      status: msg.status,
                      overview: msg.overview,
                    }
                  : old,
              );
            };
            events.onerror = () => {
              events?.close();
              events = undefined;
              timer = setTimeout(load, 2000);
            };
          }
        }
      } catch (e) {
        if (active) setError((e as Error).message);
      }
    }
    void load();
    return () => {
      active = false;
      events?.close();
      clearTimeout(timer);
    };
  }, [id, retry]);
  if (!id)
    return (
      <p>
        No lesson selected. <Link href="/library">Open library</Link>
      </p>
    );
  if (error)
    return (
      <div role="alert">
        {error} <button onClick={() => setRetry((v) => v + 1)}>Retry</button>
      </div>
    );
  if (!lesson || lesson.id !== id) return <p>Loading lesson…</p>;
  if (lesson.status === "FAILED")
    return (
      <div role="alert">
        <h1>Lesson unavailable</h1>
        <p>{lesson.stage}</p>
        <button
          className="secondary"
          onClick={async () => {
            try {
              await api("/lessons/" + id + "/retry", { method: "POST" });
              setRetry((v) => v + 1);
            } catch (e) {
              setError((e as Error).message);
            }
          }}
        >
          Retry generation
        </button>{" "}
        <Link href="/">Start another lesson</Link>
      </div>
    );
  if (lesson.status !== "COMPLETED")
    return <Processing stage={lesson.stage} overview={lesson.overview} />;
  return <LessonView key={id} lesson={lesson} />;
}
export default function Page() {
  return (
    <main>
      <Suspense fallback={<p>Loading lesson…</p>}>
        <Learn />
      </Suspense>
    </main>
  );
}
