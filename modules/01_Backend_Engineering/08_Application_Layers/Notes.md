# Topic 08 — Application Layers

This chapter is split into two logical parts. Read them in order.

## 🧱 Part 1 — Architecture Boundaries

Read [01_Architecture_Boundaries.md](01_Architecture_Boundaries.md) first.

Topics covered:

- Why a growing endpoint develops multiple reasons to change
- Router, service, and repository responsibilities
- Dependency direction and HTTP/business/storage boundaries
- When layering helps and when it becomes unnecessary abstraction

## 🔧 Part 2 — Implementation, Validation, and Testing

Then read [02_Implementation_And_Testing.md](02_Implementation_And_Testing.md).

Topics covered:

- A complete product-creation flow
- Request, business, and storage validation
- Error translation across boundaries
- Suggested file structures
- Testing each responsibility at the right level

## 📝 Suggested Revision Order

1. Read Part 1 and explain the responsibility of each layer without looking at the notes.
2. Trace the request flow in Part 2 from Pydantic validation to the HTTP response.
3. Use the hands-on exercise to refactor one endpoint incrementally.
4. Review the observations and interview guide.

The key principle is:

> Separate responsibilities when they change for different reasons, while keeping the smallest structure that remains clear.
