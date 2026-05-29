import json
from pathlib import Path
from collections import Counter

def summarize():
    json_path = Path('memory/world_model.json')
    if not json_path.exists():
        print('World model JSON not found.')
        return

    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    nodes = data['nodes']
    edges = data['edges']

    # Calculate centrality (how many things import this node)
    centrality = Counter()
    for edge in edges:
        centrality[edge['to']] += 1

    top_hubs = centrality.most_common(5)

    # Extract all endpoints
    all_endpoints = []
    for node in nodes.values():
        all_endpoints.extend(node.get('endpoints', []))

    summary = [
        '# 🌍 World Model: Strategic Architectural Map',
        f'\\n## 📊 System Statistics\\n- Total Entities (Nodes): {len(nodes)}',
        f'- Total Dependencies (Edges): {len(edges)}',
        f'- Total API Endpoints: {len(all_endpoints)}',
        '\\n## 🚀 Core Hubs (Most Depended-Upon Files)',
        'These files are the critical infrastructure of the system. Changes here have the highest impact.'
    ]

    for node, count in top_hubs:
        summary.append(f'- `{node}`: {count} incoming dependencies')

    summary.append('\\n## 🔌 API Surface (Backend Contracts)')
    if all_endpoints:
        for ep in sorted(all_endpoints):
            summary.append(f'- {ep}')
    else:
        summary.append('No endpoints detected.')

    summary.append('\\n## 🧬 Component Breakdown')
    for category in ['server', 'dashboard', 'tools', 'evolutions']:
        category_files = [path for path in nodes if path.startswith(category)]
        summary.append(f'\\n### {category.capitalize()}\\n- {len(category_files)} files')

    with open('memory/world_model_summary.md', 'w', encoding='utf-8') as f:
        f.write('\\n'.join(summary))
    print('World Model Summary successfully generated at memory/world_model_summary.md')

if __name__ == '__main__':
    summarize()