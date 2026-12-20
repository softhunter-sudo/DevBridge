import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import App from "./App";

describe("DevBridge App", () => {
  it("renders the landing page headline and navigation", () => {
    render(<App />);
    expect(screen.getAllByText(/DevBridge/i).length).toBeGreaterThan(0);
    expect(screen.getByText(/open-source PR/i)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Explore Projects/i })).toBeInTheDocument();
  });
});
