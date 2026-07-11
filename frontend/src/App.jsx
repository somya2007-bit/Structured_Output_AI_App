import { useState } from "react";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState(null);
  const [loading, setLoading] = useState(false);

  async function askAI() {
    setLoading(true);

    const response = await fetch(
      `http://127.0.0.1:8000/ask?question=${question}`
    );

    const data = await response.json();

    setAnswer(data);
    setLoading(false);
  }

  return (
    <div>
      <h1>Structured Output AI Assistant</h1>

      <input
        type="text"
        placeholder="write your query..."
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
      />

      <button onClick={askAI}>
        Ask AI
      </button>

      {loading && <p>Thinking...</p>}

      {answer && (
        <div className="answer-box">
          <h2>{answer.topic}</h2>

          <p>{answer.summary}</p>

          <h3>Key Points</h3>
          <ul>
            {answer.key_points.map((point, index) => (
              <li key={index}>{point}</li>
            ))}
          </ul>

          <h3>Examples</h3>
          <ul>
            {answer.examples.map((example, index) => (
              <li key={index}>{example}</li>
            ))}
          </ul>

          <p>
            Difficulty: {answer.difficulty}
          </p>
        </div>
      )}
    </div>
  );
}

export default App;