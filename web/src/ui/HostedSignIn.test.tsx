import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "../App";

const fetchMock = vi.fn();

beforeEach(() => {
  vi.stubEnv("VITE_SENTINEL_HOSTED_DEMO", "1");
  vi.stubGlobal("fetch", fetchMock);
  fetchMock.mockReset();
});

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

async function startWith(status: number) {
  fetchMock.mockResolvedValue(new Response(JSON.stringify({ error: "any" }), { status }));
  render(<App />);
  await userEvent.click(screen.getByRole("button", { name: "Start a demo case" }));
  await waitFor(() => expect(screen.getByRole("status")).not.toHaveTextContent("Preparing"));
}

describe("hosted demo entry", () => {
  it("explains the demo before a session is started", () => {
    render(<App />);
    expect(screen.getAllByRole("listitem")).toHaveLength(3);
    expect(screen.getByText(/fixed rules, not an AI model/)).toBeInTheDocument();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("leads to the recorded case when the live demo returns 503", async () => {
    await startWith(503);
    expect(screen.getByRole("status")).toHaveTextContent("The live demo is temporarily unavailable.");
    const recorded = screen.getByRole("link", { name: "Open the recorded case" });
    expect(recorded).toHaveAttribute("href", "/walkthrough.html");
    expect(recorded).toHaveClass("button-link");
    expect(screen.queryByRole("button", { name: "Start a demo case" })).toBeNull();
    expect(screen.getByRole("button", { name: "Try the live demo again" })).toHaveClass("secondary");
  });

  it("returns to the normal screen when a retry gets a different answer", async () => {
    await startWith(503);
    fetchMock.mockResolvedValue(new Response("{}", { status: 429 }));
    await userEvent.click(screen.getByRole("button", { name: "Try the live demo again" }));
    expect(await screen.findByRole("button", { name: "Start a demo case" })).toBeEnabled();
    expect(screen.getByRole("status")).toHaveTextContent("session limit");
  });

  it("keeps the existing message for other failures", async () => {
    await startWith(500);
    expect(screen.getByRole("status")).toHaveTextContent("Couldn't start a demo session.");
  });
});
