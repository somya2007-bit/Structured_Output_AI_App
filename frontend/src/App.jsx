import { useState } from "react";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [outputFormat, setOutputFormat] = useState("json");
  const [answer, setAnswer] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function askAI() {
    if (!question.trim()) {
      setError("Please enter a question.");
      return;
    }

    setLoading(true);
    setError("");
    setAnswer(null);

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/ask?question=${encodeURIComponent(
          question
        )}&output_format=${outputFormat}`
      );

      if (!response.ok) {
        throw new Error("Something went wrong.");
      }

      const data = await response.json();

      if (data.error) {
        setError(data.error);
        return;
      }

      setAnswer(data);
    } catch (error) {
      setError("Unable to connect to the AI backend.");
    } finally {
      setLoading(false);
    }
  }

  function downloadCSV() {
    if (!answer || !answer.csv_data) {
      return;
    }

    const blob = new Blob(
      [answer.csv_data],
      { type: "text/csv" }
    );

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");
    link.href = url;
    link.download = "structured_output.csv";

    document.body.appendChild(link);
    link.click();

    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  return (
    <div className="app">
      <h1>Structured Output AI Assistant</h1>

      <input
        type="text"
        placeholder="Write your query..."
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
      />

      <div className="format-section">
        <label>Output Format:</label>

        <select
          value={outputFormat}
          onChange={(e) => setOutputFormat(e.target.value)}
        >
          <option value="json">JSON</option>
          <option value="table">Table</option>
          <option value="csv">CSV</option>
        </select>
      </div>

      <button onClick={askAI}>
        Generate
      </button>

      {loading && <p>Thinking...</p>}

      {error && <p className="error">{error}</p>}

      {answer && (
        <div className="answer-box">

          <h2>Structured Data</h2>

          {outputFormat === "json" && (
            <pre>
              {JSON.stringify(answer.data, null, 2)}
            </pre>
          )}

          {outputFormat === "table" && (
            <div className="table-container">
              {answer.data && answer.data.length > 0 && (
                <table>
                  <thead>
                    <tr>
                      {Object.keys(answer.data[0]).map((key) => (
                        <th key={key}>{key}</th>
                      ))}
                    </tr>
                  </thead>

                  <tbody>
                    {answer.data.map((item, index) => (
                      <tr key={index}>
                        {Object.keys(answer.data[0]).map((key) => (
                          <td key={key}>
                            {Array.isArray(item[key])
                              ? item[key].join(", ")
                              : typeof item[key] === "object" &&
                                item[key] !== null
                              ? JSON.stringify(item[key])
                              : item[key]}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          )}

          {outputFormat === "csv" && (
            <>
              <pre>
                {answer.csv_data}
              </pre>

              <button onClick={downloadCSV}>
                Download CSV
              </button>
            </>
          )}

        </div>
      )}
    </div>
  );
}

export default App;