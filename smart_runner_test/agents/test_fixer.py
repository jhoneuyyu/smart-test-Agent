import sys
import os
import subprocess
import json

# Add parent directory to python path for importing utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from utils.mistral_client import MistralAgent

class TestFixer:
    def __init__(self):
        try:
            self.mistral = MistralAgent()
        except Exception as e:
            print(f"Error initializing MistralAgent: {e}")
            self.mistral = None

    def get_git_diff(self):
        try:
            # Capture diff of staged and unstaged changes
            # Note: This assumes run from project root or inside a git repo
            diff = subprocess.check_output(['git', 'diff', 'HEAD'], universal_newlines=True)
            return diff
        except subprocess.CalledProcessError:
            return "Error capturing git diff."
        except FileNotFoundError:
            return "Git not found or not a git repository."

    def read_file(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"Error reading file {file_path}: {e}"

    def fix_test(self, test_file, error_output):
        if not self.mistral:
            return "Mistral Client not initialized."

        diff = self.get_git_diff()
        test_content = self.read_file(test_file)

        skill_path = os.path.join(os.path.dirname(__file__), 'test_fixer.md')
        skill_content = self.read_file(skill_path)

        prompt = f"""
{skill_content}

## Context

**Failing Test File:** {test_file}
```python
{test_content}
```

**Error Output:**
```
{error_output}
```

**Recent Changes (Git Diff):**
```
{diff}
```

Please analyze the failure and suggest a fix as requested.
"""
        raw_response = self.mistral.generate_content(prompt)
        
        # Clean up markdown if present
        cleaned_response = raw_response.strip()
        if cleaned_response.startswith("```json"):
            cleaned_response = cleaned_response[7:]
        if cleaned_response.startswith("```"):
            cleaned_response = cleaned_response[3:]
        if cleaned_response.endswith("```"):
            cleaned_response = cleaned_response[:-3]
            
        try:
            return json.loads(cleaned_response.strip())
        except json.JSONDecodeError:
            print(f"Error parsing JSON from Fixer: {raw_response}")
            return None

    def apply_fix(self, fix_json):
        if not fix_json or not isinstance(fix_json, dict):
            return False, "Invalid fix JSON"
            
        file_path = fix_json.get("file_path")
        search_block = fix_json.get("search")
        replace_block = fix_json.get("replace")
        
        if not file_path or not search_block or replace_block is None:
             return False, "Missing required fields in fix JSON"

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if search_block not in content:
                # Try smarter search (ignoring whitespace differences)
                # For now, simplistic exact match
                return False, "Search block not found in file"
            
            new_content = content.replace(search_block, replace_block)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
                
            return True, f"Successfully patched {file_path}"
        except Exception as e:
            return False, f"Error applying fix: {e}"

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='Test Fixer Agent')
    parser.add_argument('--test_file', type=str, help='Path to the failing test file')
    parser.add_argument('--error', type=str, help='Error output or path to error log')
    
    args = parser.parse_args()
    
    fixer = TestFixer()
    
    if args.test_file and args.error:
        # Check if error is a file path, if so read it
        error_content = args.error
        if os.path.exists(args.error):
             with open(args.error, 'r') as f:
                 error_content = f.read()
        
        print(fixer.fix_test(args.test_file, error_content))
    else:
        print("Usage: python test_fixer.py --test_file <path> --error <output_or_file>")
