import httpx
import base64
from urllib.parse import quote
from fastapi import FastAPI,HTTPException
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


#use github public api to get the repo info and return it as json

@app.get("/repo_info")
async def repo_info(url: str):

    result = parse_github_url(url)

    if result is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid GitHub repository URL"
        )

    owner=result["owner"]
    repo=result["repo"]

    github_url=f"https://api.github.com/repos/{owner}/{repo}"

    async with httpx.AsyncClient(timeout=15) as client:

        response = await client.get(github_url)

    if response.status_code==404:
        raise HTTPException(
            status_code=404,
            detail="Repository not found"
        )

    if response.status_code == 403:
        raise HTTPException(
            status_code=403,
            detail="GitHub API rate limit exceeded or access denied"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="GitHub API request failed"
        )

    data = response.json()

    return {
    "name": data["name"],
    "full_name": data["full_name"],
    "description": data.get("description") or "No description provided",
    "html_url": data["html_url"],
    "stars": data["stargazers_count"],
    "forks": data["forks_count"],
    "language": data.get("language") or "Unknown",
    "default_branch": data["default_branch"],
    "created_at": data["created_at"],
    "updated_at": data["updated_at"]
}


@app.get("/repo_tree")
async def repo_tree(url: str):

    # Step 1: Extract owner and repo from GitHub URL
    result = parse_github_url(url)

    if result is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid GitHub repository URL"
        )

    owner = result["owner"]
    repo = result["repo"]

    # Step 2: Fetch repository metadata to get default branch
    repo_api_url = f"https://api.github.com/repos/{owner}/{repo}"

    try:
        async with httpx.AsyncClient(timeout=15) as client:

            repo_response = await client.get(repo_api_url)

            if repo_response.status_code == 404:
                raise HTTPException(
                    status_code=404,
                    detail="Repository not found"
                )

            if repo_response.status_code == 403:
                raise HTTPException(
                    status_code=403,
                    detail="GitHub API rate limit exceeded or access denied"
                )

            if repo_response.status_code != 200:
                raise HTTPException(
                    status_code=502,
                    detail="GitHub API request failed"
                )

            repo_data = repo_response.json()

            # Get the default branch
            branch = repo_data["default_branch"]

            # Step 3: Construct Git Trees API URL
            tree_url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"

            # Step 4: Fetch the complete repository tree
            tree_response = await client.get(tree_url)

            if tree_response.status_code == 404:
                raise HTTPException(
                    status_code=404,
                    detail="Repository tree or branch not found"
                )

            if tree_response.status_code == 403:
                raise HTTPException(
                    status_code=403,
                    detail="GitHub API rate limit exceeded or access denied"
                )

            if tree_response.status_code != 200:
                raise HTTPException(
                    status_code=502,
                    detail="Unable to fetch repository tree"
                )

            # Step 5: Convert JSON response into Python dictionary
            tree_data = tree_response.json()

            # Step 6: Extract files and folders
            tree = tree_data["tree"]
            
            source_extensions = (
                ".py", ".js", ".jsx", ".ts", ".tsx",
                ".java", ".cpp", ".c", ".h", ".hpp",
                ".go", ".rs", ".php", ".rb"
            )
            
            ignored_dirs = {
                "node_modules",
                "venv",
                "__pycache__",
                ".git",
                "dist",
                "build"
            }

            source_files = []
            
            for item in tree:
            
                if item["type"] != "blob":
                    continue
            
                path = item["path"]
            
                if not path.endswith(source_extensions):
                    continue
            
                parts = path.split("/")
            
                if any(folder in ignored_dirs for folder in parts[:-1]):
                    continue
            
                source_files.append(path)
        
            
            return {
                "repository": repo_data["full_name"],
                "branch": branch,
                "total_items": len(tree),
                "total_source_files": len(source_files),
                "truncated": tree_data["truncated"],
                "source_files": source_files,
                "tree": tree
            }

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="GitHub API request timed out"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to GitHub"
        )

    # a new endpoint to get the content of a file in a github repo using the github api

@app.get("/repo_file")
async def repo_file(url: str, path: str):

    # Step 1:Extract owner and repo
    result = parse_github_url(url)

    if result is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid GitHub repository URL"
        )

    owner = result["owner"]
    repo = result["repo"]

    # Step 2: Fetch repository metadata
    repo_api_url = f"https://api.github.com/repos/{owner}/{repo}"

    try:
        async with httpx.AsyncClient(timeout=15) as client:

            repo_response = await client.get(repo_api_url)

            if repo_response.status_code == 404:
                raise HTTPException(404, "Repository not found")

            if repo_response.status_code == 403:
                raise HTTPException(403, "GitHub API rate limit exceeded or access denied")

            if repo_response.status_code != 200:
                raise HTTPException(502, "GitHub API request failed")

            repo_data = repo_response.json()

            branch = repo_data["default_branch"]

            # Step 3:Construct Contents API URL
            encoded_path = quote(path, safe="/")
            encoded_branch = quote(branch, safe="")

            file_url = (
                f"https://api.github.com/repos/{owner}/{repo}"
                f"/contents/{encoded_path}?ref={encoded_branch}"
            )

            # Step 4: Fetch file information
            file_response = await client.get(file_url)

            if file_response.status_code == 404:
                raise HTTPException(404, "File not found")

            if file_response.status_code == 403:
                raise HTTPException(403, "GitHub API rate limit exceeded or access denied")

            if file_response.status_code != 200:
                raise HTTPException(502, "Unable to fetch file")

            file_data = file_response.json()

            if file_data.get("type") != "file":
                raise HTTPException(400, "The requested path is not a file")

            if file_data.get("encoding") != "base64" or not file_data.get("content"):
                raise HTTPException(413, "File content unavailable through this API response")

            # Step 5: Decode Base64 content
            content = base64.b64decode(file_data["content"]).decode("utf-8")

            return {
                "repository": repo_data["full_name"],
                "file_name": file_data["name"],
                "path": file_data["path"],
                "content": content
            }

    except httpx.TimeoutException:
        raise HTTPException(504, "GitHub API request timed out")

    except httpx.RequestError:
        raise HTTPException(502, "Unable to connect to GitHub")

    except UnicodeDecodeError:
        raise HTTPException(415, "File is not valid UTF-8 text")

