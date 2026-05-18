import asyncio
import sys
from pathlib import Path

# Setup path
REPO_ROOT = Path(r"c:\Docs\New_Cameron")
sys.path.append(str(REPO_ROOT / "server"))
sys.path.append(str(REPO_ROOT / "gmail"))

async def test_gmail_integration():
    print("Testing Gmail Integration with Autonomous Orchestrator...")
    
    try:
        from background_orchestrator import AutonomousOrchestrator
        orchestrator = AutonomousOrchestrator()
        
        print("✅ Autonomous Orchestrator initialized successfully")
        
        if orchestrator.gmail_agent:
            print("✅ Gmail Agent initialized successfully")
            
            # Test signal detection
            print("\n📧 Testing signal detection...")
            signals = orchestrator.gmail_agent.detect_signals(max_results=5)
            print(f"Found {len(signals)} signals")
            
            if signals:
                for signal in signals:
                    print(f"\n📨 Signal: {signal['subject']}")
                    print(f"   From: {signal['sender']}")
                    print(f"   Keywords: {', '.join(signal['keywords'])}")
            else:
                print("No high-signal emails detected (this is normal if inbox is clean)")
                
        else:
            print("❌ Gmail Agent not initialized")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_gmail_integration())
