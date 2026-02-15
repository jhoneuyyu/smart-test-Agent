"""
Pre-commit test reminder hook.
Warns when the agent tries to commit without running tests.
"""

import json
import sys
import os
import re

def main():
    # Read hook input
    try:
        input_data = json.loads(sys.stdin.read())
    except json.JSONDecodeError:
        sys.exit(0)  # Allow if can't parse

    tool_name = input_data.get("tool_name", "")
    tool_input = input_data.get("tool_input", {})
    
    # Only check Bash commands
    if tool_name != "Bash":
        sys.exit(0)
    
    command = tool_input.get("command", "")
    
    # Check if this is a git commit command
    if not re.search(r"git\s+commit", command):
        sys.exit(0)  # Not a commit, allow
    
    # Check if tests were run in this session
    # (Check for a marker file that we set after tests pass)
    session_id = input_data.get("session_id", "default")
    marker_file = f"/tmp/smart-test-{session_id}-tests-passed"
    
    if not os.path.exists(marker_file):
        print(
            "⚠️ You're about to commit without running tests!\n"
            "Consider running /smart-test first to ensure your "
            "changes don't break anything.\n"
            "If you've already verified manually, proceed.",
            file=sys.stderr
        )
        # Exit 2 = block (or change to 1 for warning-only)
        sys.exit(2)
    
    sys.exit(0)  # Tests were run, allow commit


if __name__ == "__main__":
    main()