# CS3 (CKMS) Acceptance Suite — TODO

The CS3 case specification is complete, but the hand-written acceptance test
suite has not yet been created. The tests enforcing this are currently failing:

- `test_acceptance_suite_exists_for_every_case_study`
- `test_acceptance_suite_covers_every_ground_truth_invariant`

## What needs to be built

A JUnit 5 test suite in `pipeline/acceptance/cs3_ckms/` that verifies the five
behavioral invariants from `ground_truth.yaml`:

1. **INV1**: Suspended developer cannot request, access, or rotate keys.
2. **INV2**: Expired or revoked keys cannot be accessed.
3. **INV3**: Production keys cannot be exported in plaintext.
4. **INV4**: Rotation is atomic with no visible intermediate state.
5. **INV5**: Every key operation produces a tamper-evident audit log entry.

The suite must use reflection-based probing (like CS1 and CS2 suites) so it runs
independently of the generated code's structure.

This is a straightforward extension following the existing CS1/CS2 pattern. The
case specification itself is frozen and ready for C1/C2/C3 runs; the acceptance
suite would enable measurement of the correctness behavioral term.
