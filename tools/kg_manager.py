import json
import os
import sys
from typing import List, Dict, Any

KG_PATH = "memory/knowledge_graph.json"

def load_kg():
    if not os.path.exists(KG_PATH):
        return {"entities": {}, "relations": []}
    with open(KG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_kg(kg):
    with open(KG_PATH, "w", encoding="utf-8") as f:
        json.dump(kg, f, indent=2)

def add_entity(entity_id: str, name: str, entity_type: str, description: str):
    kg = load_kg()
    kg["entities"][entity_id] = {
        "name": name,
        "type": entity_type,
        "description": description
    }
    save_kg(kg)
    print(f"Entity {entity_id} added.")

def add_relation(source: str, target: str, rel_type: str):
    kg = load_kg()
    # Ensure entities exist
    if source not in kg["entities"] or target not in kg["entities"]:
        print("Error: Both source and target must exist in entities.")
        return

    # Avoid duplicates
    if any(r == {"source": source, "target": target, "type": rel_type} for r in kg["relations"]):
        print("Relation already exists.")
        return

    kg["relations"].append({"source": source, "target": target, "type": rel_type})
    save_kg(kg)
    print(f"Relation {source} --({rel_type})--> {target} added.")

def analyze_ripple(entity_id: str):
    kg = load_kg()
    if entity_id not in kg["entities"]:
        print(f"Entity {entity_id} not found.")
        return

    entity = kg["entities"][entity_id]
    print(f"--- Ripple Analysis for {entity_id} ({entity['name']}) ---")

    # Forward relations (What this entity influences)
    print("\n[Outbound Influence]")
    outbounds = [r for r in kg["relations"] if r["source"] == entity_id]
    if not outbounds:
        print("No outbound influences.")
    for r in outbounds:
        target = kg["entities"].get(r["target"], {"name": "Unknown"})
        print(f"  --({r['type']})--> {r['target']} ({target['name']})")

    # Backward relations (What influences this entity)
    print("\n[Inbound Dependency]")
    inbounds = [r for r in kg["relations"] if r["target"] == entity_id]
    if not inbounds:
        print("No inbound dependencies.")
    for r in inbounds:
        source = kg["entities"].get(r["source"], {"name": "Unknown"})
        print(f"  --({r['type']})--> {r['source']} ({source['name']})")

def main():
    if len(sys.argv) < 2:
        print("Usage: python kg_manager.py [add_entity|add_relation|analyze_ripple] ...")
        return

    cmd = sys.argv[1]
    if cmd == "add_entity":
        # python kg_manager.py add_entity ID NAME TYPE DESC
        add_entity(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    elif cmd == "add_relation":
        # python kg_manager.py add_relation SOURCE TARGET TYPE
        add_relation(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "analyze_ripple":
        # python kg_manager.py analyze_ripple ID
        analyze_ripple(sys.argv[2])
    else:
        print("Unknown command.")

if __name__ == "__main__":
    main()
