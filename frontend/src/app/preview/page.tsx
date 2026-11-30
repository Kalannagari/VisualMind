"use client";
import { useState } from "react";
import { Workspace } from "@/features/studio/Shell";
const steps = [
  ["The pull of gravity", "Gravity accelerates the planet toward the star."],
  ["Forward motion", "The planet moves sideways as gravity bends its path."],
];
export default function Preview() {
  const [index, setIndex] = useState(0);
  return (
    <main>
      <h1>Orbital motion</h1>
      <p>Sample workspace</p>
      <Workspace
        navigation={
          <>
            <h2>Chapter 1</h2>
            {steps.map(([name], i) => (
              <button
                key={name}
                aria-current={index === i}
                onClick={() => setIndex(i)}
              >
                {i + 1}. {name}
              </button>
            ))}
            <progress value={index + 1} max={2} />
          </>
        }
        canvas={
          <>
            <h2>{steps[index][0]}</h2>
            <svg
              viewBox="0 0 300 160"
              aria-label="A planet orbits a central star"
              role="img"
            >
              <ellipse
                cx="150"
                cy="80"
                rx="118"
                ry="50"
                fill="none"
                stroke="#76947a"
              />
              <circle cx="150" cy="80" r="18" fill="#d09f49" />
              <circle
                cx={index ? 150 : 268}
                cy={index ? 30 : 80}
                r="9"
                fill="#416d56"
              />
            </svg>
            <div className="controls">
              <button disabled={!index} onClick={() => setIndex(0)}>
                Previous
              </button>
              <button disabled={!!index} onClick={() => setIndex(1)}>
                Next
              </button>
            </div>
          </>
        }
        explanation={
          <>
            <h2>Explanation</h2>
            <p>{steps[index][1]}</p>
          </>
        }
      />
    </main>
  );
}
