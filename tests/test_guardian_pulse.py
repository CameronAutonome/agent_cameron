import pytest
import shutil
from pathlib import Path
import tempfile
from server.guardian_pulse import GuardianPulse

def test_guardian_pulse_detects_fragility():
    # 1. Setup environment
    tmp_dir = Path(tempfile.mkdtemp())
    (tmp_dir / "server").mkdir(parents=True)
    (tmp_dir / "agents").mkdir(parents=True)

    # 2. Create a "Fragile" file (Silent Failure - High Severity)
    fragile_code = """
def broken_function():
    try:
        print("doing something")
    except:
        pass # Silent failure!
"""
    fragile_file = tmp_dir / "server" / "fragile_code.py"
    fragile_file.write_text(fragile_code)

    # Initialize Pulse
    pulse = GuardianPulse(tmp_dir)

    # Execute Scan
    results = pulse.scan_system_health()

    # Assertions
    print(f"Score: {results['score']}, Status: {results['status']}")
    assert results['score'] < 100, "Score should be deducted for high severity issue"
    assert any(issue.severity == "high" for issue in results['issues'])
    assert results['status'] != "Healthy"

    # Test remediation trigger
    rems = pulse.trigger_remediation(results)
    assert len(rems) > 0, "Should have triggered a remediation task for high severity issue"
    assert "Refactor fragile code" in rems[0]

    shutil.rmtree(tmp_dir)

if __name__ == "__main__":
    try:
        test_guardian_pulse_detects_fragility()
        print("Pulse Test Passed: System autonomously detected fragility and triggered remediation.")
    except Exception as e:
        print(f"Pulse Test Failed: {e}")
        import traceback
        traceback.print_exc()
