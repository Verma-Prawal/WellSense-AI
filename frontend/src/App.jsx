import { useState } from "react";
import SymptomForm from "./components/SymptomForm";
import ResultsView from "./components/ResultsView";
import { predictConditions, ApiError } from "./api";
import "./App.css";

function App() {
  const [view, setView] = useState("form"); // "form" | "results"
  const [isLoading, setIsLoading] = useState(false);
  const [submitError, setSubmitError] = useState("");
  const [result, setResult] = useState(null); // { symptoms, conditions, message }

  async function handleSubmit(symptoms) {
    setIsLoading(true);
    setSubmitError("");
    try {
      const data = await predictConditions(symptoms);
      setResult({ symptoms, conditions: data.conditions, message: data.message });
      setView("results");
    } catch (err) {
      if (err instanceof ApiError) {
        setSubmitError(err.message);
      } else {
        setSubmitError("Something went wrong. Please try again.");
      }
    } finally {
      setIsLoading(false);
    }
  }

  function handleReset() {
    setResult(null);
    setSubmitError("");
    setView("form");
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="app-logo" aria-hidden="true">
          <svg width="52" height="46" viewBox="0 0 24 24" fill="none">
            <path
              d="M4.56 12 7.92 12 10.08 14.64 11.76 5.76 13.2 16.8 14.64 11.28 16.08 11.28 17.52 9.12 18.96 7.2"
              stroke="#ffffff"
              strokeWidth="2.6"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <circle cx="18.96" cy="7.2" r="1.3" fill="#ffffff" />
          </svg>
        </div>
        <h1>WellSense AI</h1>
        <p>Patient Symptom Checker</p>
      </header>

      <main className="app-main">
        {view === "form" && (
          <>
            <SymptomForm onSubmit={handleSubmit} isLoading={isLoading} />
            {submitError && (
              <p className="form-error" role="alert">
                {submitError}
              </p>
            )}
          </>
        )}

        {view === "results" && result && (
          <ResultsView
            symptoms={result.symptoms}
            conditions={result.conditions}
            message={result.message}
            onReset={handleReset}
          />
        )}
      </main>
    </div>
  );
}

export default App;
