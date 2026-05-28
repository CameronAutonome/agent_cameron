import os

file_path = "server/background_orchestrator.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

old_block = '        self.prompt_evolver = PromptEvolutionEngine(REPO_ROOT, self.ollama, self.run_store)\n        # Using your default model from app.py logic\n        self.ollama = OllamaClient(\n            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),\n            model=os.getenv("OLLAMA_MODEL", "gemma4:31b-cloud")\n        )'
new_block = '        # Using your default model from app.py logic\n        self.ollama = OllamaClient(\n            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),\n            model=os.getenv("OLLAMA_MODEL", "gemma4:31b-cloud")\n        )\n        self.prompt_evolver = PromptEvolutionEngine(REPO_ROOT, self.ollama, self.run_store)'

if old_block in content:
    new_content = content.replace(old_block, new_block)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(new_content)
    print("Successfully patched server/background_orchestrator.py")
else:
    print("Error: Old block not found. Check indentation/content.")