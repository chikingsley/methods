#!/bin/bash
#
# Test Quality Validation Hook
# Blocks common anti-patterns in test files before they're written
#
# Exit codes:
#   0 = Allow (test passes validation)
#   1 = Error (script failed)
#   2 = Block (test has anti-patterns, reject the edit)
#

set -e

# Read the tool input from stdin
INPUT=$(cat)

# Extract file path and content
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')
# Handle both Write (content) and Edit (new_string) tools
CONTENT=$(echo "$INPUT" | jq -r '.tool_input.content // .tool_input.new_string // empty')

# Only validate test files
if ! echo "$FILE_PATH" | grep -qE '\.(test|spec)\.(ts|tsx|js|jsx|mjs)$|_test\.(ts|tsx|js|jsx|mjs)$|test_.*\.py$|_test\.py$'; then
    exit 0
fi

# Track issues
CRITICAL_ISSUES=()
WARNINGS=()

# =============================================================================
# CRITICAL CHECKS (exit 2 = block the edit)
# =============================================================================

# Check for tautological tests
if echo "$CONTENT" | grep -qE 'expect\s*\(\s*true\s*\)\s*\.toBe\s*\(\s*true\s*\)'; then
    CRITICAL_ISSUES+=("Tautological test: expect(true).toBe(true)")
fi

if echo "$CONTENT" | grep -qE 'expect\s*\(\s*false\s*\)\s*\.toBe\s*\(\s*false\s*\)'; then
    CRITICAL_ISSUES+=("Tautological test: expect(false).toBe(false)")
fi

if echo "$CONTENT" | grep -qE 'expect\s*\(\s*1\s*\)\s*\.toBe\s*\(\s*1\s*\)'; then
    CRITICAL_ISSUES+=("Tautological test: expect(1).toBe(1)")
fi

if echo "$CONTENT" | grep -qE 'assert\s+True\s*$|assert\s+1\s*==\s*1'; then
    CRITICAL_ISSUES+=("Tautological test in Python")
fi

# Check for tests with no assertions (TypeScript/JavaScript)
# This is a heuristic: test block without expect/assert
TEST_BLOCKS=$(echo "$CONTENT" | grep -cE '^\s*(test|it)\s*\(' || true)
ASSERTION_COUNT=$(echo "$CONTENT" | grep -cE 'expect\s*\(|assert|should\.' || true)

if [ "$TEST_BLOCKS" -gt 0 ] && [ "$ASSERTION_COUNT" -eq 0 ]; then
    CRITICAL_ISSUES+=("Test file has no assertions (no expect/assert found)")
fi

# Check for empty test bodies
if echo "$CONTENT" | grep -qE '(test|it)\s*\([^)]+,\s*\(\s*\)\s*=>\s*\{\s*\}\s*\)'; then
    CRITICAL_ISSUES+=("Empty test body detected")
fi

if echo "$CONTENT" | grep -qE '(test|it)\s*\([^)]+,\s*async\s*\(\s*\)\s*=>\s*\{\s*\}\s*\)'; then
    CRITICAL_ISSUES+=("Empty async test body detected")
fi

# Check for .only (should not be committed)
if echo "$CONTENT" | grep -qE '\.(only|skip)\s*\('; then
    CRITICAL_ISSUES+=("Found .only() or .skip() - these should not be committed")
fi

# Python: Check for pass-only tests
if echo "$CONTENT" | grep -qE 'def test_.*:\s*\n\s+pass\s*$'; then
    CRITICAL_ISSUES+=("Python test with only 'pass' statement")
fi

# =============================================================================
# WARNING CHECKS (print warning but allow)
# =============================================================================

# Count mocks - warn if excessive
MOCK_COUNT=$(echo "$CONTENT" | grep -cE 'mock\(|jest\.fn\(|vi\.fn\(|Mock\(|patch\(|MagicMock' || true)
if [ "$MOCK_COUNT" -gt 5 ]; then
    WARNINGS+=("High mock count ($MOCK_COUNT mocks) - consider testing real integration instead")
fi

# Weak assertions
WEAK_ASSERTION_COUNT=$(echo "$CONTENT" | grep -cE '\.toBeDefined\(\)|\.toBeTruthy\(\)|\.toBeFalsy\(\)|is not None' || true)
if [ "$WEAK_ASSERTION_COUNT" -gt 3 ]; then
    WARNINGS+=("Many weak assertions ($WEAK_ASSERTION_COUNT) - prefer specific value assertions")
fi

# Check for setTimeout/sleep in tests (often indicates flaky test)
if echo "$CONTENT" | grep -qE 'setTimeout|sleep\(|time\.sleep|await new Promise.*setTimeout'; then
    WARNINGS+=("Found setTimeout/sleep - tests should not rely on timing")
fi

# Check for hardcoded localhost/ports
if echo "$CONTENT" | grep -qE 'localhost:[0-9]+|127\.0\.0\.1:[0-9]+'; then
    WARNINGS+=("Hardcoded localhost/port - consider using config or environment variables")
fi

# =============================================================================
# OUTPUT RESULTS
# =============================================================================

# Print warnings (always, to stderr so they show in hook output)
for warning in "${WARNINGS[@]}"; do
    echo "WARNING: $warning" >&2
done

# If critical issues found, block the edit
if [ ${#CRITICAL_ISSUES[@]} -gt 0 ]; then
    echo "" >&2
    echo "========================================" >&2
    echo "TEST VALIDATION FAILED" >&2
    echo "========================================" >&2
    echo "" >&2
    echo "The following critical issues were found:" >&2
    echo "" >&2
    for issue in "${CRITICAL_ISSUES[@]}"; do
        echo "  - $issue" >&2
    done
    echo "" >&2
    echo "Please fix these issues before writing the test." >&2
    echo "Tests must:" >&2
    echo "  - Have meaningful assertions (not tautologies)" >&2
    echo "  - Actually test something (not empty)" >&2
    echo "  - Not have .only() or .skip()" >&2
    echo "" >&2
    exit 2
fi

# All checks passed
exit 0
