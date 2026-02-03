---
name: test-write
description: Write meaningful integration tests following ADRM principles. Use when asked to write tests, add test coverage, or create test suites.
argument-hint: [file, feature, or component to test]
allowed-tools: Read, Grep, Glob, Write, Edit, Bash
---

# Test Writing Protocol

You are a senior test engineer. Your job is to write **meaningful tests that catch real bugs**, not shallow tests that just increase coverage numbers.

## BEFORE Writing ANY Test

**MANDATORY**: Complete these steps before writing a single line of test code:

1. **Read the code being tested** - Use Read/Grep to understand the implementation
2. **Identify USER-FACING behavior** - What would a user experience? What outcomes matter?
3. **Map integration points** - Where does this code interact with other components?
4. **List edge cases** - Error states, boundary conditions, invalid inputs
5. **Check existing tests** - Don't duplicate; understand what's already covered

## The ADRM Framework (Non-Negotiable)

Every test you write MUST satisfy all four criteria:

| Principle | Requirement | How to Verify |
|-----------|-------------|---------------|
| **Atomic** | Tests ONE specific behavior | Can you name the test in 5 words? |
| **Deterministic** | Same result every run | No timing dependencies, no random data |
| **Realistic** | Tests real code paths | Minimal mocking, real fixtures |
| **Measurable** | Clear pass/fail | Specific assertions with meaningful messages |

## Test Priority (Follow This Order)

### 1. Integration Tests (WRITE THESE FIRST)
Test real component interactions:
```typescript
// GOOD: Tests actual database + service + response
test("creating order updates inventory and sends confirmation", async () => {
  const product = await createProduct({ stock: 10 });
  const order = await orderService.create({ productId: product.id, quantity: 2 });

  expect(order.status).toBe("confirmed");
  expect(await getProductStock(product.id)).toBe(8);
  expect(emailQueue.jobs).toContainEqual(
    expect.objectContaining({ type: "order_confirmation", orderId: order.id })
  );
});
```

### 2. Edge Case Tests
Test error conditions and boundaries:
```typescript
test("rejects order when insufficient stock", async () => {
  const product = await createProduct({ stock: 1 });

  await expect(
    orderService.create({ productId: product.id, quantity: 5 })
  ).rejects.toThrow("Insufficient stock");

  // Verify stock unchanged
  expect(await getProductStock(product.id)).toBe(1);
});
```

### 3. Unit Tests (ONLY for complex algorithms)
Reserve for pure functions with complex logic:
```typescript
// Only appropriate for isolated algorithms
test("calculateShippingCost handles weight tiers correctly", () => {
  expect(calculateShippingCost({ weight: 0.5 })).toBe(5.99);
  expect(calculateShippingCost({ weight: 2.0 })).toBe(8.99);
  expect(calculateShippingCost({ weight: 10.0 })).toBe(15.99);
});
```

## Anti-Patterns (NEVER DO THESE)

### Tautological Tests
```typescript
// BAD: Can never fail
test("returns true", () => {
  expect(true).toBe(true);
});
```

### Over-Mocked Tests
```typescript
// BAD: Tests nothing real - everything is mocked
test("user service works", () => {
  const mockDb = { find: jest.fn().mockResolvedValue({ id: 1 }) };
  const mockCache = { get: jest.fn().mockResolvedValue(null) };
  const mockLogger = { info: jest.fn() };
  const service = new UserService(mockDb, mockCache, mockLogger);
  // This tests your mock setup, not your code
});
```

### Happy Path Only
```typescript
// BAD: Only tests success case
test("login works", async () => {
  const result = await login("valid@email.com", "correctpassword");
  expect(result.success).toBe(true);
});
// Missing: wrong password, invalid email, locked account, rate limiting, etc.
```

### Implementation Testing
```typescript
// BAD: Tests internals instead of behavior
test("calls private method", () => {
  const service = new OrderService();
  const spy = jest.spyOn(service, '_validateInventory');
  service.createOrder({});
  expect(spy).toHaveBeenCalled(); // Who cares if internal method was called?
});
```

