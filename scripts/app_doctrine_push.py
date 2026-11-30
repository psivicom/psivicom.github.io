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
if resp.status_code != 201:
    print("Failed to get installation token. Composting.")
    exit(1)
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

# Check if there are any local commits ahead of origin/main
diff_result = subprocess.run(["git", "rev-list", "--count", "origin/main..HEAD"], capture_output=True, text=True)
if diff_result.returncode != 0 or int(diff_result.stdout.strip()) == 0:
    print("No local commits to push. Composting cycle.")
    exit(0)

subprocess.run(["git", "checkout", "-b", branch], check=True)
subprocess.run(["git", "push", "-u", "origin", branch], check=True)

# Open PR
pr_payload = {
    "title": f"🧠 [WENDY] Sovereign Crystallization: {branch}",
    "body": "Strictly additive state updates via App Doctrine. Zero scaffolding.",
    "head": branch,
    "base": "main"
}
pr_resp = requests.post("https://api.github.com/repos/psivicom/psivicom.github.io/pulls", json=pr_payload, headers=headers)

print(f"PR opened: {pr_resp.json().get('html_url', 'Failed to get URL')}")
