# core/file_reader.py
"""
Secure file reading utility for Cameron
"""

from pathlib import Path
from typing import Optional, Dict, Any

class FileReader:
    def __init__(self):
        self.base_path = Path.cwd()  # Project root
    
    def read_file(self, file_path: str, max_lines: Optional[int] = None) -> Dict[str, Any]:
        """Safely read a file and return content + metadata"""
        try:
            full_path = self.base_path / file_path
            
            # Security: prevent reading outside project
            if not str(full_path).startswith(str(self.base_path)):
                return {"success": False, "error": "Access denied: Path outside project"}
            
            if not full_path.exists():
                return {"success": False, "error": f"File not found: {file_path}"}
            
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            lines = content.splitlines()
            
            if max_lines and len(lines) > max_lines:
                preview = "\n".join(lines[:max_lines]) + f"\n... ({len(lines)-max_lines} more lines)"
            else:
                preview = content
            
            return {
                "success": True,
                "content": content,
                "preview": preview,
                "line_count": len(lines),
                "char_count": len(content),
                "file_name": full_path.name,
                "full_path": str(full_path)
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}

# Global instance
file_reader = FileReader()
