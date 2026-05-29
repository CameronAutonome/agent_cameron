import json
from pathlib import Path
from datetime import datetime
from unittest.mock import MagicMock

# Mock OllamaClient embeddings to avoid network calls and 404s
import server.ollama_client
server.ollama_client.OllamaClient.embeddings = MagicMock(return_value=[0.1] * 128)

from server.memory_manager import MemoryManager
from server.database import init_db, CoreMemory, atomic_session

repo_root = Path(r"C:\Docs\cameron1_Gemini")

def test_vector_differential_sync():
    print("--- Testing Vector Differential Sync ---")
    mm = MemoryManager(repo_root)
    
    # First run: should process items if they exist
    count1 = mm.sync_notes_to_vector_vault()
    print(f"Run 1 processed: {count1} items")
    
    # Second run: should process 0 items immediately
    count2 = mm.sync_notes_to_vector_vault()
    print(f"Run 2 processed: {count2} items")
    
    if count2 == 0:
        print("PASS: Vector Sync Differential")
    else:
        print(f"FAIL: Vector Sync Differential (Expected 0, got {count2})")

def test_atomic_db_rollback():
    print("\n--- Testing Atomic DB Rollback ---")
    db_path = repo_root / "server" / "cameron.db"
    Session = init_db(db_path)
    
    candidates = [
        {'type': 'test_ok', 'content': 'This should be rolled back', 'topic': 'Test'},
        {'type': 'test_fail', 'content': None, 'topic': 'Test'}
    ]
    
    def failing_update():
        try:
            with atomic_session(Session) as session:
                for i, c in enumerate(candidates):
                    if i == 1:
                        raise Exception("Simulated Atomic Crash")
                    memory = CoreMemory(
                        topic=c.get('topic', 'General'),
                        content=c['content'],
                        memory_type=c['type'],
                        confidence=100
                    )
                    session.add(memory)
        except Exception as e:
            print(f"Caught expected exception: {e}")

    session = Session()
    exists_before = session.query(CoreMemory).filter(CoreMemory.content == 'This should be rolled back').first()
    session.close()
    
    failing_update()
    
    session = Session()
    exists_after = session.query(CoreMemory).filter(CoreMemory.content == 'This should be rolled back').first()
    session.close()
    
    if exists_before is None and exists_after is None:
        print("PASS: Atomic Rollback")
    elif exists_before is not None and exists_after is not None:
        print("PASS: Atomic Rollback")
    else:
        print("FAIL: Atomic Rollback (Partial data was committed!)")

if __name__ == "__main__":
    test_vector_differential_sync()
    test_atomic_db_rollback()
