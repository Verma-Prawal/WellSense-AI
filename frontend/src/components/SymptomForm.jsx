import { useState } from "react";
import { SYMPTOM_OPTIONS } from "../symptomOptions";

export default function SymptomForm({ onSubmit, isLoading }) {
  const [selected, setSelected] = useState([]);
  const [otherText, setOtherText] = useState("");
  const [error, setError] = useState("");

  function toggleSymptom(symptom) {
    setSelected((prev) =>
      prev.includes(symptom)
        ? prev.filter((s) => s !== symptom)
        : [...prev, symptom]
    );
  }

  function handleSubmit(e) {
    e.preventDefault();

    const extra = otherText
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);
    const allSymptoms = [...selected, ...extra];

    if (allSymptoms.length === 0) {
      setError("Please enter at least one symptom");
      return;
    }

    setError("");
    onSubmit(allSymptoms);
  }

  return (
    <form className="symptom-form" onSubmit={handleSubmit}>
      <h2>What symptoms are you experiencing?</h2>
      <p className="hint">Select any that apply, or add your own below.</p>

      <div className="chip-grid" role="group" aria-label="Common symptoms">
        {SYMPTOM_OPTIONS.map((symptom) => {
          const active = selected.includes(symptom);
          return (
            <button
              type="button"
              key={symptom}
              className={`chip${active ? " chip-active" : ""}`}
              aria-pressed={active}
              onClick={() => toggleSymptom(symptom)}
            >
              {symptom}
            </button>
          );
        })}
      </div>

      <label className="other-label" htmlFor="other-symptoms">
        Please enter the Symptom
      </label>
      <input
        id="other-symptoms"
        type="text"
        value={otherText}
        onChange={(e) => setOtherText(e.target.value)}
      />

      {error && (
        <p className="form-error" role="alert">
          {error}
        </p>
      )}

      <button type="submit" className="primary-button" disabled={isLoading}>
        {isLoading ? "Checking..." : "Check symptoms"}
      </button>
    </form>
  );
}
