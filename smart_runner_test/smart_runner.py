import sys
import os
import subprocess
import json
import time

# Add project root to path so we can import agents and utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from smart_runner_test.agents.test_analyzer import TestAnalyzer
    from smart_runner_test.agents.test_fixer import TestFixer
except ImportError:
    # Fallback if running from inside smart_runner_test
    try:
        from agents.test_analyzer import TestAnalyzer
        from agents.test_fixer import TestFixer
    except ImportError:
         print("Error: Could not import agents. Ensure you are running from the correct directory.")
         sys.exit(1)

def run_tests_individually(test_files):
    if not test_files:
        return {}
    
    failures = {}
    print(f"Running {len(test_files)} tests...")
    
    for test_file in test_files:
        print(f"Testing {test_file}...", end="", flush=True)
        
        # Check if file exists
        if not os.path.exists(test_file):
             print(f" ⚠️ File not found: {test_file}")
             continue

        try:
            # simple pytest run
            result = subprocess.run(
                ['pytest', test_file], 
                capture_output=True, 
                text=True
            )
            
            if result.returncode != 0:
                print(" ❌ Failed")
                failures[test_file] = result.stdout + "\n" + result.stderr
            else:
                print(" ✅ Passed")
                
        except FileNotFoundError:
            print(" ⚠️ pytest not found. Please install pytest.")
            return {}
        except Exception as e:
            print(f" ⚠️ Error running test: {e}")
            
    return failures

def main():
    print("🚀 Smart Test Runner Initialized")
    print("=================================")
    
    # 1. Analyze
    analyzer = TestAnalyzer()
    print("\n🔍 Analyzing git changes for relevant tests...")
    
    # Capture potential pure-string errors from analyzer (backward compat)
    analysis_result = analyzer.analyze_changes()
    
    if isinstance(analysis_result, str):
        print(f"Analysis returned a message: {analysis_result}")
        if "Error" in analysis_result or "No changes" in analysis_result:
            return
        # Try to parse strict string as JSON just in case
        try:
             test_files = json.loads(analysis_result)
        except:
             print("Could not parse analyzer output.")
             return
    else:
        test_files = analysis_result

    if not test_files:
        print("No relevant tests identified.")
        return

    print(f"📋 Identified {len(test_files)} relevant tests.")
    for tf in test_files:
        print(f"  - {tf}")
    
    # 2. Run
    print("\n▶️  Running tests...")
    failures = run_tests_individually(test_files)
    
    if not failures:
        print("\n🎉 All relevant tests passed!")
        return

    # 3. Fix
    print(f"\n🛠️  Found {len(failures)} failures. Attempting automated fixes...")
    
    fixer = TestFixer()
    
    for test_file, error_log in failures.items():
        print(f"\n-------------------------------------------")
        print(f"修复 Fixing {test_file}...")
        
        # Generate fix
        print("  Thinking...", end="\r")
        fix_json = fixer.fix_test(test_file, error_log)
        
        if not fix_json or not isinstance(fix_json, dict):
            print("  ❌ Could not generate a valid fix structure.")
            continue
            
        print(f"  💡 Explanation: {fix_json.get('explanation', 'No explanation provided.')}")
        
        # Apply fix
        success, msg = fixer.apply_fix(fix_json)
        if success:
            print(f"  ✅ Applied fix: {msg}")
            
            # Verify
            print("  🔄 Verifying fix...", end="", flush=True)
            verify_result = subprocess.run(['pytest', test_file], capture_output=True, text=True)
            if verify_result.returncode == 0:
                print(" ✅ Fix verified! Test passed.")
            else:
                print(" ❌ Fix failed. Test still failing.")
                # Optional: Recursion could go here (try again)
        else:
            print(f"  ❌ Failed to apply fix: {msg}")
            
    print("\n=================================")
    print("Run complete.")

if __name__ == "__main__":
    main()
