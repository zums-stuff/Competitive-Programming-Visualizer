const API_URL = "http://localhost:8000";

export const getExecutionTrace = async (code, inputText) => {
  const response = await fetch(`${API_URL}/run-trace`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ code, input_text: inputText }),
  });

  if (!response.ok) {
    throw new Error("Error en la ejecución del servidor");
  }

  return await response.json();
};
