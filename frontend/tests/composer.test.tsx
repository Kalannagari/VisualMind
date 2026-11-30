// @vitest-environment jsdom
import React from "react";
import { expect, test, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { Composer } from "../src/features/studio/Composer";
test("validates a blank request and submits the selected example and level", () => {
  const submit = vi.fn();
  render(<Composer submit={submit} />);
  fireEvent.click(screen.getByText("Explain visually"));
  expect(screen.getByRole("alert")).toBeTruthy();
  fireEvent.click(screen.getByText("How do derivatives work?"));
  fireEvent.change(screen.getByLabelText("Learning level"), {
    target: { value: "Advanced" },
  });
  fireEvent.click(screen.getByText("Explain visually"));
  expect(submit).toHaveBeenCalledWith({
    topic: "How do derivatives work?",
    level: "Advanced",
    file: undefined,
  });
});
