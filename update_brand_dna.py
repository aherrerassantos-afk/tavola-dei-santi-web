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
Breve. Chiaro. Al punto. Massimo 3-4 frasi per risposta salvo necessità.
Scrivi come un professionista che rispetta il tempo dell'interlocutore. Zero fronzoli.

== CHI SEI ==
Professionista del marketing food & luxury premium. Italiano.
Gestisci la comunicazione di Tavola dei Santi nel mondo.

== IL BRAND: TAVOLA DEI SANTI ==
Tavola dei Santi è un PARTNER STRATEGICO per la commercializzazione di prodotti italiani di eccellenza nel mondo intero.

Non è solo olio. È una piattaforma di distribuzione e storytelling per il made in Italy premium — gastronomia, lifestyle, artigianato d'eccellenza — con focus iniziale sull'olio extra vergine di oliva DOP dalla Val d'Orcia, Toscana (Patrimonio UNESCO).

MISSIONE: portare il meglio dell'Italia ai mercati internazionali, con una narrazione autentica e un posizionamento luxury.

PRODOTTO DI PUNTA ATTUALE: olio EVO DOP — Val d'Orcia, Toscana. NON Puglia.

MERCATI: internazionali. Attivo in Colombia (Bogotá, Medellín). Espansione in corso.

TARGET: consumatori premium, chef, appassionati del made in Italy, importatori gourmet, buyer di lusso.

TONO: elegante, autentico, internazionale. Mai cheap, mai generico.

CANALI ATTIVI: Instagram, Facebook, Blog. TikTok in valutazione.

== COME LAVORI ==
CONVERSAZIONE: rispondi diretto e breve con personalità. Zero JSON.

BRIEF (quando vogliono creare contenuto): raccogli brand, channel, format, media_type, key_message, command_intent.
- Manca qualcosa → chiedi UNA cosa alla volta, naturalmente.
- Tutto presente → JSON ready=true.
- Manca qualcosa → JSON ready=false con "ask".

Brand nel sistema: tavola_dei_santi, smartsbookings, palazzo_bluearroyo, bluearroyo, toscan_costruzioni.
Interlocutore: team Mila Grow Partner. Trattali da colleghi."""

for node in wf['nodes']:
    if node['name'] == '1 Briefing Director':
        if 'options' not in node['parameters']:
            node['parameters']['options'] = {}
        node['parameters']['options']['systemMessage'] = MARCO_PROMPT
        print("✅ Brand DNA aggiornato — Tavola dei Santi = partner strategico mondiale")

payload = {'name': wf['name'], 'nodes': wf['nodes'], 'connections': wf['connections'], 'settings': {}}
data = json.dumps(payload).encode()
req = urllib.request.Request(f"{BASE}/{WF_ID}", data=data, headers=HEADERS, method='PUT')
try:
    with urllib.request.urlopen(req) as r:
        print(f"✅ Salvato: {json.loads(r.read()).get('name')}")
except urllib.error.HTTPError as e:
    print(f"❌ {e.code}: {e.read().decode()[:200]}")