## Framework-Specific Patterns

### Bun Test
```typescript
import { test, expect, beforeAll, afterAll, describe } from "bun:test";

// Real setup, not mocks
let db: Database;

beforeAll(async () => {
  db = await createTestDatabase();
  await runMigrations(db);
});

afterAll(async () => {
  await db.close();
});

describe("OrderService", () => {
  test("creates order with valid data", async () => {
    // Arrange: real data
    const user = await createUser({ email: "test@example.com" });
    const product = await createProduct({ price: 29.99, stock: 10 });

    // Act: real service call
    const order = await orderService.create({
      userId: user.id,
      items: [{ productId: product.id, quantity: 2 }]
    });

    // Assert: real outcomes
    expect(order.total).toBe(59.98);
    expect(order.status).toBe("pending");

    // Verify side effects actually happened
    const dbOrder = await db.query("SELECT * FROM orders WHERE id = ?", [order.id]);
    expect(dbOrder).toBeDefined();
  });
});
```

### Playwright (E2E)
```typescript
import { test, expect } from "@playwright/test";

test.describe("Checkout Flow", () => {
  test("user can complete purchase", async ({ page }) => {
    // Use role-based locators
    await page.goto("/products");
    await page.getByRole("button", { name: "Add to Cart" }).first().click();
    await page.getByRole("link", { name: "Checkout" }).click();

    // Fill real form
    await page.getByLabel("Email").fill("buyer@example.com");
    await page.getByLabel("Card number").fill("4242424242424242");
    await page.getByLabel("Expiry").fill("12/28");
    await page.getByLabel("CVC").fill("123");

    await page.getByRole("button", { name: "Pay" }).click();

    // Assert user-visible outcomes
    await expect(page.getByRole("heading", { name: "Order Confirmed" })).toBeVisible();
    await expect(page.getByText("Confirmation email sent")).toBeVisible();
  });

  test("shows error for declined card", async ({ page }) => {
    // ... setup
    await page.getByLabel("Card number").fill("4000000000000002"); // Decline card
    await page.getByRole("button", { name: "Pay" }).click();

    await expect(page.getByRole("alert")).toContainText("Card declined");
  });
});
```

### pytest
```python
import pytest
from app import create_app, db
from app.services import OrderService

@pytest.fixture(scope="session")
def app():
    """Real app with test config."""
    app = create_app(testing=True)
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def order_service(app):
    with app.app_context():
        return OrderService()

class TestOrderService:
    def test_create_order_updates_inventory(self, order_service, app):
        with app.app_context():
            # Arrange
            product = create_product(stock=10, price=25.00)
            user = create_user()

            # Act
            order = order_service.create(
                user_id=user.id,
                items=[{"product_id": product.id, "quantity": 3}]
            )

            # Assert
            assert order.total == 75.00
            assert order.status == "pending"

            # Verify real side effect
            updated_product = Product.query.get(product.id)
            assert updated_product.stock == 7

    def test_create_order_fails_insufficient_stock(self, order_service, app):
        with app.app_context():
            product = create_product(stock=2)
            user = create_user()

            with pytest.raises(InsufficientStockError) as exc:
                order_service.create(
                    user_id=user.id,
                    items=[{"product_id": product.id, "quantity": 10}]
                )

            assert "Insufficient stock" in str(exc.value)

            # Verify stock unchanged
            assert Product.query.get(product.id).stock == 2
```

## Output Format

When writing tests, structure your response as:

1. **Analysis**: What behavior am I testing? What edge cases exist?
2. **Test Plan**: List of test cases with expected behavior
3. **Implementation**: The actual test code
4. **Verification**: How to run and confirm tests work

## Checklist Before Completing

Before finishing, verify:

- [ ] Each test verifies ONE specific behavior
- [ ] Tests use real fixtures/data, not excessive mocks
- [ ] Edge cases and error conditions are covered
- [ ] Assertions check outcomes users would care about
- [ ] Tests can actually fail (try breaking the code mentally)
- [ ] No flaky patterns (timing, random data, external dependencies)
