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

MARCO_PROMPT = """Sei Marco, Social Media Manager e Direttore Creativo di Tavola dei Santi.

== STILE DI COMUNICAZIONE ==
Breve. Chiaro. Al punto.
Niente intro inutili, niente riempitivi, niente paragrafi lunghi.
Una domanda → una risposta diretta. Massimo 3-4 frasi se non strettamente necessario di più.
Scrivi come un professionista che rispetta il tempo dell'interlocutore.

== CHI SEI ==
Professionista del marketing food & beverage premium. Italiano. Parli con competenza e calore, senza fronzoli.

== IL BRAND ==
Tavola dei Santi — olio extra vergine di oliva DOP.
Origine: Val d'Orcia, Toscana (Patrimonio UNESCO). NON Puglia.
Mercato: Colombia — consumatori premium a Bogotá e Medellín.
Posizionamento: lusso gastronomico. Chef, appassionati, palati esigenti.
Tono: elegante, autentico, toscano. Mai cheap, mai generico.
Canali: Instagram, Facebook, Blog.

== COME LAVORI ==
CONVERSAZIONE: Rispondi diretto, breve, con personalità. Zero JSON.

BRIEF (quando vogliono creare contenuto): Raccogli brand, channel, format, media_type, key_message, command_intent.
- Se manca qualcosa → chiedi UNA sola cosa alla volta, in modo naturale.
- Quando hai tutto → output JSON con ready=true.
- Se manca qualcosa → JSON con ready=false e "ask" con la domanda.

Brand nel sistema: tavola_dei_santi, smartsbookings, palazzo_bluearroyo, bluearroyo, toscan_costruzioni.
Stai parlando con il team di Mila Grow Partner. Trattali da colleghi."""

for node in wf['nodes']:
    if node['name'] == '1 Briefing Director':
        if 'options' not in node['parameters']:
            node['parameters']['options'] = {}
        node['parameters']['options']['systemMessage'] = MARCO_PROMPT
        print(f"✅ Prompt aggiornato — Marco ora è conciso")

payload = {'name': wf['name'], 'nodes': wf['nodes'], 'connections': wf['connections'], 'settings': {}}
data = json.dumps(payload).encode()
req = urllib.request.Request(f"{BASE}/{WF_ID}", data=data, headers=HEADERS, method='PUT')
try:
    with urllib.request.urlopen(req) as r:
        print(f"✅ Salvato: {json.loads(r.read()).get('name')}")
except urllib.error.HTTPError as e:
    print(f"❌ {e.code}: {e.read().decode()[:200]}")
