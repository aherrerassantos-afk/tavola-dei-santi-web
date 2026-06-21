import json
import urllib.request
import urllib.error

API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0NzJlYzM0Yi04ZmRmLTQyOWEtODQ2ZC00MGRjNjk0ZjUzZWMiLCJpc3MiOiJuOG4iLCJhdWQiOiJwdWJsaWMtYXBpIiwianRpIjoiMjk4MjYzM2QtOTkyYy00YzhjLWJiM2UtYWYxZTNmYWY1MDJjIiwiaWF0IjoxNzgxODgxNjkwfQ.Jl2P-n8D6b8EJh0TSzHsMqffuVnmEQRXxtN2lo2rhOc"
BASE = "https://aherreras.app.n8n.cloud/api/v1/workflows"
HEADERS = {"X-N8N-API-KEY": API_KEY, "Content-Type": "application/json", "Accept": "application/json"}

WF_ID = "mZuQfe4pv0Gu1szz"

# GET
req = urllib.request.Request(f"{BASE}/{WF_ID}", headers=HEADERS)
with urllib.request.urlopen(req) as r:
    wf = json.loads(r.read())

# Fix the node
for node in wf['nodes']:
    if node['name'] == '6b.2 Video Status':
        node['parameters']['authentication'] = 'none'
        node.pop('credentials', None)
        print("Node fixed in memory")

# Inspect settings to find what keys are allowed
print("Settings keys:", list(wf.get('settings', {}).keys()))

# Build minimal payload - strip settings sub-fields one by one
settings = wf.get('settings', {})
# Try with empty settings first
payload = {
    'name': wf['name'],
    'nodes': wf['nodes'],
    'connections': wf['connections'],
    'settings': {}
}

data = json.dumps(payload).encode()
req = urllib.request.Request(f"{BASE}/{WF_ID}", data=data, headers=HEADERS, method='PUT')
try:
    with urllib.request.urlopen(req) as r:
        print("SUCCESS with empty settings")
except urllib.error.HTTPError as e:
    err = e.read().decode()
    print(f"FAILED with empty settings: {e.code} - {err[:200]}")
    
    # Try with original settings but keep only known-good keys
    allowed_settings = {}
    for key in ['saveManualExecutions', 'callerPolicy', 'errorWorkflow', 'timezone']:
        if key in settings:
            allowed_settings[key] = settings[key]
    
    payload['settings'] = allowed_settings
    data = json.dumps(payload).encode()
    req = urllib.request.Request(f"{BASE}/{WF_ID}", data=data, headers=HEADERS, method='PUT')
    try:
        with urllib.request.urlopen(req) as r:
            print("SUCCESS with filtered settings")
    except urllib.error.HTTPError as e2:
        print(f"FAILED with filtered settings: {e2.code} - {e2.read().decode()[:200]}")
