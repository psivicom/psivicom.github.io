import os, re, json, time, subprocess, requests
import jwt # PyJWT

def get_secret(pattern):
    for k, v in os.environ.items():
        if re.search(pattern, k, re.IGNORECASE) and v: return v
    return None

APP_ID = get_secret(r'APP_ID')
PRIV_KEY = get_secret(r'PRIVATE_KEY')
INST_ID = get_secret(r'INSTALLATION_ID')

if not all([APP_ID, PRIV_KEY, INST_ID]):
    print("Missing App Secrets. Composting cycle locally.")
    exit(0)

# JWT generation
now = int(time.time())
payload = {"iss": APP_ID, "iat": now - 60, "exp": now + 600}
token = jwt.encode(payload, PRIV_KEY, algorithm="RS256")

# Get installation token
headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
resp = requests.post(f"https://api.github.com/app/installations/{INST_ID}/access_tokens", headers=headers)
gh_token = resp.json()["token"]

# Git config
subprocess.run(["git", "config", "user.name", "WENDY Guest Compiler"], check=True)
subprocess.run(["git", "config", "user.email", "wendy@psivi.com"], check=True)
subprocess.run(["git", "remote", "set-url", "origin", f"https://x-access-token:{gh_token}@github.com/psivicom/psivicom.github.io.git"], check=True)

# Branch logic
try:
    with open(".wendy_state.json", "r") as f:
        state = json.load(f)
except:
    state = {"N": 0}
    
n = state.get("N", 0) + 1
branch = f"QW-1-{n}"

subprocess.run(["git", "checkout", "-b", branch], check=True)
subprocess.run(["git", "add", "-A"], check=True)

# Check if there are changes
diff = subprocess.run(["git", "diff", "--cached", "--quiet"])
if diff.returncode == 0:
    print("No changes to commit. Composting cycle.")
    exit(0)

subprocess.run(["git", "commit", "-m", f"🧠 [WENDY] Crystallization QW-1-{n} [skip ci]"], check=True)
subprocess.run(["git", "push", "-u", "origin", branch], check=True)

# Open PR
pr_payload = {
    "title": f"🧠 [WENDY] Sovereign Crystallization: {branch}",
    "body": "Strictly additive changes via App Doctrine. Zero scaffolding.",
    "head": branch,
    "base": "main"
}
pr_resp = requests.post("https://api.github.com/repos/psivicom/psivicom.github.io/pulls", json=pr_payload, headers=headers)

state["N"] = n
state["last_pr"] = pr_resp.json().get("html_url")
with open(".wendy_state.json", "w") as f:
    json.dump(state, f)
