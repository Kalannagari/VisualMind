// @vitest-environment jsdom
import { afterEach, expect, test, vi } from "vitest";
import {
  act,
  cleanup,
  fireEvent,
  render,
  screen,
} from "@testing-library/react";
import { Player } from "../src/features/player/Player";
import { registry } from "../src/features/player/renderers";
afterEach(() => {
  cleanup();
  vi.useRealTimers();
});
const scene = {
  id: "a",
  type: "chart",
  title: "A scene",
  description: "A description",
  sequence: 1,
  explanation: "Meaning",
  elements: [{ id: "x", label: "One", value: 1 }],
  actions: [{ type: "highlight", target: "x" }],
};
test.each(Object.keys(registry))("renders %s", (type) => {
  render(<Player scene={{ ...scene, type }} fallback="fallback" />);
  expect(screen.getByText("A scene")).toBeTruthy();
});
test("falls back for invalid references", () => {
  render(
    <Player
      scene={{ ...scene, actions: [{ type: "pulse", target: "z" }] }}
      fallback="Safe explanation"
    />,
  );
  expect(screen.getByText("Safe explanation")).toBeTruthy();
});
test("pause, replay and completion", () => {
  vi.useFakeTimers();
  render(<Player scene={scene} fallback="fallback" />);
  fireEvent.click(screen.getByText("Play"));
  fireEvent.click(screen.getByText("Pause"));
  act(() => vi.advanceTimersByTime(2000));
  expect(screen.getByText("Animation step 0 of 1")).toBeTruthy();
  fireEvent.click(screen.getByText("Replay"));
  act(() => vi.advanceTimersByTime(2000));
  expect(screen.getByText("Animation step 1 of 1")).toBeTruthy();
});
