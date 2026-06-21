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

for node in wf['nodes']:
    # Fix "0b Brand non trovato" to include tavola_dei_santi
    if node['name'] == '0b Brand non trovato':
        for a in node['parameters']['assignments']['assignments']:
            if a['name'] == 'output':
                a['value'] = 'Brand non trovato. Disponibili: smartsbookings, palazzo_bluearroyo, tavola_dei_santi.'
                print("Fixed: 0b Brand non trovato → added tavola_dei_santi")
    
    # Fix "0 Chiedi info" to have a safe fallback when output.ask is null
    if node['name'] == '0 Chiedi info':
        for a in node['parameters']['assignments']['assignments']:
            if a['name'] == 'output':
                a['value'] = '={{ $json.output?.ask || $json.output || "Per procedere ho bisogno di qualche dettaglio in più. Per quale brand stai lavorando e che tipo di contenuto vuoi creare?" }}'
                print("Fixed: 0 Chiedi info → safe fallback for null output.ask")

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
        print(f"SUCCESS: workflow updated → {result.get('name')}")
except urllib.error.HTTPError as e:
    print(f"FAILED: {e.code} - {e.read().decode()[:300]}")
