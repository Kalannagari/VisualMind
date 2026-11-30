import { ArrowUpRight } from "lucide-react";

export const examples = [
  {
    title: "How does a neural network learn?",
    category: "Computer science",
    art: "network",
  },
  { title: "What makes a planet orbit?", category: "Physics", art: "orbit" },
  { title: "How do derivatives work?", category: "Mathematics", art: "curve" },
] as const;

function Illustration({ kind }: { kind: string }) {
  return (
    <svg aria-hidden="true" viewBox="0 0 320 128" className={"art " + kind}>
      {kind === "network" && (
        <g>
          {[45, 95, 145, 195, 245, 295].map((x, i) => (
            <g key={x}>
              {[28, 64, 100].map((y, j) => (
                <g key={y}>
                  {i < 5 &&
                    [28, 64, 100].map((end) => (
                      <path
                        key={end}
                        d={`M ${x} ${y} L ${x + 50} ${end}`}
                        stroke="#a397cf"
                        opacity=".5"
                      />
                    ))}
                  <circle
                    cx={x}
                    cy={y}
                    r={i === 2 && j === 1 ? 7 : 4}
                    fill={j === 1 ? "#d9caff" : "#8978af"}
                  />
                </g>
              ))}
            </g>
          ))}
        </g>
      )}
      {kind === "orbit" && (
        <g
          transform="translate(164 64) rotate(-17)"
          fill="none"
          stroke="#79afa3"
        >
          {[42, 78, 115, 150].map((r) => (
            <ellipse key={r} rx={r} ry={r * 0.35} />
          ))}
          <circle r="17" fill="#c7ebc9" />
          <circle cx="78" r="7" fill="#8bb8a2" />
          <circle cx="-116" r="6" fill="#e3d3a0" />
        </g>
      )}
      {kind === "curve" && (
        <g stroke="#ac9167" fill="none">
          {[40, 80, 120, 160, 200, 240, 280].map((x) => (
            <path key={x} d={`M${x} 0v128`} opacity=".22" />
          ))}
          {[24, 48, 72, 96, 120].map((y) => (
            <path key={y} d={`M0 ${y}h320`} opacity=".22" />
          ))}
          <path
            d="M29 109 Q113 116 169 63 T303 17"
            stroke="#765b35"
            strokeWidth="3"
          />
          <path d="M90 125L245 0" strokeDasharray="5 4" />
          <circle cx="169" cy="63" r="6" fill="#e5bd78" />
        </g>
      )}
    </svg>
  );
}
export function Examples({ choose }: { choose: (value: string) => void }) {
  return (
    <section id="examples">
      <h2>Explore an idea</h2>
      <div className="cards">
        {examples.map((item) => (
          <button
            key={item.art}
            className="example"
            onClick={() => choose(item.title)}
          >
            <Illustration kind={item.art} />
            <span className="category">{item.category}</span>
            <strong>
              {item.title}
              <ArrowUpRight size={17} />
            </strong>
          </button>
        ))}
      </div>
    </section>
  );
}
