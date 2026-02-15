
import sys
import os
import json
import subprocess
import re

# Add the 'agents' directory to the path so we can import modules if needed
# But better to use subprocess for clean execution environment
# Actually, let's use the classes directly for better control

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from agents.test_analyzer import TestAnalyzer
    from agents.test_fixer import TestFixer
except ImportError:
    # Fallback for running from parent directory
    sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'smart_runner_test'))
    from agents.test_analyzer import TestAnalyzer
    from agents.test_fixer import TestFixer

def parse_json_output(output):
    """Extract JSON list from text that might contain markdown"""
    try:
        # Try direct parsing
        return json.loads(output)
    except json.JSONDecodeError:
        # Look for code blocks
        match = re.search(r'```json\s*(\[.*?\])\s*```', output, re.DOTALL)
        if match:
            return json.loads(match.group(1))
        
        # Look for any list structure
        match = re.search(r'(\[.*?\])', output, re.DOTALL)
        if match:
            return json.loads(match.group(1))
            
    return None

def run_tests(test_files):
    """Run pytest on the given files and return (success, output)"""
    if not test_files:
        return True, "No tests to run."
        
    print(f"Running tests: {', '.join(test_files)}")
    
    cmd = [sys.executable, "-m", "pytest"] + test_files
    try:
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True,
            check=False
        )
        return result.returncode == 0, result.stdout + "\n" + result.stderr
    except Exception as e:
        return False, str(e)

def main():
    print("🤖 Smart Test Runner Agent Initialized...")
    
    # 1. Analyze Changes
    print("\n🔍 Analyzing changes...")
    analyzer = TestAnalyzer()
    analysis_result = analyzer.analyze_changes()
    
    # Check for text errors
    if isinstance(analysis_result, str) and (analysis_result.startswith("Error") or analysis_result == "No changes detected."):
        print(f"Analysis Stopped: {analysis_result}")
        return

    # Parse list of tests
    test_files = parse_json_output(analysis_result)
    
    if not test_files:
        print(f"Could not parse test list from analyzer output:\n{analysis_result}")
        return

    if len(test_files) == 0:
        print("✅ No relevant tests found for current changes.")
        return

    print(f"📋 Identified {len(test_files)} relevant test files.")

    # 2. Run Tests
    success, output = run_tests(test_files)
    
    if success:
        print("\n✅ All tests passed!")
        # Create success marker for pre-commit hook
        try:
            with open("/tmp/smart-test-default-tests-passed", "w") as f:
                f.write("passed")
        except:
            pass
    else:
        print("\n❌ Tests Failed!")
        print("Output snippet:")
        print("\n".join(output.splitlines()[-10:])) # Show last 10 lines
        
        # 3. Fix Tests
        print("\n🔧 Diagnosing failure with Test Fixer Agent...")
        fixer = TestFixer()
        # Ensure we pass the first failing test or relevant info
        # For simplicity, passing the first test file in the list and full output
        # A better approach would be to parse pytest output to find the exact failing file
        
        # Simple extraction of failing test file from pytest output
        failing_file = test_files[0] 
        # (This is a simplification; ideally we'd parse the output)
        
        fix_suggestion = fixer.fix_test(failing_file, output)
        
        print("\n💡 Suggested Fix:")
        print("-" * 40)
        print(fix_suggestion)
        print("-" * 40)

if __name__ == "__main__":
    main()
