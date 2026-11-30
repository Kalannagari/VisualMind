import Ajv from "ajv/dist/2020";
import schema from "./scene.schema.json";
import type { SceneSpec } from "./scene";
const check = new Ajv({ strict: false }).compile<SceneSpec>(schema);
export function validScene(value: unknown): value is SceneSpec {
  if (!check(value)) return false;
  const ids = new Set(value.elements.map((e) => e.id));
  return (
    ids.size === value.elements.length &&
    (value.type !== "chart" ||
      value.elements.every((e) => typeof e.value === "number")) &&
    value.actions.every(
      (a) =>
        ids.has(a.target) &&
        (!a.to || ids.has(a.to)) &&
        (a.type !== "connect" || (!!a.to && a.to !== a.target)) &&
        (a.type !== "update_text" || !!a.text),
    )
  );
}
