# Implementation Plan: Meta-Protocol Engine

## Overview

This plan implements the Meta-Protocol Engine as a Z-Microkernel layer service providing cognitive enhancement capabilities to all SharedBrain B-OS organs. The implementation follows a microkernel service pattern with direct integration into existing components (D-Memory, D-Genesis, D-Execution, D-Logos, D-Immunity) rather than creating duplicate infrastructure.

Key architectural decisions:
- Location: `nucleus/Z-Microkernel/organs/meta_protocol/`
- Pattern: Singleton service + optional ISynapseWorker wrapper
- Integration: Uses existing D-Memory for knowledge, D-Execution for audit, D-Genesis for evolution
- Language: Python ≥ 3.10
- Testing: Pytest + Hypothesis (property-based testing)

Estimated implementation: ~1500 lines of core code

## Tasks

- [x] 1. Set up project structure and configuration
  - Create directory structure: `nucleus/Z-Microkernel/organs/meta_protocol/`
  - Create configuration file: `nucleus/Z-Spore/dna/meta_protocol_config.yaml` with default perspectives, scenarios, and boundary protocol settings
  - Create `__init__.py` with package exports (MetaProtocolService, CognitiveResult, TransparencyAnnotation)
  - Add YAML frontmatter docstrings to all public modules
  - _Requirements: 11.1, 11.2_

- [x] 2. Implement core data models and base classes
  - [x] 2.1 Create data model classes in `operations/base.py`
    - Implement `CognitiveResult` dataclass with success, output_data, transparency, execution_time_ms fields
    - Implement `TransparencyAnnotation` dataclass with perspectives_used, assumptions_made, uncertainty_intervals, confidence_level fields
    - Implement `Assumption` dataclass with assumption_id, description, validity_condition, impact_if_invalid fields
    - Implement `UncertaintyInterval` dataclass with metric_name, bounds, confidence, reasoning fields
    - _Requirements: 1.8, 2.4_

  - [x] 2.2 Write property test for data model round-trip consistency
    - **Property 2: Round-trip consistency**
    - **Validates: Requirements 2.1, 2.2, 2.3**
    - Test that CognitiveResult and TransparencyAnnotation can be serialized to JSON and deserialized without data loss

  - [x] 2.3 Create `ICognitiveOperation` abstract base class
    - Define abstract `execute()` method returning CognitiveResult
    - Define abstract `validate_input()` method
    - Add helper method `_calculate_execution_time()` for timing operations
    - _Requirements: 1.8_

- [x] 3. Implement MetaProtocolService singleton
  - [x] 3.1 Create `service.py` with MetaProtocolService class
    - Implement singleton pattern with `get_instance()` class method and thread lock
    - Implement `__init__()` to load config from YAML file
    - Initialize integration with D-Memory UnifiedMemoryAPI
    - Create operations dictionary mapping op1-op7 to operation instances
    - Add YAML frontmatter: Type=Service, Status=ACTIVE, Layer=Z-Microkernel
    - _Requirements: 1.1-1.7, 3.1, 11.1_

  - [x] 3.2 Implement transparency annotation method
    - Create `annotate_transparency()` method accepting result, perspectives, assumptions, uncertainty_intervals
    - Calculate confidence level based on result consistency
    - Return TransparencyAnnotation object with timestamp
    - _Requirements: 2.4_

  - [x] 3.3 Write unit tests for MetaProtocolService initialization
    - Test singleton pattern ensures same instance returned
    - Test config loading from YAML file
    - Test D-Memory integration initialization
    - Test operations dictionary contains all 7 operations

- [x] 4. Checkpoint - Verify core infrastructure
  - Ensure all tests pass, verify singleton pattern works correctly, ask the user if questions arise.

