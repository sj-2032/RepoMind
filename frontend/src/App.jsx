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
    const [infoResponse, treeResponse] = await Promise.all([
      axios.get(`${API_URL}/repo_info`, {
        params: { url: repoUrl }
      }),

      axios.get(`${API_URL}/repo_tree`, {
        params: { url: repoUrl }
      })
    ]);

    setRepoData({
      info: infoResponse.data,
      tree: treeResponse.data
    });

    setMessage("Repository analyzed successfully!");

  } catch (error) {
    const detail = error.response?.data?.detail;

    setMessage(detail || "Something went wrong. Please check your backend.");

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

       
         <form onSubmit={(e) => {
    e.preventDefault();
    handleAnalyze();
  }}
  className="input-box"
>
  <input
    type="text"
    placeholder="Paste GitHub repository URL..."
    value={repoUrl}
    onChange={(e) => setRepoUrl(e.target.value)}
  />

  <button type="submit" disabled={loading}>
    {loading ? "Processing..." : "Analyze Repository"}
  </button>
</form>



        {loading && <p>Processing repository...</p>}

        {message && <p className="message">{message}</p>}

       {repoData && (
         <div className="repo-details">

           <h3>{repoData.info.full_name}</h3>

           <p>{repoData.info.description}</p>

           <p>Stars: {repoData.info.stars}</p>

           <p>Forks: {repoData.info.forks}</p>

           <p>Language: {repoData.info.language}</p>

           <p>Default Branch: {repoData.info.default_branch}</p>

           <h3>Source Files</h3>

           <p>
             Total Source Files: {repoData.tree.total_source_files}
           </p>

           {repoData.tree.source_files.slice(0, 20).map((file) => (
             <p key={file}>{file}</p>
           ))}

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