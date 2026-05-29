import os
import re
import json
from pathlib import Path

REPO_ROOT = Path('.').resolve()
EXTENSIONS = {'.py', '.js', '.jsx'}
SENSITIVE_DIRS = {'node_modules', '.venv', '.git', '__pycache__', '.pytest_cache'}

def get_files():
    all_files = []
    for root, dirs, files in os.walk(REPO_ROOT):
        dirs[:] = [d for d in dirs if d not in SENSITIVE_DIRS]
        for file in files:
            if any(file.endswith(ext) for ext in EXTENSIONS):
                all_files.append(Path(root) / file)
    return all_files

def extract_metadata(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
    except Exception:
        return None
    
    # Basic regex for imports and definitions
    imports = re.findall(r'^(?:from\s+(\S+)\s+import|import\s+(\S+))', content, re.MULTILINE)
    classes = re.findall(r'^class\s+([a-zA-Z_][a-zA-Z0-9_]*)', content, re.MULTILINE)
    funcs = re.findall(r'^def\s+([a-zA-Z_][a-zA-Z0-9_]*)', content, re.MULTILINE)
    endpoints = re.findall(r'@app\.(get|post|put|delete)\(\"([^\"]+)\"', content)

    # Flatten imports
    flat_imports = [i[0] or i[1] for i in imports]
    
    return {
        'path': str(file_path.relative_to(REPO_ROOT)),
        'imports': flat_imports,
        'classes': classes,
        'functions': funcs,
        'endpoints': [f'{method} {path}' for method, path in endpoints]
    }

def build_graph():
    files = get_files()
    graph = {'nodes': {}, 'edges': []}
    
    for f in files:
        meta = extract_metadata(f)
        if meta is None: continue
        node_id = meta['path']
        graph['nodes'][node_id] = meta
        
        for imp in meta['imports']:
            graph['edges'].append({'from': node_id, 'to': imp, 'type': 'import'})
            
    return graph

if __name__ == '__main__':
    world_model = build_graph()
    output_path = REPO_ROOT / 'memory' / 'world_model.json'
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(world_model, f, indent=2)
    print(f'World Model successfully generated at {output_path}')
