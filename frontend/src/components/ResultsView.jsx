import jsPDF from "jspdf";

export default function ResultsView({ symptoms, conditions, message, onReset }) {
  const hasResults = conditions && conditions.length > 0;

  // A plain JSON download isn't something a non-technical patient can
  // actually read, so this builds a short, readable PDF report instead -
  // the same information, laid out like the on-screen results.
  function handleSave() {
    const doc = new jsPDF();
    const pageWidth = doc.internal.pageSize.getWidth();
    const marginX = 20;
    const contentWidth = pageWidth - marginX * 2;
    let y = 22;

    doc.setFont("helvetica", "bold");
    doc.setFontSize(20);
    doc.setTextColor(21, 128, 61); // --color-primary-dark
    doc.text("WellSense AI", marginX, y);

    y += 7;
    doc.setFont("helvetica", "normal");
    doc.setFontSize(11);
    doc.setTextColor(91, 107, 97); // --color-muted
    doc.text("Patient Symptom Checker - Results", marginX, y);

    y += 5;
    doc.setDrawColor(219, 232, 222); // --color-border
    doc.line(marginX, y, pageWidth - marginX, y);

    y += 9;
    doc.setFontSize(10);
    doc.setTextColor(28, 43, 34); // --color-text
    doc.text(`Generated: ${new Date().toLocaleString()}`, marginX, y);

    y += 7;
    const symptomLines = doc.splitTextToSize(
      `Symptoms reported: ${symptoms.join(", ")}`,
      contentWidth
    );
    doc.text(symptomLines, marginX, y);
    y += symptomLines.length * 5 + 8;

    doc.setFont("helvetica", "bold");
    doc.setFontSize(13);
    doc.text("Predicted conditions", marginX, y);
    y += 9;

    conditions.forEach((c, i) => {
      doc.setFont("helvetica", "bold");
      doc.setFontSize(12);
      doc.setTextColor(28, 43, 34);
      doc.text(c.condition, marginX, y);
      const nameWidth = doc.getTextWidth(c.condition);

      if (i === 0) {
        doc.setFontSize(8);
        doc.setTextColor(161, 98, 7); // --color-accent-dark
        doc.text("MOST LIKELY", marginX + nameWidth + 5, y);
      }

      doc.setFont("helvetica", "normal");
      doc.setFontSize(10);
      doc.setTextColor(91, 107, 97); // --color-muted
      doc.text(`${c.confidence}% confidence`, pageWidth - marginX, y, {
        align: "right",
      });

      y += 5;
      doc.setFillColor(237, 244, 239); // --confidence-bar-track background
      doc.roundedRect(marginX, y, contentWidth, 4, 2, 2, "F");
      const fillWidth = Math.max(3, (Math.min(c.confidence, 100) / 100) * contentWidth);
      doc.setFillColor(22, 163, 74); // --color-primary
      doc.roundedRect(marginX, y, fillWidth, 4, 2, 2, "F");

      y += 11;
    });

    doc.save(`symptom-check-${Date.now()}.pdf`);
  }

  return (
    <section className="results-view">
      <h2>Your results</h2>
      <p className="hint">
        Based on: <strong>{symptoms.join(", ")}</strong>
      </p>

      {hasResults ? (
        <>
          <ul className="condition-list">
            {conditions.map((c, i) => (
              <li key={c.condition} className="condition-card">
                <div className="condition-top-row">
                  <div className="condition-name">{c.condition}</div>
                  {i === 0 && <span className="badge-most-likely">Most likely</span>}
                </div>
                <div className="confidence-bar-track">
                  <div
                    className="confidence-bar-fill"
                    style={{ width: `${Math.min(c.confidence, 100)}%` }}
                  />
                </div>
                <div className="confidence-label">{c.confidence}% confidence</div>
              </li>
            ))}
          </ul>
          <button type="button" className="secondary-button" onClick={handleSave}>
            Save as PDF
          </button>
        </>
      ) : (
        <p className="empty-state" role="alert">
          {message || "Unable to predict conditions at this time"}
        </p>
      )}

      <button type="button" className="primary-button" onClick={onReset}>
        Check again
      </button>
    </section>
  );
}
