from pathlib import Path
from server.blocker_resolution_engine import BlockerResolutionEngine
import datetime

repo_root = Path(r"C:\Docs\cameron1_Gemini")
engine = BlockerResolutionEngine(repo_root)
blockers = engine.get_stale_blockers()
print(f"Found {len(blockers)} blockers.")

if blockers:
    blocker = blockers[0]
    print(f"Synthesizing proposal for: {blocker['name']}")
    proposal_path = engine.synthesize_resolution_proposal(blocker)
    print(f"Proposal created at: {proposal_path}")
