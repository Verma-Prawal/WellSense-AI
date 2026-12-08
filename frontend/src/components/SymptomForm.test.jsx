import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import SymptomForm from "./SymptomForm";

describe("SymptomForm", () => {
  it("shows a validation error and does not submit when no symptoms are given", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn();
    render(<SymptomForm onSubmit={onSubmit} isLoading={false} />);

    await user.click(screen.getByRole("button", { name: /check symptoms/i }));

    expect(
      await screen.findByText("Please enter at least one symptom")
    ).toBeInTheDocument();
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("submits the selected symptom chips", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn();
    render(<SymptomForm onSubmit={onSubmit} isLoading={false} />);

    await user.click(screen.getByRole("button", { name: "fever" }));
    await user.click(screen.getByRole("button", { name: "cough" }));
    await user.click(screen.getByRole("button", { name: /check symptoms/i }));

    expect(onSubmit).toHaveBeenCalledWith(["fever", "cough"]);
  });

  it("includes free-text 'other symptoms' input, split on commas", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn();
    render(<SymptomForm onSubmit={onSubmit} isLoading={false} />);

    await user.type(
      screen.getByLabelText(/please enter the symptom/i),
      "blurred vision, ringing in ears"
    );
    await user.click(screen.getByRole("button", { name: /check symptoms/i }));

    expect(onSubmit).toHaveBeenCalledWith(["blurred vision", "ringing in ears"]);
  });

  it("disables the submit button while loading", () => {
    render(<SymptomForm onSubmit={vi.fn()} isLoading={true} />);
    expect(screen.getByRole("button", { name: /checking/i })).toBeDisabled();
  });
});