- [x] 5. Implement cognitive operations (op1-op7)
  - [x] 5.1 Implement op1_future_lookback in `operations/op1_future_lookback.py`
    - Create FutureLookbackOperation class extending ICognitiveOperation
    - Implement `execute()` accepting decision, timepoint, context parameters
    - Generate future_perspective analysis, risks list, long_term_value assessment
    - Return CognitiveResult with transparency annotation marking time-based assumptions
    - _Requirements: 1.1_

  - [x] 5.2 Implement op2_multi_perspective_analysis in `operations/op2_multi_perspective.py`
    - Create MultiPerspectiveOperation class extending ICognitiveOperation
    - Implement `execute()` accepting problem, perspectives list, context parameters
    - Generate independent analysis for each perspective from config
    - Identify consensus_points where perspectives agree and conflict_points where they disagree
    - Return CognitiveResult with synthesis and perspective weights in transparency annotation
    - _Requirements: 1.2, 8.1, 8.2, 8.4, 8.5, 8.6_

  - [x] 5.3 Write property test for multi-perspective analysis completeness
    - **Property 21: Multi-perspective analysis completeness**
    - **Validates: Requirements 8.2, 8.4, 8.5, 8.6**
    - Test that for any problem and perspective set, analysis is generated for each perspective with consensus/conflict detection

  - [x] 5.4 Implement op3_counterfactual_test in `operations/op3_counterfactual_test.py`
    - Create CounterfactualTestOperation class extending ICognitiveOperation
    - Implement `execute()` accepting decision, scenarios list, context parameters
    - Evaluate decision against each scenario from config
    - Generate failure_modes, mitigation_strategies, and risk_ranking by likelihood × impact
    - Return CognitiveResult with scenario evaluations and transparency annotation
    - _Requirements: 1.3, 9.1, 9.2, 9.4, 9.5_

  - [x] 5.5 Write property test for counterfactual scenario evaluation completeness
    - **Property 24: Counterfactual scenario evaluation completeness**
    - **Validates: Requirements 9.2, 9.4, 9.5**
    - Test that for any decision and scenario set, evaluation includes failure modes, mitigation strategies, and risk ranking

  - [x] 5.6 Implement op4_close_loop_validation in `operations/op4_close_loop_validation.py`
    - Create CloseLoopValidationOperation class extending ICognitiveOperation
    - Implement `execute()` accepting prediction, actual_result, assumptions, context parameters
    - Perform diff_analysis comparing prediction vs actual
    - Validate each assumption and identify which became invalid
    - Generate model_updates suggestions based on discrepancies
    - Return CognitiveResult with assumption validation results
    - _Requirements: 1.4, 6.4_

  - [x] 5.7 Implement op5_process_audit in `operations/op5_process_audit.py`
    - Create ProcessAuditOperation class extending ICognitiveOperation
    - Implement `execute()` accepting process_trace, quality_standards, context parameters
    - Assess quality against standards (completeness, accuracy, efficiency)
    - Extract lessons_extracted with impact scope and reproduction steps
    - Generate improvement_suggestions for process optimization
    - Return CognitiveResult with quality assessment
    - _Requirements: 1.5, 4.1_

  - [x] 5.8 Implement op6_self_evolution in `operations/op6_self_evolution.py`
    - Create SelfEvolutionOperation class extending ICognitiveOperation
    - Implement `execute()` accepting historical_data, optimization_goals, context parameters
    - Analyze patterns in historical data to identify recurring issues
    - Generate optimization_suggestions with priority ranking
    - Include pattern_analysis showing detected patterns
    - Return CognitiveResult with suggestions and transparency annotation
    - _Requirements: 1.6, 4.2, 4.3_

  - [x] 5.9 Implement op7_knowledge_first in `operations/op7_knowledge_first.py`
    - Create KnowledgeFirstOperation class extending ICognitiveOperation
    - Integrate with D-Memory UnifiedMemoryAPI for knowledge retrieval
    - Implement `execute()` accepting query, knowledge_sources, context parameters
    - Retrieve knowledge using D-Memory hybrid query (KV + vector + graph)
    - Synthesize response based on retrieved knowledge
    - Return CognitiveResult with retrieved_knowledge, knowledge_sources, synthesized_response
    - _Requirements: 1.7, 3.4, 7.7_

  - [x] 5.10 Write property test for cognitive operation interface consistency
    - **Property 1: Cognitive operation interface consistency**
    - **Validates: Requirements 1.1-1.8**
    - Test that all operations (op1-op7) accept structured input and return CognitiveResult with required fields

  - [x] 5.11 Write unit tests for edge cases in cognitive operations
    - Test empty input handling for each operation
    - Test invalid timepoint formats for op1
    - Test empty perspectives list for op2
    - Test empty scenarios list for op3
    - Test missing assumptions for op4

- [x] 6. Checkpoint - Verify cognitive operations
  - Ensure all tests pass, verify all 7 operations work correctly, ask the user if questions arise.

