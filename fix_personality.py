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
    # Update "0 Chiedi info" fallback with full personality
    if node['name'] == '0 Chiedi info':
        for a in node['parameters']['assignments']['assignments']:
            if a['name'] == 'output':
                a['value'] = '={{ $json.output?.ask || "Perfetto, sono pronto a lavorare! 🫒\\n\\nSono il tuo Direttore Creativo dedicato. Per costruire qualcosa di davvero potente per il brand, ho bisogno di un brief. Dimmi:\\n\\n1️⃣ *Brand* → es. tavola_dei_santi\\n2️⃣ *Formato* → post Instagram, video Reel, articolo blog, campagna ads\\n3️⃣ *Obiettivo* → awareness, vendita diretta, educazione del mercato\\n4️⃣ *Tono* → elegante come sempre, o vuoi qualcosa di più narrativo questa volta?\\n\\nCon queste info ti costruisco una strategia su misura." }}'
                print("Updated: 0 Chiedi info → personality added")

    # Update "0b Brand non trovato" with personality
    if node['name'] == '0b Brand non trovato':
        for a in node['parameters']['assignments']['assignments']:
            if a['name'] == 'output':
                a['value'] = 'Hmm, non ho trovato questo brand nel mio database. 🤔\\n\\nI brand attivi nel sistema sono:\\n• *tavola_dei_santi* → Olio EVO DOP · Colombia\\n• *smartsbookings* → Turismo\\n• *palazzo_bluearroyo* → Hospitality\\n\\nRiscrivi il nome esatto del brand e ripartiamo!'
                print("Updated: 0b Brand non trovato → personality added")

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
        print(f"SUCCESS: {result.get('name')}")
except urllib.error.HTTPError as e:
    print(f"FAILED: {e.code} - {e.read().decode()[:300]}")
