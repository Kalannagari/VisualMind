"use client";
import { useRef, useState } from "react";
import { registry } from "./renderers";
import { usePlayback } from "./playback";
import { validScene } from "./validate";
import type { SceneSpec } from "./scene";
function Playback({ scene }: { scene: SceneSpec }) {
  const state = usePlayback(scene.actions.length),
    container = useRef<HTMLDivElement>(null);
  const [error, setError] = useState("");
  const Renderer = registry[scene.type];
  return (
    <div
      ref={container}
      className="player"
      tabIndex={0}
      aria-label="Animation player"
      onKeyDown={(e) => {
        if (e.target !== e.currentTarget) return;
        if (e.key === " ") {
          e.preventDefault();
          state.toggle();
        }
        if (e.key === "ArrowRight") state.seek(state.frame + 1);
        if (e.key === "ArrowLeft") state.seek(state.frame - 1);
      }}
    >
      <h2>{scene.title}</h2>
      <Renderer scene={scene} frame={state.frame} />
      <p>{scene.description}</p>
      <div className="controls">
        <button onClick={state.toggle}>
          {state.playing ? "Pause" : "Play"}
        </button>
        <button onClick={state.replay}>Replay</button>
        <select
          aria-label="Playback speed"
          value={state.speed}
          onChange={(e) => state.setSpeed(Number(e.target.value))}
        >
          {[0.5, 1, 1.5, 2].map((x) => (
            <option key={x} value={x}>
              {x}×
            </option>
          ))}
        </select>
        <button
          onClick={async () => {
            try {
              if (document.fullscreenElement) await document.exitFullscreen();
              else await container.current?.requestFullscreen();
            } catch {
              setError("Fullscreen is unavailable in this browser.");
            }
          }}
        >
          Fullscreen
        </button>
      </div>
      <label>
        Animation step {state.frame} of {scene.actions.length}
        <input
          aria-label="Animation step"
          type="range"
          min="0"
          max={scene.actions.length}
          value={state.frame}
          onChange={(e) => state.seek(Number(e.target.value))}
        />
      </label>
      <details>
        <summary>Text description</summary>
        {scene.elements.map((e) => (
          <p key={e.id}>
            <strong>{e.label}</strong> {e.detail}
          </p>
        ))}
        <p>{scene.explanation}</p>
      </details>
      {error && <p role="alert">{error}</p>}
    </div>
  );
}
export function Player({
  scene,
  fallback,
}: {
  scene: unknown;
  fallback: string;
}) {
  if (!validScene(scene))
    return (
      <div>
        <h2>Scene explanation</h2>
        <p>{fallback}</p>
      </div>
    );
  return <Playback key={scene.id} scene={scene} />;
}