- [x] 7. Integrate with existing D-Memory component
  - [x] 7.1 Verify D-Memory UnifiedMemoryAPI integration in op7
    - Confirm op7_knowledge_first uses D-Memory's query() method with hybrid mode
    - Test knowledge retrieval with filters for specific sources
    - Verify knowledge_sources are tracked in transparency annotation
    - _Requirements: 3.1, 3.4_

  - [x] 7.2 Write property test for knowledge-first retrieval order
    - **Property 7: Knowledge-first retrieval order**
    - **Validates: Requirements 3.4, 7.7**
    - Test that op7 retrieves from knowledge base before generating responses

  - [x] 7.3 Write property test for knowledge base runtime update visibility
    - **Property 8: Knowledge base runtime update visibility**
    - **Validates: Requirements 3.5**
    - Test that newly added knowledge is retrievable in subsequent operations

- [x] 8. Integrate with existing D-Execution component
  - [x] 8.1 Extend D-Execution AuditLedger to support transparency annotations
    - Add `log_with_transparency()` method to AuditLedger class
    - Create `transparency_annotations` database table with audit_id, perspectives_used, assumptions_made, uncertainty_intervals, confidence_level, knowledge_sources columns
    - Implement `_log_transparency()` helper method to persist annotations
    - Add `query_with_transparency()` method to retrieve audit records with annotations
    - _Requirements: 2.1, 2.3, 2.4_

  - [x] 8.2 Write property test for trace record transparency completeness
    - **Property 3: Trace record transparency completeness**
    - **Validates: Requirements 2.4**
    - Test that all cognitive operation executions generate trace records with transparency annotations

  - [x] 8.3 Write property test for audit ID uniqueness and association
    - **Property 4: Audit ID uniqueness and association**
    - **Validates: Requirements 2.5**
    - Test that all operations in an execution flow share the same audit_id and different flows have different audit_ids

- [x] 9. Integrate with existing D-Genesis component
  - [x] 9.1 Enhance D-Genesis AutonomousEvolver with meta-protocol operations
    - Import MetaProtocolService in AutonomousEvolver.__init__()
    - Modify `propose_evolution()` to use op1_future_lookback for long-term impact assessment
    - Add op3_counterfactual_test for robustness testing of patches
    - Add op2_multi_perspective_analysis for stakeholder consensus
    - Update EvolutionProposal dataclass to include meta-protocol analysis results
    - _Requirements: 4.1, 4.2_

  - [x] 9.2 Write integration test for D-Genesis meta-protocol enhancement
    - Test that AutonomousEvolver uses meta-protocol for evolution decisions
    - Verify future impact, robustness, and stakeholder consensus are evaluated
    - Test that evolution proposals include transparency annotations

- [x] 10. Integrate with existing D-Logos component
  - [x] 10.1 Enhance D-Logos AlignmentEngine with meta-protocol operations
    - Import MetaProtocolService in AlignmentEngine.__init__()
    - Add `analyze_with_audit()` method using op5_process_audit to audit analysis quality
    - Add op2_multi_perspective_analysis for stakeholder views on doc-code diffs
    - Create EnhancedDiffReport dataclass including process_quality and stakeholder_views
    - _Requirements: 1.5_

  - [x] 10.2 Write integration test for D-Logos meta-protocol enhancement
    - Test that AlignmentEngine uses op5 for process audit
    - Test that multi-perspective analysis is applied to diff reports
    - Verify enhanced reports include transparency annotations

- [x] 11. Integrate with existing D-Immunity component
  - [x] 11.1 Enhance D-Immunity ThreatEvaluator with meta-protocol operations
    - Import MetaProtocolService in ThreatEvaluator.__init__()
    - Modify `evaluate_threat_with_assumptions()` to track security assumptions
    - Use `annotate_transparency()` to mark assumptions and uncertainty intervals
    - Add op3_counterfactual_test for high-threat scenarios (threat_level > 5)
    - Adjust threat level if counterfactual analysis finds critical risks
    - _Requirements: 6.4, 9.1_

  - [x] 11.2 Write property test for assumption failure triggering validation
    - **Property 17: Assumption failure triggers validation**
    - **Validates: Requirements 6.4**
    - Test that when assumptions are marked invalid, op4_close_loop_validation is triggered

- [x] 12. Checkpoint - Verify integrations with existing organs
  - Ensure all tests pass, verify integrations work correctly, ask the user if questions arise.

