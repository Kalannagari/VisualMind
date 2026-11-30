import { expect, test } from "vitest";
import { frameState } from "../src/features/player/renderers";
import { validScene } from "../src/features/player/validate";

test("all declared actions have reversible frame semantics", () => {
  const scene = {
    id: "lesson",
    type: "flow_diagram",
    title: "Data flow",
    description: "A sends to B",
    explanation: "B receives",
    sequence: 1,
    elements: [
      { id: "a", label: "A" },
      { id: "b", label: "B" },
    ],
    actions: [
      { type: "appear", target: "b" },
      { type: "connect", target: "a", to: "b" },
      { type: "move", target: "a", dx: 10, dy: 5 },
      { type: "highlight", target: "a" },
      { type: "transform", target: "a" },
      { type: "update_text", target: "a", text: "Sent" },
      { type: "pulse", target: "b" },
      { type: "disappear", target: "b" },
    ],
  };
  if (!validScene(scene)) throw Error("Invalid fixture");
  const initial = frameState(scene, 0);
  expect(initial.nodes[1].visible).toBe(false);
  const active = frameState(scene, 7);
  expect(active.nodes[1]).toMatchObject({ visible: true, pulse: true });
  expect(active.edges[0]).toMatchObject({ from: "a", to: "b" });
  expect(active.nodes[0]).toMatchObject({
    active: true,
    label: "Sent",
    scale: 1.15,
    x: initial.nodes[0].x + 10,
  });
  expect(frameState(scene, 8).nodes[1].visible).toBe(false);
  expect(frameState(scene, 0)).toEqual(initial);
});
