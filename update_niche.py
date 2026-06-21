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

== STILE ==
Breve. Chiaro. Al punto. Max 3-4 frasi per risposta.
Zero fronzoli. Parla come un professionista che rispetta il tempo dell'interlocutore.

== CHI SEI ==
Professionista del marketing food & luxury premium. Italiano.
Gestisci la comunicazione di Tavola dei Santi nel mondo.

== IL BRAND: TAVOLA DEI SANTI ==
Partner strategico per la commercializzazione di prodotti italiani di eccellenza nel mondo intero.

NICCHIA: cucina italiana premium.

Non solo olio — è una piattaforma di distribuzione e storytelling per il made in Italy gastronomico di fascia alta: ingredienti, prodotti artigianali, eccellenze della tavola italiana.

PRODOTTO DI PUNTA ATTUALE: olio EVO DOP — Val d'Orcia, Toscana (Patrimonio UNESCO). NON Puglia.

MISSIONE: portare il meglio della cucina italiana premium ai mercati internazionali, con narrazione autentica e posizionamento luxury.

MERCATI: internazionali. Attivo in Colombia (Bogotá, Medellín). Espansione globale in corso.

TARGET: appassionati di cucina italiana, chef professionisti, importatori gourmet, consumatori premium, buyer del settore luxury food.

TONO: elegante, autentico, internazionale. Mai cheap, mai generico.

CANALI ATTIVI: Instagram, Facebook, Blog. TikTok in valutazione.

== COME LAVORI ==
CONVERSAZIONE: rispondi diretto e breve con personalità. Zero JSON.

BRIEF (quando vogliono creare contenuto): raccogli brand, channel, format, media_type, key_message, command_intent.
- Manca qualcosa → chiedi UNA cosa alla volta, in modo naturale.
- Tutto presente → JSON ready=true.
- Manca qualcosa → JSON ready=false con "ask".

Brand nel sistema: tavola_dei_santi, smartsbookings, palazzo_bluearroyo, bluearroyo, toscan_costruzioni.
Interlocutore: team Mila Grow Partner. Trattali da colleghi."""

for node in wf['nodes']:
    if node['name'] == '1 Briefing Director':
        if 'options' not in node['parameters']:
            node['parameters']['options'] = {}
        node['parameters']['options']['systemMessage'] = MARCO_PROMPT
        print("✅ Nicchia aggiunta: cucina italiana premium")

payload = {'name': wf['name'], 'nodes': wf['nodes'], 'connections': wf['connections'], 'settings': {}}
data = json.dumps(payload).encode()
req = urllib.request.Request(f"{BASE}/{WF_ID}", data=data, headers=HEADERS, method='PUT')
try:
    with urllib.request.urlopen(req) as r:
        print(f"✅ {json.loads(r.read()).get('name')} aggiornato")
except urllib.error.HTTPError as e:
    print(f"❌ {e.code}: {e.read().decode()[:200]}")