- [x] 13. Implement optional ISynapseWorker wrapper
  - [x] 13.1 Create MetaProtocolWorker in `worker.py`
    - Implement ISynapseWorker interface (describe, accept, heartbeat methods)
    - Delegate all operations to MetaProtocolService singleton
    - Implement `describe()` returning AgentCard with capabilities: meta.op1-meta.op7, meta.derive, meta.bootstrap, meta.evolve
    - Implement `accept()` routing MessageEnvelope to appropriate operation based on capability name
    - Implement `heartbeat()` returning health status and operation count
    - Calculate EU cost per operation and include in Receipt
    - Add YAML frontmatter: Type=Worker, Status=OPTIONAL, Layer=Z-Microkernel
    - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.6, 10.7_

  - [x] 13.2 Write property test for ISynapseWorker capability routing correctness
    - **Property 27: ISynapseWorker capability routing correctness**
    - **Validates: Requirements 10.3**
    - Test that accept() routes each capability name to the correct operation handler

  - [x] 13.3 Write property test for Receipt completeness
    - **Property 28: Receipt completeness**
    - **Validates: Requirements 10.4, 10.7**
    - Test that all operation executions return Receipt with required fields (receipt_id, audit_id, status, result, eu_cost)

  - [x] 13.4 Write unit tests for MetaProtocolWorker
    - Test describe() returns correct AgentCard with all capabilities
    - Test accept() handles unknown capabilities gracefully
    - Test heartbeat() returns valid health status
    - Test EU cost calculation for different operations

- [x] 14. Implement boundary protocols and safety mechanisms
  - [x] 14.1 Create BoundaryProtocolManager in `boundary/manager.py`
    - Implement ErrorTracker class tracking consecutive errors by signature
    - Implement `check_dead_loop_fuse()` halting after 3 consecutive identical errors
    - Implement PermissionManager class with CORE_PHILOSOPHICAL_PRINCIPLES list
    - Implement `check_escalation_protocol()` suspending execution for core principle modifications
    - Implement `ensure_atomic_record()` ensuring atomic commits with audit_id in messages
    - Implement `track_explicit_assumptions()` tracking assumptions for critical decisions
    - _Requirements: 6.1, 6.2, 6.3, 6.4_

  - [x] 14.2 Write property test for atomic modification consistency
    - **Property 16: Atomic modification consistency**
    - **Validates: Requirements 6.3**
    - Test that modifications either fully succeed with audit_id or fully rollback

  - [x] 14.3 Write unit tests for boundary protocols
    - Test dead_loop_fuse triggers on third consecutive error
    - Test escalation_protocol suspends on core principle modification
    - Test atomic_record includes audit_id in commit messages
    - Test explicit_assumptions tracking and validation triggering

- [x] 15. Implement protocol derivation framework
  - [x] 15.1 Create ProtocolDerivationEngine in `derivation/engine.py`
    - Implement `derive_protocol()` orchestrating four-phase derivation workflow
    - Implement `phase1_domain_analysis()` identifying ≥5 core roles, failure scenarios, best practices
    - Implement `phase2_mapping()` adapting operation names to domain terminology and defining contracts
    - Implement `phase3_validation()` performing multi-perspective review, counterfactual testing, core element checking
    - Implement `phase4_case_accumulation()` recording derivation lessons
    - Implement `mandatory_audit()` checking derivation audit checklist
    - Implement `counterfactual_derivation_test()` testing against role changes, naming errors, disruptive tech scenarios
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7_

  - [x] 15.2 Write property test for derivation flow phase completeness
    - **Property 13: Derivation flow phase completeness**
    - **Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5**
    - Test that protocol derivation executes all four phases with required outputs

  - [x] 15.3 Write property test for derivation audit checklist completeness
    - **Property 14: Derivation audit checklist completeness**
    - **Validates: Requirements 5.6**
    - Test that mandatory audit evaluates all checklist items (domain analysis, operation naming, practice integration, core elements, digital entity perspective)

  - [x] 15.4 Write property test for derivation counterfactual test coverage
    - **Property 15: Derivation counterfactual test coverage**
    - **Validates: Requirements 5.7**
    - Test that derived protocols are tested against all configured counterfactual scenarios

- [x] 16. Implement bootstrap validation mechanism
  - [x] 16.1 Create bootstrap validation in `bootstrap/validator.py`
    - Implement `bootstrap_validation()` method generating next version using current version
    - Implement version comparison detecting differences between generated and current
    - Implement anomaly detection and automatic correction
    - Generate bootstrap report with date, version, core changes, generation result comparison, anomaly records, corrections, conclusions
    - Validate SemVer compatibility (same major version)
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

  - [x] 16.2 Write property test for bootstrap version compatibility
    - **Property 18: Bootstrap version compatibility**
    - **Validates: Requirements 7.2, 7.5**
    - Test that bootstrap-generated versions maintain same major version (SemVer)

  - [x] 16.3 Write property test for bootstrap report completeness
    - **Property 19: Bootstrap report completeness**
    - **Validates: Requirements 7.4**
    - Test that bootstrap validation generates reports with all required fields

  - [x] 16.4 Write property test for recursive derivation feasibility
    - **Property 20: Recursive derivation feasibility**
    - **Validates: Requirements 7.6**
    - Test that derived protocols can successfully derive further protocols

