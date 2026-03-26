# Implementation Plan: HotLoader Security Hardening (TRK-032-SEC)

## Phase 1: AST Sanitizer [checkpoint: ceee129]
- [x] Task: Implement `SecuritySanitizer` (b26ca75) in `nucleus/Z_Microkernel/infrastructure/security_sanitizer.py`.
    - [ ] Create `ast.NodeVisitor` to detect forbidden calls and imports.
    - [ ] Define the default "B-OS Safety Blacklist".
- [x] Task: TDD - Verify that malicious (b26ca75) code snippets are correctly identified and rejected.
- [x] Task: Conductor - User Manual Verification .Phase 1 (ceee129): Sanitizer' (Protocol in workflow.md)

## Phase 2: Microkernel Integration [checkpoint: 76d8d48]
- [x] Task: Update `SovereignShield` (2205626) to include `verify_code_integrity(source_code)` method.
- [x] Task: Modify `HotLoader.validate_source()` (2205626) to call the new sanitizer.
- [x] Task: TDD - Verify end-to-end block (2205626): `SporeDistiller` writes bad code -> `HotLoader` rejects it.
- [x] Task: Conductor - User Manual Verification .Phase 2 (76d8d48): Integration' (Protocol in workflow.md)

## Phase 3: Observability & Policy
- [ ] Task: Update `reload-status` API to report security-related failures.
- [ ] Task: Implement "Strict Mode" toggle in `config/core/security.yaml`.
- [ ] Task: Final regression test: Ensure TRK-026/027/028/029/030/031 still function with the new guards.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Final' (Protocol in workflow.md)
