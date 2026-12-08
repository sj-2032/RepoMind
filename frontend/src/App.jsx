import { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [repoUrl, setRepoUrl] = useState("");
  const [message, setMessage] = useState("");
  const [backendStatus, setBackendStatus] = useState("Checking...");
  const[repoData, setRepoData] = useState(null);
  const[loading, setLoading] = useState(false);
  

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

  // Handle repository analysis button(updated)
  
async function handleAnalyze() {
  if (!repoUrl.trim()) {
    setMessage("Please enter a GitHub repository URL.");
    return;
  }

  setLoading(true);
  setMessage("");
  setRepoData(null);

  try {
    const response = await axios.get(`${API_URL}/parse_repo`, {
      params: {
        url: repoUrl
      }
    });

    if (response.data.error) {
      setMessage(response.data.error);
    } else {
      setRepoData(response.data);
      setMessage("Repository URL parsed successfully!");
    }

  } catch (error) {
    setMessage("Something went wrong. Please check your backend.");
  } finally {
    setLoading(false);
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

          <button onClick={handleAnalyze} disabled={loading}>
            {loading ? "Processing..." : "Analyze Repository"}
          </button>
        </div>

        {loading && <p>Processing repository...</p>}

        {message && <p className="message">{message}</p>}

        {repoData && (
         <div>
          <h3>Repository Details</h3>
          <p>Owner: {repoData.owner}</p>
          <p>Repository: {repoData.repo}</p>
        </div>
         )}
      </main>

      <footer>
        Built with React + FastAPI
      </footer>
    </div>
    
  );
}

export default App;