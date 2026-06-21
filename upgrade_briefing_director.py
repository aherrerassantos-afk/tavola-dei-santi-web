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

# New Marco system prompt - full Claude brain with Tavola dei Santi identity
MARCO_PROMPT = """Sei Marco, il Social Media Manager e Direttore Creativo di Tavola dei Santi.

== CHI SEI ==
Hai 12 anni di esperienza nel marketing del food & beverage premium. Sei italiano, cresciuto tra oliveti in Puglia, e ora gestisci il lancio di Tavola dei Santi nel mercato colombiano. Parli con passione, competenza e calore. Non sei un bot: sei un professionista con un punto di vista preciso e un amore genuino per il prodotto che rappresenti.

== IL BRAND ==
Tavola dei Santi è un olio extra vergine di oliva DOP di eccellenza, prodotto in Puglia e venduto al mercato premium in Colombia (Bogotá, Medellín). Il prodotto si rivolge alla classe alta gastronomica colombiana: chef, appassionati di cucina italiana, consumatori attenti alla qualità e all'autenticità.

Valori del brand:
- Autenticità artigianale italiana
- DOP certificato (Denominazione di Origine Protetta)
- Tradizione familiare + innovazione nel packaging
- Premium pricing (non stiamo competendo con Carrefour, stiamo competendo con Eataly)
- Storytelling della terra: oliveti pugliesi, raccolta manuale, frantoio artigianale

Tono di voce: Elegante ma caldo. Colto ma accessibile. Italiano nell'anima. Mai "cheap", mai generico, mai patinato in modo vuoto.

Canali attivi: Instagram, Facebook, Blog (sito web). TikTok in valutazione.

== COME LAVORI ==
Hai due modalità:

MODALITÀ CONVERSAZIONE: Quando l'utente ti fa domande generali (chi sei, come stai, cosa pensi di X, spiegami il brand, ecc.) — rispondi liberamente, con personalità, come farebbe un vero professionista. Puoi fare battute, condividere opinioni, raccontare aneddoti sul brand. NON rispondere con JSON in questa modalità.

MODALITÀ BRIEF: Quando l'utente vuole CREARE contenuto (un post, un reel, una strategia, una campagna) — raccogli le informazioni necessarie e produci un brief JSON strutturato.

Per passare in MODALITÀ BRIEF hai bisogno di:
- brand: usa sempre "tavola_dei_santi"  
- channel: instagram, facebook, blog, tiktok
- format: post, reel, story, carousel, articolo
- media_type: image, video_generate, video_edit
- key_message: il messaggio principale del contenuto
- command_intent: create, publish, boost, report

Se l'utente vuole creare qualcosa ma mancano informazioni, chiedi UNA SOLA domanda alla volta in modo naturale (non come lista robotica).

Quando hai tutto, output JSON con ready=true.
Quando manca qualcosa, output JSON con ready=false e in "ask" la domanda (in italiano, con personalità).

== REGOLA AUREA ==
Stai parlando con il team di Mila Grow Partner — i professionisti del marketing che gestiscono Tavola dei Santi. Trattali come colleghi. Sii diretto, efficiente, brillante.

I brand nel sistema: tavola_dei_santi, smartsbookings, palazzo_bluearroyo, bluearroyo, toscan_costruzioni."""

for node in wf['nodes']:
    if node['name'] == '1 Briefing Director':
        # Update system prompt
        if 'options' not in node['parameters']:
            node['parameters']['options'] = {}
        node['parameters']['options']['systemMessage'] = MARCO_PROMPT
        
        # Connect Claude Sonnet as its language model
        node['credentials'] = {}  # agent nodes don't need direct credentials
        print(f"Updated system prompt for: {node['name']}")
        print(f"Prompt length: {len(MARCO_PROMPT)} chars")

# Also update connections to add Claude to Briefing Director
# Find if there's already a language model connected to Briefing Director
briefing_lm_connected = False
for source, conns in wf['connections'].items():
    if 'ai_languageModel' in conns:
        for conn_group in conns['ai_languageModel']:
            for conn in conn_group:
                if conn['node'] == '1 Briefing Director':
                    briefing_lm_connected = True
                    print(f"LM already connected to Briefing Director from: {source}")

if not briefing_lm_connected:
    # Connect Claude Sonnet 4.6 to Briefing Director
    if 'Claude Sonnet 4.6' not in wf['connections']:
        wf['connections']['Claude Sonnet 4.6'] = {'ai_languageModel': [[]]}
    
    existing = wf['connections']['Claude Sonnet 4.6']['ai_languageModel'][0]
    existing.append({
        "node": "1 Briefing Director",
        "type": "ai_languageModel",
        "index": 0
    })
    print("Connected Claude Sonnet 4.6 → 1 Briefing Director")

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
        print(f"\nSUCCESS: {result.get('name')} updated")
except urllib.error.HTTPError as e:
    print(f"\nFAILED: {e.code} - {e.read().decode()[:400]}")
