import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import ResultsView from "./ResultsView";

describe("ResultsView", () => {
  it("renders predicted conditions with confidence scores", () => {
    render(
      <ResultsView
        symptoms={["fever", "cough"]}
        conditions={[
          { condition: "Flu", confidence: 23.4 },
          { condition: "Dehydration", confidence: 8.3 },
          { condition: "Asthma", confidence: 8.2 },
        ]}
        message={null}
        onReset={vi.fn()}
      />
    );

    expect(screen.getByText("Flu")).toBeInTheDocument();
    expect(screen.getByText("23.4% confidence")).toBeInTheDocument();
    expect(screen.getByText("Dehydration")).toBeInTheDocument();
    expect(screen.getByText("Asthma")).toBeInTheDocument();
  });

  it("shows the fallback message when no conditions are predicted", () => {
    render(
      <ResultsView
        symptoms={["purple elephants"]}
        conditions={[]}
        message="Unable to predict conditions at this time"
        onReset={vi.fn()}
      />
    );

    expect(
      screen.getByText("Unable to predict conditions at this time")
    ).toBeInTheDocument();
  });

  it("calls onReset when 'Check again' is clicked", async () => {
    const user = userEvent.setup();
    const onReset = vi.fn();
    render(
      <ResultsView
        symptoms={["fever"]}
        conditions={[{ condition: "Flu", confidence: 50 }]}
        message={null}
        onReset={onReset}
      />
    );

    await user.click(screen.getByRole("button", { name: /check again/i }));
    expect(onReset).toHaveBeenCalled();
  });
});
