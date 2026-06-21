import json
import urllib.request
import urllib.error

API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0NzJlYzM0Yi04ZmRmLTQyOWEtODQ2ZC00MGRjNjk0ZjUzZWMiLCJpc3MiOiJuOG4iLCJhdWQiOiJwdWJsaWMtYXBpIiwianRpIjoiMjk4MjYzM2QtOTkyYy00YzhjLWJiM2UtYWYxZTNmYWY1MDJjIiwiaWF0IjoxNzgxODgxNjkwfQ.Jl2P-n8D6b8EJh0TSzHsMqffuVnmEQRXxtN2lo2rhOc"
BASE = "https://aherreras.app.n8n.cloud/api/v1/workflows"
HEADERS = {"X-N8N-API-KEY": API_KEY, "Content-Type": "application/json", "Accept": "application/json"}

def get_workflow(wf_id):
    req = urllib.request.Request(f"{BASE}/{wf_id}", headers=HEADERS)
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

def put_workflow(wf_id, payload):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(f"{BASE}/{wf_id}", data=data, headers=HEADERS, method='PUT')
    try:
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read()), None
    except urllib.error.HTTPError as e:
        return None, f"{e.code}: {e.read().decode()[:300]}"

def fix_auth_node(wf_id, node_name):
    """Fix node that has authentication set but no credentials by switching auth to 'none'"""
    wf = get_workflow(wf_id)
    fixed = False
    for node in wf['nodes']:
        if node['name'] == node_name:
            if node.get('parameters', {}).get('authentication') == 'genericCredentialType':
                node['parameters']['authentication'] = 'none'
                # remove any credential reference if present
                node.pop('credentials', None)
                fixed = True
                print(f"  Fixed node: {node_name} (auth → none)")
    if not fixed:
        print(f"  Node '{node_name}' not found or already fixed.")
        return

    # Keep only allowed keys for PUT
    allowed = ['name', 'nodes', 'connections', 'settings']
    payload = {k: v for k, v in wf.items() if k in allowed}
    payload['settings'] = payload.get('settings', {})

    result, err = put_workflow(wf_id, payload)
    if err:
        print(f"  PUT failed: {err}")
    else:
        print(f"  Workflow {wf_id} saved OK.")

print("=== Fixing v2.7.0 (mZuQfe4pv0Gu1szz) ===")
fix_auth_node("mZuQfe4pv0Gu1szz", "6b.2 Video Status")

print("\n=== Fixing v2.8.0 (aykZRZP6luwjC73V) ===")
fix_auth_node("aykZRZP6luwjC73V", "6b.2 Video Status")

print("\nDone.")
