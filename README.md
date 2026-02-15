# Smart Test Runner Plugin

Intelligently analyzes your code changes to run only the tests 
that matter, with AI-powered fix suggestions for failures.

## Command: /smart-test

Launches the smart testing workflow:
1. Analyzes code changes (git diff)
2. Finds relevant tests (test-analyzer agent)
3. Runs prioritized tests
4. Suggests fixes for failures (test-fixer agent)
5. Summarizes results

## Agents

- **test-analyzer**: Maps code changes to relevant tests
- **test-fixer**: Diagnoses failures and suggests fixes

## Hooks

- **Pre-commit reminder**: Warns if committing without tests

## Usage

    /smart-test           # Run tests for current changes
    /smart-test unit      # Run only unit tests
    /smart-test all       # Run all tests