- [x] 17. Checkpoint - Verify advanced features
  - Ensure all tests pass, verify boundary protocols, derivation, and bootstrap work correctly, ask the user if questions arise.

- [x] 18. Implement distributed evolution support
  - [x] 18.1 Create distributed coordination in `distributed/coordinator.py`
    - Implement evolution strategy selection (synchronized vs branched)
    - Implement `record_evolution_strategy()` in trace records
    - Implement `coordinate_sync_evolution()` for synchronized evolution with peer instances
    - Implement `track_branch_evolution()` for branched evolution with divergence tracking
    - Implement `merge_distributed_lessons()` merging lessons from multiple instances without duplicates
    - Implement `detect_evolution_conflicts()` detecting incompatible evolution proposals
    - Implement distributed evolution log tracking instance_id, optimization_id, application time
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5, 12.6, 12.7_

  - [x] 18.2 Write property test for distributed evolution strategy recording
    - **Property 31: Distributed evolution strategy recording**
    - **Validates: Requirements 12.2**
    - Test that evolution decisions include strategy choice (sync or branch) in trace records

  - [x] 18.3 Write property test for distributed lesson merge consistency
    - **Property 32: Distributed lesson merge consistency**
    - **Validates: Requirements 12.5**
    - Test that merging lessons from multiple instances includes all lessons without duplicates

  - [x] 18.4 Write property test for distributed evolution conflict detection
    - **Property 33: Distributed evolution conflict detection**
    - **Validates: Requirements 12.6**
    - Test that incompatible evolution proposals from different instances are detected and reported

- [x] 19. Implement configuration validation and runtime updates
  - [x] 19.1 Create configuration validator in `config/validator.py`
    - Implement `validate_config()` checking required fields, valid perspectives, valid scenarios
    - Implement validation for core philosophical principles (time_dimension, perspective_switching, possibility_space, reflexivity)
    - Implement `load_config_from_yaml()` with error reporting for invalid settings
    - Implement `update_runtime_config()` for non-core settings (perspectives, scenarios)
    - Implement `refuse_invalid_config()` rejecting configs violating core principles without override
    - _Requirements: 11.1, 11.4, 11.5, 11.6_

  - [x] 19.2 Write property test for configuration validation rejecting invalid settings
    - **Property 29: Configuration validation rejects invalid settings**
    - **Validates: Requirements 11.4**
    - Test that invalid configurations (missing fields, violating principles) are rejected with specific errors

  - [x] 19.3 Write property test for runtime configuration update effectiveness
    - **Property 30: Runtime configuration update effectiveness**
    - **Validates: Requirements 11.5**
    - Test that runtime updates to non-core settings take effect in subsequent operations

- [x] 20. Create comprehensive test suite
  - [x] 20.1 Set up Hypothesis configuration for property-based testing
    - Create `tests/property/conftest.py` with Hypothesis profile "meta_protocol" (max_examples=100, deadline=None)
    - Configure test markers for property tests
    - _Requirements: All properties_

  - [x] 20.2 Organize test files by component
    - Create `tests/unit/nucleus/Z-Microkernel/organs/meta_protocol/test_service.py`
    - Create `tests/unit/nucleus/Z-Microkernel/organs/meta_protocol/test_operations.py`
    - Create `tests/unit/nucleus/Z-Microkernel/organs/meta_protocol/test_worker.py`
    - Create `tests/unit/nucleus/Z-Microkernel/organs/meta_protocol/test_boundary.py`
    - Create `tests/property/test_properties_core.py` for properties 1-9
    - Create `tests/property/test_properties_trace.py` for properties 2-5
    - Create `tests/property/test_properties_evolution.py` for properties 10-12
    - Create `tests/property/test_properties_derivation.py` for properties 13-15
    - Create `tests/property/test_properties_distributed.py` for properties 31-34
    - _Requirements: All_

  - [x] 20.3 Write remaining property tests not covered in previous tasks
    - Property 5: Trace record query correctness (Requirements 2.6)
    - Property 6: Knowledge base loading idempotency (Requirements 3.1)
    - Property 9: Knowledge base integrity validation (Requirements 3.6)
    - Property 10: Operation completion automatic audit (Requirements 4.1)
    - Property 11: Pattern extraction consistency (Requirements 4.3, 4.4)
    - Property 12: Optimization suggestion status tracking completeness (Requirements 4.7)
    - Property 22: Custom perspective extensibility (Requirements 8.3)
    - Property 23: Perspective knowledge base isolation (Requirements 8.7)
    - Property 25: Custom scenario extensibility (Requirements 9.3)
    - Property 26: Counterfactual test record completeness (Requirements 9.7)
    - Property 34: Distributed evolution log completeness (Requirements 12.7)

  - [x] 20.4 Run full test suite and verify coverage
    - Run `python3 -m pytest tests/unit/nucleus/Z-Microkernel/organs/meta_protocol/ -v --cov=nucleus.Z_Microkernel.organs.meta_protocol --cov-report=term`
    - Run `python3 -m pytest tests/property/ -v --hypothesis-profile=meta_protocol`
    - Verify overall code coverage ≥ 80%
    - Verify core components coverage ≥ 90%
    - Verify boundary protocols coverage = 100%

