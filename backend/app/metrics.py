"""
Prometheus metrics for the symptom-checker API.

These are real counters/histograms updated on every request - not
sample/seed data - so the Grafana dashboard that reads them reflects
actual usage. The two ML-specific metrics (confidence distribution and
predictions-by-condition) exist to catch model drift: if the confidence
distribution drifts downward over time, or one condition starts
dominating predictions, that's visible here before it's visible
anywhere else.
"""

from prometheus_client import Counter, Histogram

HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests received",
    ["method", "path", "status_code"],
)

HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
)

PREDICT_REQUESTS_TOTAL = Counter(
    "predict_requests_total",
    "Total /predict requests, by outcome",
    ["outcome"],  # "matched" | "no_match" | "validation_error"
)

PREDICTION_CONFIDENCE = Histogram(
    "prediction_confidence_percent",
    "Confidence score (0-100) of the top predicted condition",
    buckets=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
)

PREDICTIONS_BY_CONDITION_TOTAL = Counter(
    "predictions_by_condition_total",
    "Total times each condition was returned as the top prediction",
    ["condition"],
)
