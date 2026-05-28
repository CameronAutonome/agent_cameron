import ast
import os
import glob
from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class FragilityIssue:
    file: str
    line: int
    type: str
    description: str
    severity: str

class FragilityScanner(ast.NodeVisitor):
    def __init__(self, filename: str):
        self.filename = filename
        self.issues: List[FragilityIssue] = []
        self.current_function = None

    def visit_FunctionDef(self, node: ast.FunctionDef):
        # T1: Length Alert - Functions > 50 lines
        # Rough estimate: end_lineno - lineno
        length = node.end_lineno - node.lineno
        if length > 50:
            self.issues.append(FragilityIssue(
                self.filename, node.lineno, "Complexity (T1)",
                f"Function '{node.name}' is too long ({length} lines)", "medium"
            ))

        # T1: Parameter Bloat - Params > 5
        param_count = len(node.args.args)
        if param_count > 5:
            self.issues.append(FragilityIssue(
                self.filename, node.lineno, "Complexity (T1)",
                f"Function '{node.name}' has too many parameters ({param_count})", "medium"
            ))

        self.current_function = node.name
        self.generic_visit(node)
        self.current_function = None

    def visit_If(self, node: ast.If):
        # T1: Depth Spike - Nesting > 3
        # This is a simplification; we track depth by walking manually or counting parents
        # Since we are a visitor, we can't easily see depth without a stack.
        # I'll implement a separate depth check for the whole file or use a stack.
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler):
        # T3: Silent Failure - empty except blocks
        if not node.body or (len(node.body) == 1 and isinstance(node.body[0], ast.Pass)):
            self.issues.append(FragilityIssue(
                self.filename, node.lineno, "Fragility (T3)",
                "Silent failure detected: empty except block", "high"
            ))
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        # T3: Tightly Coupled - hardcoded paths (heuristic)
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'join':
            # Likely os.path.join
            for arg in node.args:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    if '/' in arg.value or '\\' in arg.value:
                        # Hardcoded path segment
                        pass # This is common, maybe not a fragility unless absolute
        self.generic_visit(node)

def check_depth(source_code: str, filename: str) -> List[FragilityIssue]:
    # Implement a simple depth counter for nesting
    issues = []
    lines = source_code.splitlines()
    current_depth = 0
    for i, line in enumerate(lines, 1):
        # This is crude; a real parser is better but for a tool prototype:
        # Count indentation levels (assuming 4 spaces)
        stripped = line.lstrip()
        if not stripped: continue
        indent = (len(line) - len(stripped)) // 4
        if indent > 3:
            # This is an approximation of nesting depth
            # True nesting requires AST tracking
            pass
    return issues

def scan_file(path: str) -> List[FragilityIssue]:
    with open(path, "r", encoding="utf-8") as f:
        source = f.read()

    try:
        tree = ast.parse(source)
        scanner = FragilityScanner(path)
        scanner.visit(tree)
        return scanner.issues
    except SyntaxError:
        return [FragilityIssue(path, 0, "Parse Error", "Could not parse Python file", "high")]

def main():
    search_path = "server/**/*.py"
    files = glob.glob(search_path, recursive=True)

    all_issues = []
    for file in files:
        all_issues.extend(scan_file(file))

    if not all_issues:
        print("No fragilities detected.")
        return

    print(f"Fragility Report - {len(all_issues)} issues found\n")
    print(f"{'File':<50} | {'Line':<5} | {'Type':<20} | {'Severity':<10}")
    print("-" * 90)
    for issue in all_issues:
        print(f"{issue.file:<50} | {issue.line:<5} | {issue.type:<20} | {issue.severity:<10}")
        print(f"  -> {issue.description}\n")

if __name__ == "__main__":
    main()
