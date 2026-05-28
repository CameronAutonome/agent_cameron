"""
Sandbox Validator (v1.0)
Strictly follows the 1-Pixel Rule: Verify in scratch/ before core deployment.
"""
import sys
import ast

def check_syntax(file_path):
    """Performs a static analysis check on the provided Python file."""
    try:
        with open(file_path, 'r') as f:
            source = f.read()
        ast.parse(source)
        print(f"[✓] Syntax check passed: {file_path}")
        return True
    except SyntaxError as e:
        print(f"[!] Syntax error in {file_path}: {e}")
        return False
    except Exception as e:
        print(f"[!] Validation failed: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python sandbox_validator.py <file_path>")
        sys.exit(1)
    
    target = sys.argv[1]
    success = check_syntax(target)
    sys.exit(0 if success else 1)