- [x] 21. Checkpoint - Verify complete test coverage
  - Ensure all tests pass, verify coverage targets met, ask the user if questions arise.

- [x] 22. Create documentation and examples
  - [x] 22.1 Create README.md for meta_protocol package
    - Document purpose: cognitive enhancement service for all B-OS organs
    - Document architecture: singleton service + optional worker wrapper
    - Document integration points: D-Memory, D-Genesis, D-Execution, D-Logos, D-Immunity
    - Provide quick start example showing how organs use MetaProtocolService
    - Document all 7 cognitive operations with parameters and return values
    - _Requirements: All_

  - [x] 22.2 Add inline documentation to all public methods
    - Add docstrings to all cognitive operation methods (op1-op7)
    - Add docstrings to MetaProtocolService public methods
    - Add docstrings to MetaProtocolWorker ISynapseWorker methods
    - Add docstrings to BoundaryProtocolManager methods
    - Add docstrings to ProtocolDerivationEngine methods
    - Follow Google-style docstring format with Args, Returns, Raises sections

  - [x] 22.3 Create usage examples in `examples/` directory
    - Create example showing D-Genesis using meta-protocol for evolution decisions
    - Create example showing D-Logos using meta-protocol for process audit
    - Create example showing D-Immunity using meta-protocol for threat evaluation
    - Create example showing protocol derivation workflow
    - Create example showing bootstrap validation

- [x] 23. Integration and final wiring
  - [x] 23.1 Wire MetaProtocolService initialization into B-OS startup
    - Add optional initialization in `bin/bos_daemon/main.py` (service auto-initializes on first use)
    - Add optional MetaProtocolWorker registration to SynapseRegistry if URI access needed
    - Add logging for meta-protocol service initialization
    - _Requirements: 10.5_

  - [x] 23.2 Verify all integrations work end-to-end
    - Test D-Genesis AutonomousEvolver uses meta-protocol for evolution decisions
    - Test D-Execution AuditLedger records transparency annotations
    - Test D-Logos AlignmentEngine uses meta-protocol for process audit
    - Test D-Immunity ThreatEvaluator uses meta-protocol for assumption tracking
    - Test MetaProtocolWorker can be called via SynapseRouter with BOS-URI

  - [x] 23.3 Write end-to-end integration tests
    - Test complete flow: organ calls meta-protocol → operation executes → transparency logged to D-Execution
    - Test complete flow: D-Genesis evolution → meta-protocol analysis → decision with transparency
    - Test complete flow: external agent → BOS-URI → MetaProtocolWorker → operation → Receipt

- [x] 24. Final checkpoint - Complete system validation
  - Ensure all tests pass, verify all integrations work, verify documentation is complete, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional property-based and unit tests that can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at key milestones
- Property tests validate universal correctness properties using Hypothesis
- Unit tests validate specific examples and edge cases
- Integration tests verify component interactions
- The implementation follows the microkernel service pattern: lightweight core service that enhances existing organs rather than replacing them
- All code must follow Python ≥ 3.10 conventions, use Ruff for linting, and include YAML frontmatter docstrings
- Configuration is managed through `nucleus/Z-Spore/dna/meta_protocol_config.yaml` following B-OS DNA pattern
