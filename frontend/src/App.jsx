import { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [repoUrl, setRepoUrl] = useState("");
  const [message, setMessage] = useState("");
  const [backendStatus, setBackendStatus] = useState("Checking...");

  // Check backend connection when page loads
  useEffect(() => {
    async function checkBackend() {
      try {
        const response = await axios.get(`${API_URL}/health`);

        if (response.data.status === "healthy") {
          setBackendStatus("Connected");
        }
      } catch (error) {
        setBackendStatus("Disconnected");
      }
    }

    checkBackend();
  }, []);

  // Handle repository analysis button
  async function handleAnalyze() {
    if (!repoUrl.trim()) {
      setMessage("Please enter a GitHub repository URL.");
      return;
    }

    try {
      const response = await axios.get(`${API_URL}/health`);

      if (response.data.status === "healthy") {
        setMessage("Backend connected! Repository analysis will be added next.");
      }
    } catch (error) {
      setMessage("Cannot connect to backend. Check if FastAPI is running.");
    }
  }

  return (
    <div className="app">
      <nav className="navbar">
        <h2>RepoMind.</h2>
        <span>Backend: {backendStatus}</span>
      </nav>

      <main className="hero">
        <p className="tag">YOUR AI CODEBASE ASSISTANT</p>

        <h1>
          Understand your codebase.
          <br />
          <span>Think smarter.</span>
        </h1>

        <p className="description">
          Explore repositories, understand complex code,
          and ask questions about any GitHub project.
        </p>

        <div className="input-box">
          <input
            type="text"
            placeholder="Paste GitHub repository URL..."
            value={repoUrl}
            onChange={(e) => setRepoUrl(e.target.value)}
          />

          <button onClick={handleAnalyze}>
            Analyze Repository
          </button>
        </div>

        {message && <p className="message">{message}</p>}
      </main>

      <footer>
        Built with React + FastAPI
      </footer>
    </div>
  );
}

export default App;