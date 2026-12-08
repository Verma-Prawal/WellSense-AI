const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

/**
 * Calls the backend /predict endpoint.
 * Returns { conditions: [{condition, confidence}], message: string|null }.
 * Throws ApiError with the server's validation message on a 4xx response.
 */
export async function predictConditions(symptoms) {
  let response;
  try {
    response = await fetch(`${API_BASE}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ symptoms }),
    });
  } catch (networkError) {
    throw new ApiError(
      "Could not reach the WellSense AI service. Please try again shortly.",
      0
    );
  }

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new ApiError(data.detail || "Something went wrong.", response.status);
  }

  return data;
}
