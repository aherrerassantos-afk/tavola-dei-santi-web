import json
import urllib.request
import urllib.error

API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0NzJlYzM0Yi04ZmRmLTQyOWEtODQ2ZC00MGRjNjk0ZjUzZWMiLCJpc3MiOiJuOG4iLCJhdWQiOiJwdWJsaWMtYXBpIiwianRpIjoiMjk4MjYzM2QtOTkyYy00YzhjLWJiM2UtYWYxZTNmYWY1MDJjIiwiaWF0IjoxNzgxODgxNjkwfQ.Jl2P-n8D6b8EJh0TSzHsMqffuVnmEQRXxtN2lo2rhOc"
CREATE_URL = "https://aherreras.app.n8n.cloud/api/v1/workflows"

def inject():
    # Load backup
    with open('n8n_workflow_backup.json', 'r') as f:
        workflow = json.load(f)
    
    # 1. Update name
    workflow['name'] = "Marketing Team Blueprint v2.8.0 (Tavola Update)"
    
    # 2. Modify "2 Brand Context" dataTable node to include Tavola
    for node in workflow['nodes']:
        if node['name'] == '2 Brand Context' and node['type'] == 'n8n-nodes-base.dataTable':
            if 'parameters' not in node:
                node['parameters'] = {}
            if 'data' not in node['parameters']:
                node['parameters']['data'] = []
            
            tavola_row = {
                "brand_id": "tavola_dei_santi",
                "brand_name": "Tavola dei Santi",
                "tone_of_voice": "Elegante, autorevole, premium, incentrato sulla dieta mediterranea DOP.",
                "target_audience": "Colombia (Bogotà, Medellín). Elite gastronomica.",
                "creds": {
                    "ig_id": "[IN_ATTESA_DI_CREAZIONE]",
                    "fb_id": "[IN_ATTESA_DI_CREAZIONE]",
                    "github_repo": "aherrerassantos-afk/tavola-dei-santi-web"
                }
            }
            # Append to data table
            # Usually in n8n dataTable, data is a list of dicts. We'll try to append.
            if isinstance(node['parameters'].get('data'), list):
                node['parameters']['data'].append(tavola_row)
            elif isinstance(node['parameters'].get('tableData'), list):
                node['parameters']['tableData'].append(tavola_row)

    # Note: Complex node wiring (like injecting the Switch and new AI Agent) 
    # programmatically on a 150-node Langchain workflow is extremely unsafe 
    # without n8n visual validation. 
    # We will create the new v2.8.0 workflow as a safety copy.

    # Keep only bare minimum properties for n8n API
    allowed_keys = ['name', 'nodes', 'connections']
    clean_workflow = {k: v for k, v in workflow.items() if k in allowed_keys}
    clean_workflow['settings'] = {}

    data = json.dumps(clean_workflow).encode('utf-8')
    req = urllib.request.Request(CREATE_URL, data=data, headers={
        "X-N8N-API-KEY": API_KEY,
        "Accept": "application/json",
        "Content-Type": "application/json"
    }, method='POST')

    try:
        with urllib.request.urlopen(req) as response:
            res_data = response.read().decode('utf-8')
            new_workflow = json.loads(res_data)
            print(f"SUCCESS! New Workflow created with ID: {new_workflow.get('id')}")
    except urllib.error.HTTPError as e:
        print(f"FAILED to create new workflow: {e.code} - {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"FAILED: {e}")

if __name__ == '__main__':
    inject()
