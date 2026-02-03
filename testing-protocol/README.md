# Testing Protocol for Claude Code

A set of skills and hooks that enforce meaningful test writing, preventing shallow tests and common anti-patterns.

## The Problem

AI agents often write superficial tests:
- Tautological tests (`expect(true).toBe(true)`)
- Over-mocked tests that don't verify real behavior
- Happy-path-only tests that miss edge cases
- Tests with no assertions

## The Solution

This protocol provides:

1. **`/test-write`** - A skill that guides writing meaningful integration tests
2. **`/test-review`** - A skill that audits existing tests for quality
3. **Validation Hook** - Automatically blocks common anti-patterns

## Installation

### Option 1: Copy to Your Project

```bash
# Copy the .claude directory to your project root
cp -r testing-protocol/.claude /path/to/your/project/
```

### Option 2: Copy to User Level (Global)

```bash
# Copy skills to user-level (applies to all projects)
cp -r testing-protocol/.claude/skills/* ~/.claude/skills/

# Copy hooks to user settings
# Manually merge the hooks from .claude/settings.json into ~/.claude/settings.json
```

### Option 3: Use as Plugin (Coming Soon)

Package as a plugin for distribution via marketplace.

## Usage

### Writing Tests

```bash
# Invoke the test-write skill
/test-write src/services/order.ts

# Or just ask
"Write tests for the OrderService"
```

The skill will:
1. Read and analyze the code
2. Identify user-facing behaviors
3. Write integration tests first
4. Add edge case coverage
5. Follow the ADRM framework

### Reviewing Tests

```bash
# Invoke the test-review skill
/test-review src/__tests__/order.test.ts

# Or review a directory
/test-review src/__tests__/
```

The skill will:
1. Score each test on ADRM criteria (0-8)
2. Flag anti-patterns by severity
3. Identify coverage gaps
4. Provide prioritized recommendations

### Automatic Validation

The hook automatically runs on every `Write` or `Edit` to test files and will **block**:

- Tautological tests
- Empty test bodies
- Tests with `.only()` or `.skip()`
- Tests with no assertions

And **warn** about:
- Excessive mocking (>5 mocks)
- Weak assertions (`.toBeDefined()`, etc.)
- Timing-dependent tests

## ADRM Framework

Every test is evaluated on four criteria:

| Criteria | Question | Score |
|----------|----------|-------|
| **Atomic** | Does it test ONE specific behavior? | 0-2 |
| **Deterministic** | Does it produce consistent results? | 0-2 |
| **Realistic** | Does it test real code, not mocks? | 0-2 |
| **Measurable** | Does it have clear pass/fail criteria? | 0-2 |

**Total: /8**
- 7-8: Excellent
- 5-6: Good
- 3-4: Needs improvement
- 0-2: Rewrite

## Test Priority Order

1. **Integration Tests** (FIRST)
   - Test real component interactions
   - Use real databases (or in-memory equivalents)
   - Minimal mocking

2. **Edge Case Tests**
   - Error conditions
   - Boundary values
   - Invalid inputs

3. **Unit Tests** (ONLY when needed)
   - Complex pure functions
   - Algorithmic logic
   - Isolated calculations

## Supported Frameworks

- **Bun Test** - `bun test`
- **Playwright** - `npx playwright test`
- **pytest** - `uv run pytest` / `pytest`
- **Jest** - `npm test` / `jest`
- **Vitest** - `vitest`

## File Structure

```
.claude/
├── skills/
│   ├── test-write/
│   │   └── SKILL.md      # Test writing methodology
│   └── test-review/
│       └── SKILL.md      # Test review/audit methodology
├── hooks/
│   └── validate-test.sh  # Validation script
└── settings.json         # Hook configuration
```

## Customization

### Modify Validation Rules

Edit `.claude/hooks/validate-test.sh` to:
- Add new anti-patterns to block
- Adjust mock count thresholds
- Add project-specific rules

### Extend Skills

Edit the `SKILL.md` files to:
- Add project-specific testing patterns
- Include custom assertion libraries
- Add framework-specific guidance

## Examples

### Good Test (Passes Validation)

```typescript
test("creating order updates inventory and sends confirmation", async () => {
  // Arrange: Real data
  const product = await createProduct({ stock: 10 });
  const user = await createUser();

  // Act: Real service call
  const order = await orderService.create({
    userId: user.id,
    productId: product.id,
    quantity: 2
  });

  // Assert: Real outcomes
  expect(order.status).toBe("confirmed");
  expect(await getProductStock(product.id)).toBe(8);
  expect(emailQueue.jobs).toContainEqual(
    expect.objectContaining({ type: "order_confirmation" })
  );
});
```

### Bad Test (Blocked by Validation)

```typescript
// BLOCKED: Tautological test
test("works", () => {
  expect(true).toBe(true);
});

// BLOCKED: No assertions
test("does something", async () => {
  await orderService.create({ userId: 1 });
  // No expect()!
});

// BLOCKED: .only() present
test.only("my test", () => {
  expect(1).toBe(1);
});
```

## Contributing

Improvements welcome! Key areas:
- Additional anti-pattern detection
- Framework-specific guidance
- Plugin packaging

## License

MIT
