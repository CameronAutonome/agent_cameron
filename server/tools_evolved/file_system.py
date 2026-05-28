import os
import json
from typing import Any, Dict, Union

def file_system(path: str, content: Union[str, Dict, Any] = None) -> Dict[str, Any]:
    """
    Provides a safe interface for reading and writing files to the local file system.
    
    Args:
        path (str): The relative or absolute path to the file.
        content (Union[str, Dict, Any], optional): The content to write to the file. 
                                                   If provided, the function performs a write.
                                                   If None, the function performs a read.
    
    Returns:
        Dict[str, Any]: A result dictionary containing 'status' (success/error) and 
                        either 'data' (for reads) or 'message' (for writes).
    """
    try:
        # Ensure the directory exists if we are writing
        if content is not None:
            directory = os.path.dirname(path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
            
            # Handle dictionary/list content by converting to JSON string
            if isinstance(content, (dict, list)):
                write_data = json.dumps(content, indent=2)
            else:
                write_data = str(content)
                
            with open(path, 'w', encoding='utf-8') as f:
                f.write(write_data)
            
            return {
                "status": "success",
                "message": f"Successfully wrote content to {path}"
            }
        
        # Read operation
        else:
            if not os.path.exists(path):
                return {
                    "status": "error",
                    "message": f"File not found: {path}"
                }
                
            with open(path, 'r', encoding='utf-8') as f:
                data = f.read()
                
            return {
                "status": "success",
                "data": data
            }
            
    except Exception as e:
        return {
            "status": "error",
            "message": f"An unexpected error occurred: {str(e)}"
        }