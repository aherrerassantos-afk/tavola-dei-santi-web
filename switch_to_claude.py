import json
import urllib.request
import urllib.error

API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0NzJlYzM0Yi04ZmRmLTQyOWEtODQ2ZC00MGRjNjk0ZjUzZWMiLCJpc3MiOiJuOG4iLCJhdWQiOiJwdWJsaWMtYXBpIiwianRpIjoiMjk4MjYzM2QtOTkyYy00YzhjLWJiM2UtYWYxZTNmYWY1MDJjIiwiaWF0IjoxNzgxODgxNjkwfQ.Jl2P-n8D6b8EJh0TSzHsMqffuVnmEQRXxtN2lo2rhOc"
BASE = "https://aherreras.app.n8n.cloud/api/v1/workflows"
HEADERS = {"X-N8N-API-KEY": API_KEY, "Content-Type": "application/json", "Accept": "application/json"}
WF_ID = "mZuQfe4pv0Gu1szz"

req = urllib.request.Request(f"{BASE}/{WF_ID}", headers=HEADERS)
with urllib.request.urlopen(req) as r:
    wf = json.loads(r.read())

# Find which agents Gemini 2.5 Flash feeds into
gemini_connections = wf['connections'].get('Gemini 2.5 Flash', {}).get('ai_languageModel', [[]])[0]
print("Gemini feeds into:", [c['node'] for c in gemini_connections])

# Move "1 Briefing Director" from Gemini to Claude
# 1. Remove from Gemini connections
new_gemini_conns = [c for c in gemini_connections if c['node'] != '1 Briefing Director']
wf['connections']['Gemini 2.5 Flash']['ai_languageModel'] = [new_gemini_conns]
print(f"Gemini now feeds: {[c['node'] for c in new_gemini_conns]}")

# 2. Add to Claude connections  
claude_conns = wf['connections'].get('Claude Sonnet 4.6', {}).get('ai_languageModel', [[]])[0]
claude_conns.append({
    "node": "1 Briefing Director",
    "type": "ai_languageModel",
    "index": 0
})
wf['connections']['Claude Sonnet 4.6']['ai_languageModel'] = [claude_conns]
print(f"Claude now feeds: {[c['node'] for c in claude_conns]}")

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
        result = json.loads(r.read())
        print(f"\n✅ SUCCESS: 1 Briefing Director → Claude Sonnet 4.6")
except urllib.error.HTTPError as e:
    print(f"\n❌ FAILED: {e.code} - {e.read().decode()[:400]}")
