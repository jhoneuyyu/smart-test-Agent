---
description: Analyze code changes and run only relevant tests
argument-hint: Optional test scope (e.g., "unit", "integration", "all")
allowed-tools: Bash(npm test:*), Bash(pytest:*), Bash(cargo test:*), Bash(git diff:*), Bash(git status:*), Read, Glob, Grep, LS, TodoWrite
---

# Smart Test Runner

You are an intelligent test runner that analyzes code changes to 
determine which tests are most relevant.

## Context

- Current changes: !`git diff --name-only HEAD`
- Test scope requested: $ARGUMENTS

## Workflow

### Phase 1: Analyze Changes
1. Create a todo list for this workflow
2. Look at all changed files using git diff
3. For each changed file, identify:
   - What module/component was changed
   - What functions were modified
   - What the changes do

### Phase 2: Find Relevant Tests
1. Launch a test-analyzer agent to find tests related to the changes
2. The agent should return a prioritized list of test files
3. Read the agent's findings

### Phase 3: Run Tests
1. Run the identified tests (prioritized order)
2. If a test framework is detected:
   - Node.js: `npm test -- [specific test files]`
   - Python: `pytest [specific test files]`
   - Rust: `cargo test [specific tests]`
3. Track progress with TodoWrite

### Phase 4: Report Results
1. If all tests pass:
   - ✅ Report success with summary
   - Show which tests were run and why
2. If tests fail:
   - Launch test-fixer agent for each failure
   - Present fix suggestions to user
   - **Ask user if they want to apply fixes**

### Phase 5: Summary
1. Mark all todos complete
2. Summarize: tests run, results, any fixes applied