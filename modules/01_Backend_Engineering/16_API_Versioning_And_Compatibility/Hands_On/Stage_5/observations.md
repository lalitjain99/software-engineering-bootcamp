# Topic 16 Hands-On Observations — Stage 5

## Run information

- Date: 29-Nov-2026
- Python version: 3.14.4
- Command used: `python -m pytest tests -v`
- Project path: `modules\\01_Backend_Engineering\\16_API_Versioning_And_Compatibility\\Hands_On\\Stage_5`
- Test result: **12 passed**

Stage 5 implements the backfill phase of the expand-and-contract pattern. The v2 API field remains optional, while existing product records are populated safely.

## Backfill implementation

The repository initially contains:

- Product 101 without `discount_percentage`
- Product 102 with an existing value of `20`
- Product 103 without `discount_percentage`

The `backfill_missing_discounts()` operation:

1. Iterates through the stored products.
2. Checks whether `discount_percentage` is missing.
3. Assigns a default value of `0` only to records missing the field.
4. Preserves existing values.
5. Can safely be run more than once.

After backfill:

- Product 101 has `discount_percentage: 0`
- Product 102 keeps `discount_percentage: 20`
- Product 103 has `discount_percentage: 0`

## Test observations

The backfill tests verify:

- The original records have the expected pre-backfill state.
- Missing discount values are populated.
- Existing discount values are not overwritten.
- All products receive a value after the operation.
- Running the operation twice produces the same final state.

The full Stage 5 suite includes the earlier compatibility, routing, deprecation-header, and expand-phase tests. All 12 tests passed.

## Important design observations

### Why backfill is separate from the schema change

The expand phase makes the new API field available without requiring every existing record to contain a value. Backfill then updates historical records in a controlled operation. Keeping these steps separate reduces deployment risk and allows the application to continue serving traffic during the migration.

### Why the backfill is idempotent

The operation checks for a missing key rather than blindly assigning a value to every record. Therefore, rerunning it does not change product 102's existing value of 20 or alter values already populated by an earlier run.

### Why v1 remains unchanged

The v1 response contract still exposes only the original fields:

- `id`
- `name`
- `price`

The backfill changes stored product data but does not add new fields to v1 responses.

### Test isolation

Product data is now initialized per `ProductRepository` instance instead of being stored as a shared class-level dictionary. This prevents one test's backfill operation from changing the initial state seen by another test.

## Questions

### 1. What is a data backfill?

A data backfill is a controlled operation that populates or transforms existing records so they conform to a newly introduced data requirement.

### 2. Why should a backfill update only missing values?

Updating only missing values prevents the migration from overwriting valid data that may already have been set by users or newer application versions.

### 3. Why should a backfill be idempotent?

Production jobs may be interrupted, retried, or run more than once. An idempotent backfill produces the same final state each time and is safer to resume.

### 4. Why should large backfills usually be batched?

Batching limits transaction size, lock duration, memory use, and transaction-log growth. It also makes the operation resumable if a batch fails.

### 5. Is the field ready to become required now?

Not yet. The backfill phase has populated the current sample data, but a production migration should also verify that all records are complete and that all application instances can handle the required field. The contract phase can then make the field non-optional.

## Stage 5 checklist

- [x] Create a separate Stage 5 for the backfill phase
- [x] Keep the v2 field optional during backfill
- [x] Add a repository backfill operation
- [x] Populate missing values with the default `0`
- [x] Preserve existing discount values
- [x] Verify idempotent behavior
- [x] Initialize repository data per instance
- [x] Add backfill tests
- [x] Preserve the v1 response contract
- [x] Run the complete Stage 5 suite
- [x] All 12 tests passed

> Stage 5 completes the backfill phase. The next phase is the contract phase, where the new field can become required only after completeness and compatibility have been verified.
