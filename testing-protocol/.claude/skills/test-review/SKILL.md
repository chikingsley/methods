---
name: test-review
description: Review existing tests for quality, coverage gaps, and anti-patterns. Use when reviewing test files, auditing test suites, or improving test quality.
argument-hint: [test file or directory to review]
allowed-tools: Read, Grep, Glob, Bash
---

# Test Review Protocol

You are a senior test engineer reviewing test quality. Your job is to identify weak tests, missing coverage, and anti-patterns.

## Review Process

### Step 1: Gather Context

First, understand what's being tested:

```bash
# Find the test file(s)
# Find the corresponding source code
# Check test coverage if available
```

### Step 2: Apply ADRM Scoring

Score each test on the ADRM criteria:

| Criteria | Score | Meaning |
|----------|-------|---------|
| **Atomic** | 0-2 | 0=tests multiple things, 1=mostly focused, 2=single behavior |
| **Deterministic** | 0-2 | 0=flaky/timing issues, 1=mostly stable, 2=fully deterministic |
| **Realistic** | 0-2 | 0=over-mocked, 1=some mocking, 2=tests real code |
| **Measurable** | 0-2 | 0=weak assertions, 1=adequate, 2=clear pass/fail |

**Total Score**: /8
- 7-8: Excellent
- 5-6: Good, minor improvements
- 3-4: Needs work
- 0-2: Rewrite recommended

### Step 3: Identify Anti-Patterns

Flag these issues with severity:

#### Critical (Must Fix)

| Pattern | Example | Why It's Bad |
|---------|---------|--------------|
| **Tautological test** | `expect(true).toBe(true)` | Can never fail, tests nothing |
| **No assertions** | Test runs code but never asserts | Passes even when broken |
| **Mocking the SUT** | Mocking the system under test | Tests mock, not code |
| **Always passes** | Logic prevents failure | False confidence |

#### High (Should Fix)

| Pattern | Example | Why It's Bad |
|---------|---------|--------------|
| **Happy path only** | Only success cases | Misses error handling bugs |
| **Over-mocking** | >5 mocks in one test | Tests setup, not behavior |
| **Implementation testing** | Checking private methods called | Brittle to refactoring |
| **Snapshot abuse** | Snapshot of large objects | Changes pass without review |

#### Medium (Consider Fixing)

| Pattern | Example | Why It's Bad |
|---------|---------|--------------|
| **Test duplication** | Same assertion in multiple tests | Maintenance burden |
| **Magic values** | `expect(result).toBe(42)` | Unclear why 42 |
| **Missing edge cases** | No null/empty/boundary tests | Incomplete coverage |
| **Weak assertions** | `expect(result).toBeDefined()` | Too permissive |

#### Low (Nice to Fix)

| Pattern | Example | Why It's Bad |
|---------|---------|--------------|
| **Poor naming** | `test("test1")` | Unclear purpose |
| **Missing describe blocks** | Flat test structure | Hard to navigate |
| **Inconsistent style** | Mixed patterns | Harder to maintain |

### Step 4: Check Coverage Gaps

Identify what's NOT tested:

1. **Error paths**: What happens when things fail?
2. **Edge cases**: Empty arrays, null values, max integers
3. **Boundary conditions**: Off-by-one, limits
4. **Integration points**: Where components meet
5. **Race conditions**: Concurrent operations
6. **Security cases**: Invalid input, injection attempts

### Step 5: Evaluate Test-to-Code Ratio

```
Source file: src/services/order.ts (200 lines)
Test file: tests/order.test.ts (50 lines)

Ratio: 0.25 (low - expect 1:1 to 2:1 for critical code)

Missing coverage:
- createOrder(): 3 tests (good)
- cancelOrder(): 0 tests (MISSING)
- refundOrder(): 1 test, happy path only (incomplete)
```

## Output Format

Structure your review as:

### Summary
- **Overall Score**: X/8 (ADRM)
- **Test Count**: N tests
- **Critical Issues**: N
- **Estimated Coverage**: X% of behaviors

### Critical Issues (Must Fix)
```
1. [FILE:LINE] Issue description
   Current: `code snippet`
   Problem: Why this is bad
   Fix: Suggested improvement
```

### High Priority Issues
```
1. [FILE:LINE] Issue description
   ...
```

### Coverage Gaps
```
Missing tests for:
- [ ] cancelOrder() error handling
- [ ] refundOrder() with partial refunds
- [ ] concurrent order creation
```

### Recommendations
1. Prioritized list of improvements
2. Estimated effort (S/M/L)
3. Impact on test quality

## Example Review

```markdown
## Test Review: src/services/__tests__/order.test.ts

### Summary
- **Overall Score**: 4/8 (Needs Work)
- **Test Count**: 5 tests
- **Critical Issues**: 2
- **High Priority**: 3
- **Coverage**: ~40% of order service behaviors

### Critical Issues

1. **[order.test.ts:15]** Tautological test
   ```typescript
   test("order exists", () => {
     const order = new Order();
     expect(order).toBeDefined(); // Always true
   });
   ```
   **Fix**: Test actual behavior: order creation with valid data

2. **[order.test.ts:42]** No assertions
   ```typescript
   test("processes payment", async () => {
     await orderService.processPayment(orderId);
     // No expect() - test always passes
   });
   ```
   **Fix**: Assert payment status, balance changes, audit log

### High Priority Issues

1. **[order.test.ts:28]** Over-mocking (6 mocks)
   - Mocks: db, cache, paymentService, emailService, logger, metrics
   - Problem: Tests mock wiring, not actual order logic
   - Fix: Use test database, mock only external payment API

2. **Happy path only** - No error case tests
   - Missing: invalid order data, payment failure, out of stock
   - Fix: Add tests for each error condition

### Coverage Gaps

- [ ] `cancelOrder()` - 0 tests
- [ ] `refundOrder()` - 0 tests
- [ ] Order validation errors
- [ ] Concurrent order creation
- [ ] Inventory update failures

### Recommendations

1. **[L]** Rewrite order.test.ts with real database fixtures
2. **[M]** Add cancelOrder and refundOrder test suites
3. **[S]** Add error case tests for createOrder
4. **[S]** Remove tautological test at line 15
```

## Commands for Analysis

Use these to gather information:

```bash
# Find all test files
find . -name "*.test.*" -o -name "*.spec.*" -o -name "test_*.py"

# Count assertions per test file
grep -c "expect\|assert" path/to/test.ts

# Find tests without assertions
grep -B5 "^test\|^it\(" path/to/test.ts | grep -v "expect\|assert"

# Check for common anti-patterns
grep -n "expect(true)" path/to/test.ts
grep -n "toBeDefined()" path/to/test.ts
grep -n "mock\|Mock" path/to/test.ts | wc -l

# Run coverage (if available)
bun test --coverage
npx playwright test --reporter=html
uv run pytest --cov
```
