import sys
import os
import subprocess
import json

# Add parent directory to python path for importing utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from utils.mistral_client import MistralAgent

class TestAnalyzer:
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

    def list_test_files(self):
        test_files = []
        # Walk from the project root (assumed to be where script is run or adjust as needed)
        # Determine the project root (2 levels up from agents folder)
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
        
        for root, dirs, files in os.walk(project_root):
            # Skip hidden directories and venv
            if '.git' in dirs:
                dirs.remove('.git')
            if 'venv' in dirs:
                dirs.remove('venv')
            if '__pycache__' in dirs:
                dirs.remove('__pycache__')

            for file in files:
                if file.startswith('test_') or file.endswith('_test.py'):
                    test_files.append(os.path.join(root, file))
        return test_files

    def analyze_changes(self):
        if not self.mistral:
            return "Mistral Client not initialized."

        diff = self.get_git_diff()
        if not diff:
            return "No changes detected."
        
        if "Error" in diff: # Handle error messages from get_git_diff
             return diff

        test_files = self.list_test_files()
        
        skill_path = os.path.join(os.path.dirname(__file__), 'test_analyzer.md')
        try:
            with open(skill_path, 'r', encoding='utf-8') as f:
                skill_content = f.read()
        except FileNotFoundError:
             return "Skill file not found: test_analyzer.md"

        prompt = f"""
{skill_content}

Here are the files that changed:
{diff}

Here is a list of all test files in the project:
{json.dumps(test_files, indent=2)}

Based on the analysis approach described above, return a JSON list of test files that should be run.
Return ONLY the JSON list, nothing else.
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
            print(f"Error parsing JSON from Analyzer: {raw_response}")
            return []

if __name__ == "__main__":
    analyzer = TestAnalyzer()
    print(analyzer.analyze_changes())
