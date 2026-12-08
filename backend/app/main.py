from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="RepoMind API")

# Allow requests from our React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# now i will write a fun to parse the github url and i will extract the owner and the repo
#advanced url parser for github urls that can handle different formats
from urllib.parse import urlparse

def parse_github_url(url: str):
    url = url.strip()

    parsed_url = urlparse(url)

    if parsed_url.scheme not in ["http", "https"]:
        return None

    if parsed_url.netloc not in ["github.com", "www.github.com"]:
        return None

    parts = parsed_url.path.strip("/").split("/")

    if len(parts) != 2:
        return None

    owner, repo = parts

    if repo.endswith(".git"):
        repo = repo[:-4]

    if not owner or not repo:
        return None

    return {
        "owner": owner,
        "repo": repo
    }


@app.get("/")
def home():
    return {"message": "RepoMind API is running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/hello")
def hello():
    return {"message": "Hello from RepoMind API!"}

@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"user_id": user_id, "message": "User Found"}

@app.get("/search")
def search(keyword: str):
    return {"keyword": keyword, "message": "Search request received"}

@app.get("/parse_repo")
def parse_repo(url: str):
    result = parse_github_url(url)
    if result is None:
        return {"error": "Invalid GitHub repository URL"}
    return result