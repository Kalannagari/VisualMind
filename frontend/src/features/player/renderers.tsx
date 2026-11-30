import { motion, useReducedMotion } from "motion/react";
import type { SceneSpec } from "./scene";
type Element = SceneSpec["elements"][number];
type Point = { x: number; y: number };
type Props = { scene: SceneSpec; frame: number };
type ViewNode = Element &
  Point & { visible: boolean; active: boolean; scale: number; pulse: boolean };
function position(kind: SceneSpec["type"], i: number, n: number): Point {
  const fraction = n === 1 ? 0.5 : i / (n - 1);
  switch (kind) {
    case "sequence_diagram":
      return { x: 12 + 76 * fraction, y: 14 };
    case "concept_map":
      return i === 0
        ? { x: 50, y: 45 }
        : {
            x: 50 + 34 * Math.cos((2 * Math.PI * (i - 1)) / Math.max(1, n - 1)),
            y: 48 + 34 * Math.sin((2 * Math.PI * (i - 1)) / Math.max(1, n - 1)),
          };
    case "process_flow":
      return { x: 25 + 50 * (i % 2), y: 14 + Math.floor(i / 2) * 20 };
    default:
      return { x: 12 + 76 * fraction, y: 40 + (i % 2) * 18 };
  }
}
export function frameState(scene: SceneSpec, frame: number) {
  const nodes: ViewNode[] = scene.elements.map((e, i) => ({
    ...e,
    ...position(scene.type, i, scene.elements.length),
    visible: !scene.actions.some(
      (a) => a.type === "appear" && a.target === e.id,
    ),
    active: false,
    scale: 1,
    pulse: false,
  }));
  const edges: { from: string; to: string; label: string }[] = [];
  scene.actions.slice(0, frame).forEach((a, i) => {
    const node = nodes.find((n) => n.id === a.target)!;
    switch (a.type) {
      case "appear":
        node.visible = true;
        break;
      case "disappear":
        node.visible = false;
        break;
      case "move":
        node.x = Math.max(9, Math.min(91, node.x + (a.dx ?? 0)));
        node.y = Math.max(10, Math.min(90, node.y + (a.dy ?? 0)));
        break;
      case "highlight":
        nodes.forEach((n) => (n.active = false));
        node.active = true;
        break;
      case "transform":
        node.scale = 1.15;
        break;
      case "update_text":
        node.label = a.text!;
        break;
      case "pulse":
        node.pulse = i === frame - 1;
        break;
      case "connect":
        edges.push({ from: a.target, to: a.to!, label: a.text ?? "" });
        break;
    }
  });
  return { nodes, edges };
}
function Diagram({ scene, frame }: Props) {
  const { nodes, edges } = frameState(scene, frame);
  const reduced = useReducedMotion();
  const seq = scene.type === "sequence_diagram";
  return (
    <svg
      className="diagram"
      viewBox="0 0 640 350"
      role="img"
      aria-label={scene.description}
    >
      <defs>
        <marker
          id="arrow"
          viewBox="0 0 10 10"
          refX="9"
          refY="5"
          markerWidth="7"
          markerHeight="7"
          orient="auto"
        >
          <path d="M0 0L10 5L0 10" fill="#56775d" />
        </marker>
      </defs>
      {seq &&
        nodes.map((n) => (
          <path
            key={n.id}
            d={`M${n.x * 6.4} 65v255`}
            stroke="#899f92"
            strokeDasharray="4 4"
          />
        ))}
      {edges.map((e, i) => {
        const a = nodes.find((n) => n.id === e.from)!,
          b = nodes.find((n) => n.id === e.to)!;
        if (!a.visible || !b.visible) return null;
        const y = 82 + (210 * (i + 1)) / (edges.length + 1);
        return (
          <g key={i}>
            <line
              x1={a.x * 6.4}
              y1={seq ? y : a.y * 3.5}
              x2={b.x * 6.4}
              y2={seq ? y : b.y * 3.5}
              stroke="#56775d"
              strokeWidth="2"
              markerEnd="url(#arrow)"
            />
            <text
              x={(a.x + b.x) * 3.2}
              y={seq ? y - 6 : (a.y + b.y) * 1.75 - 6}
              textAnchor="middle"
              fontSize="12"
            >
              {e.label.slice(0, 28)}
            </text>
          </g>
        );
      })}
      {nodes
        .filter((n) => n.visible)
        .map((n, i) => (
          <g key={n.id} transform={`translate(${n.x * 6.4} ${n.y * 3.5})`}>
            <motion.g
              initial={false}
              animate={{ scale: !reduced && n.pulse ? [1, 1.2, 1] : n.scale }}
              transition={{ duration: reduced ? 0 : 0.4 }}
            >
              <rect
                x="-40"
                y="-18"
                width="80"
                height="36"
                rx={scene.type === "process_flow" ? 4 : 16}
                fill={n.active ? "#375f49" : "#dceadf"}
                stroke="#709179"
              />
              <text
                textAnchor="middle"
                y="5"
                fontSize="13"
                fill={n.active ? "white" : "#203e2c"}
              >
                {n.label.length > 11
                  ? i + 1 + ". " + n.label.slice(0, 8) + "…"
                  : n.label}
              </text>
            </motion.g>
          </g>
        ))}
    </svg>
  );
}
function Rows({ scene, frame }: Props) {
  const { nodes, edges } = frameState(scene, frame);
  return (
    <>
      <div className={"visual-rows " + scene.type}>
        {nodes.map(
          (n, i) =>
            n.visible && (
              <div
                className={n.active || n.pulse ? "lit" : ""}
                key={n.id}
                style={{
                  transform: `translate(${n.x - position(scene.type, i, nodes.length).x}px,${n.y - position(scene.type, i, nodes.length).y}px) scale(${n.scale})`,
                }}
              >
                <strong>
                  {scene.type === "code_walkthrough" ? (
                    <code>
                      {i + 1}　{n.label}
                    </code>
                  ) : (
                    n.label
                  )}
                </strong>
                <p>{n.detail}</p>
                {scene.type === "chart" && (
                  <>
                    <meter
                      min={Math.min(0, ...nodes.map((n) => n.value ?? 0))}
                      max={Math.max(1, ...nodes.map((n) => n.value ?? 0))}
                      value={n.value ?? 0}
                    />
                    <span> {n.value}</span>
                  </>
                )}
              </div>
            ),
        )}
      </div>
      {edges.map((e, i) => (
        <p key={i}>
          {nodes.find((n) => n.id === e.from)?.label} →{" "}
          {nodes.find((n) => n.id === e.to)?.label} {e.label}
        </p>
      ))}
    </>
  );
}
export const registry: Record<SceneSpec["type"], React.ComponentType<Props>> = {
  flow_diagram: Diagram,
  sequence_diagram: Diagram,
  process_flow: Diagram,
  concept_map: Diagram,
  comparison: Rows,
  code_walkthrough: Rows,
  mathematical_steps: Rows,
  chart: Rows,
};
