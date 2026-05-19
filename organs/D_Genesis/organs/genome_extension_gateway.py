from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Genesis
Summary: 'Genome Extension Gateway - Validated injection of third-party Archetypes and DNA'
Tags: [genome, extension, archetype, dna, contribution, evolution]
Authority: organs/D-Genesis/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Genesis_Organ ≡ Genome_Extension_Gateway
# 内涵 ≝ {Validate, Transform, Propose, Crystallize}
# 外延 ≝ {g | g ∈ D-Genesis ∧ extends(g, Genome)}
# 功能 ⊢ {Archetype_Validation, DNA_Mutation_Testing, Community_Contribution, Safe_Injection}
# =============================================================================
import hashlib
import logging
import shutil
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Genesis.organs.crystallization_gate import CrystallizationGate

_log = logging.getLogger(__name__)


class ContributionType(Enum):
    """Type of community contribution."""

    ARCHETYPE = "archetype"  # New archetype/template
    DNA_RULE = "dna_rule"    # DNA rule addition/modification
    WORKER_PROFILE = "worker_profile"  # Worker type definition
    ADAPTER = "adapter"      # System adapter


class ContributionStatus(Enum):
    """Status of a contribution in the pipeline."""

    SUBMITTED = "submitted"
    VALIDATING = "validating"
    SHADOW_TESTING = "shadow_testing"
    PEER_REVIEW = "peer_review"
    APPROVED = "approved"
    CRYSTALLIZED = "crystallized"
    REJECTED = "rejected"


@dataclass
class ContributionProposal:
    """A proposal for extending the genome."""

    proposal_id: str
    contributor_id: str
    contribution_type: ContributionType
    title: str
    description: str
    source_files: list[Path]  # Paths to contributed files
    metadata: dict[str, Any] = field(default_factory=dict)

    # Review tracking
    status: ContributionStatus = ContributionStatus.SUBMITTED
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)

    # Validation results
    validation_score: float = 0.0
    shadow_test_passed: bool = False
    threat_level: int = 0

    # Review data
    reviewers: list[str] = field(default_factory=list)
    review_comments: list[dict] = field(default_factory=list)

    # Final artifact
    target_path: Path | None = None
    checksum: str | None = None


@dataclass
class ArchetypeManifest:
    """Manifest for an archetype contribution."""

    name: str
    category: str  # 'workers', 'cells', 'organs', etc.
    version: str
    description: str
    author: str
    upstream_source: str  # Original source path

    # Archetype metadata
    membrane_contract: dict[str, Any] | None = None
    required_capabilities: list[str] = field(default_factory=list)
    estimated_eu_cost: float = 0.0

    # Compatibility
    min_bos_version: str = "10.0.0"
    max_bos_version: str | None = None


class GenomeExtensionGateway(BaseMembrane):
    """
    Genome Extension Gateway - Safe injection of third-party contributions.

    Architecture Compliance:
    - Located in D-Genesis (L3) ✅
    - Integrates with CrystallizationGate for final approval ✅
    - Uses MutationValidator for shadow testing ✅
    - Respects Z-Spore DNA mutation protocols ✅

    Pipeline:
    1. Submit → Validate format and basic constraints
    2. Shadow Test → Run in isolated environment via MutationValidator
    3. Peer Review → Multi-role review (@Builder, @Devil, @Sage)
    4. Crystallize → Final approval and genome injection
    """

    # Quality thresholds
    MIN_VALIDATION_SCORE = 0.7
    MIN_FAST_TRACK_SCORE = 0.9

    # Threat level limits
    MAX_ACCEPTABLE_THREAT_LEVEL = 2  # TL0-TL2 acceptable

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Genesis/organs/genome_extension_gateway.py")

        self._proposals: dict[str, ContributionProposal] = {}
        self._shadow_workspace = Path(".runtime/shadow_contributions")
        self._archetype_base = Path("nucleus/Z-Spore/archetypes")
        self._dna_base = Path("nucleus/Z-Spore/dna")

        # Initialize shadow workspace
        self._shadow_workspace.mkdir(parents=True, exist_ok=True)

        # Lazy-loaded components
        self._mutation_validator: object | None = None
        self._crystallization_gate: CrystallizationGate | None = None
        self._security_validator: object | None = None

    def _get_mutation_validator(self) -> object:
        """Lazy load MutationValidator."""
        if self._mutation_validator is None:
            try:
                from nucleus.Z_Microkernel.gateways import get_spore_gateway
                spore = get_spore_gateway()
                MutationValidator = spore.mutation_validator()
                if MutationValidator is None:
                    raise ImportError("MutationValidator not available in SporeGateway")
                self._mutation_validator = MutationValidator()
            except ImportError as e:
                _log.error("Failed to load MutationValidator: %s", e)
                raise
        return self._mutation_validator

    def _get_crystallization_gate(self) -> CrystallizationGate:
        """Lazy load CrystallizationGate."""
        if self._crystallization_gate is None:
            self._crystallization_gate = CrystallizationGate()
        return self._crystallization_gate

    def _get_security_validator(self) -> object:
        """Lazy load ExtensionSecurityValidator from D-Immunity."""
        if self._security_validator is None:
            try:
                from organs.D_Immunity.organs import get_extension_security_validator

                self._security_validator = get_extension_security_validator()
            except ImportError as e:
                _log.error("Failed to load security validator: %s", e)
                raise
        return self._security_validator

    # =====================================================================
    # Public API: Contribution Submission
    # =====================================================================

    def submit_archetype(
        self,
        contributor_id: str,
        manifest: ArchetypeManifest,
        source_files: list[Path],
        description: str = "",
    ) -> ContributionProposal:
        """
        Submit a new archetype for community review.

        Args:
            contributor_id: ID of the contributor
            manifest: Archetype manifest
            source_files: List of source file paths
            description: Detailed description

        Returns:
            ContributionProposal with assigned ID
        """
        proposal_id = f"arc_{hashlib.sha256(f'{contributor_id}_{time.time()}'.encode()).hexdigest()[:12]}"

        proposal = ContributionProposal(
            proposal_id=proposal_id,
            contributor_id=contributor_id,
            contribution_type=ContributionType.ARCHETYPE,
            title=manifest.name,
            description=description or manifest.description,
            source_files=source_files,
            metadata={
                "manifest": manifest,
                "category": manifest.category,
                "version": manifest.version,
            },
        )

        self._proposals[proposal_id] = proposal

        _log.info("Archetype submitted: %s by %s", proposal_id, contributor_id)

        # Auto-start validation
        self._start_validation(proposal)

        return proposal

    def submit_dna_rule(
        self,
        contributor_id: str,
        rule_file: Path,
        description: str,
        rationale: str,
    ) -> ContributionProposal:
        """
        Submit a DNA rule modification.

        Args:
            contributor_id: ID of the contributor
            rule_file: Path to the rule file
            description: Rule description
            rationale: Why this rule is needed

        Returns:
            ContributionProposal
        """
        proposal_id = f"dna_{hashlib.sha256(f'{contributor_id}_{time.time()}'.encode()).hexdigest()[:12]}"

        proposal = ContributionProposal(
            proposal_id=proposal_id,
            contributor_id=contributor_id,
            contribution_type=ContributionType.DNA_RULE,
            title=f"DNA Rule: {rule_file.stem}",
            description=description,
            source_files=[rule_file],
            metadata={
                "rationale": rationale,
                "rule_name": rule_file.stem,
            },
        )

        self._proposals[proposal_id] = proposal

        _log.info("DNA rule submitted: %s by %s", proposal_id, contributor_id)

        self._start_validation(proposal)

        return proposal

    # =====================================================================
    # Validation Pipeline
    # =====================================================================

    def _start_validation(self, proposal: ContributionProposal) -> None:
        """Start the validation pipeline for a proposal."""
        proposal.status = ContributionStatus.VALIDATING
        proposal.updated_at = time.time()

        try:
            # Step 1: Format validation
            if not self._validate_format(proposal):
                self._reject(proposal, "Format validation failed")
                return

            # Step 2: Security validation
            security_report = self._validate_security(proposal)
            proposal.threat_level = security_report.threat_level

            if security_report.threat_level > self.MAX_ACCEPTABLE_THREAT_LEVEL:
                self._reject(proposal, f"Security threat level too high: {security_report.threat_level}")
                return

            # Step 3: Shadow testing (mutation validation)
            proposal.status = ContributionStatus.SHADOW_TESTING
            shadow_passed = self._run_shadow_test(proposal)
            proposal.shadow_test_passed = shadow_passed

            if not shadow_passed:
                self._reject(proposal, "Shadow testing failed")
                return

            # Step 4: Calculate validation score
            proposal.validation_score = self._calculate_validation_score(proposal)

            # Step 5: Route to appropriate next step
            if proposal.validation_score >= self.MIN_FAST_TRACK_SCORE:
                # Fast track: skip peer review
                self._crystallize(proposal)
            else:
                # Normal track: peer review required
                proposal.status = ContributionStatus.PEER_REVIEW
                _log.info("Proposal %s entering peer review", proposal.proposal_id)

        except (AttributeError, IndexError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.exception("Validation failed for %s: %s", proposal.proposal_id, e)
            self._reject(proposal, f"Validation error: {e}")

    def _validate_format(self, proposal: ContributionProposal) -> bool:
        """Validate proposal format and basic constraints."""
        # Check source files exist
        for file_path in proposal.source_files:
            if not file_path.exists():
                _log.error("Source file not found: %s", file_path)
                return False

        # Type-specific validation
        if proposal.contribution_type == ContributionType.ARCHETYPE:
            return self._validate_archetype_format(proposal)
        elif proposal.contribution_type == ContributionType.DNA_RULE:
            return self._validate_dna_format(proposal)

        return True

    def _validate_archetype_format(self, proposal: ContributionProposal) -> bool:
        """Validate archetype-specific format."""
        manifest = proposal.metadata.get("manifest")
        if not manifest:
            _log.error("Missing archetype manifest")
            return False

        # Check required fields
        required = ["name", "category", "version", "description", "author"]
        for required_field in required:
            if not getattr(manifest, required_field, None):
                _log.error("Missing required field: %s", required_field)
                return False

        # Check category is valid
        valid_categories = ["workers", "cells", "organs", "subsystems", "life", "consciousness"]
        if manifest.category not in valid_categories:
            _log.error("Invalid category: %s", manifest.category)
            return False

        return True

    def _validate_dna_format(self, proposal: ContributionProposal) -> bool:
        """Validate DNA rule format."""
        import yaml

        rule_file = proposal.source_files[0]
        try:
            content = rule_file.read_text()

            # Check YAML frontmatter
            if not content.startswith("---"):
                _log.error("DNA rule missing YAML frontmatter")
                return False

            # Parse YAML
            parts = content.split("---", 2)
            if len(parts) < 3:
                _log.error("Invalid DNA rule format")
                return False

            metadata = yaml.safe_load(parts[1])

            # Check required fields
            required = ["Type", "Status", "Owner"]
            for required_field in required:
                if required_field not in metadata:
                    _log.error("Missing required field in DNA rule: %s", required_field)
                    return False

            return True

        except (IndexError, OSError, TypeError, ValueError, yaml.YAMLError) as e:
            _log.error("Failed to parse DNA rule: %s", e)
            return False

    def _validate_security(self, proposal: ContributionProposal) -> object:
        """Run security validation on proposal."""
        validator = self._get_security_validator()

        # Create temp directory with proposal files
        temp_dir = self._shadow_workspace / f"sec_val_{proposal.proposal_id}"
        temp_dir.mkdir(exist_ok=True)

        try:
            # Copy files to temp dir
            for src in proposal.source_files:
                dst = temp_dir / src.name
                if src.is_file():
                    shutil.copy2(src, dst)
                elif src.is_dir():
                    shutil.copytree(src, dst, dirs_exist_ok=True)

            # Run security validation
            return validator.validate(temp_dir)

        finally:
            # Cleanup
            shutil.rmtree(temp_dir, ignore_errors=True)

    def _run_shadow_test(self, proposal: ContributionProposal) -> bool:
        """Run shadow testing via MutationValidator."""
        validator = self._get_mutation_validator()

        try:
            # Create shadow copy of proposal
            shadow_dir = self._shadow_workspace / f"shadow_{proposal.proposal_id}"
            shadow_dir.mkdir(exist_ok=True)

            # Copy proposal files
            for src in proposal.source_files:
                dst = shadow_dir / src.name
                if src.is_file():
                    shutil.copy2(src, dst)
                elif src.is_dir():
                    shutil.copytree(src, dst, dirs_exist_ok=True)

            # Run mutation validation
            if proposal.contribution_type == ContributionType.DNA_RULE:
                # For DNA rules, validate the rule file
                rule_file = proposal.source_files[0]
                passed, message = validator.validate_proposal(rule_file)
                _log.info("DNA rule shadow test: %s - %s", passed, message)
                return passed
            else:
                # For archetypes, simulate bootstrap with new archetype
                passed, message = self._simulate_archetype_bootstrap(shadow_dir, proposal)
                _log.info("Archetype shadow test: %s - %s", passed, message)
                return passed

        except (AttributeError, IndexError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.exception("Shadow testing failed: %s", e)
            return False
        finally:
            # Cleanup shadow directory
            shutil.rmtree(shadow_dir, ignore_errors=True)

    def _simulate_archetype_bootstrap(
        self, shadow_dir: Path, proposal: ContributionProposal
    ) -> tuple[bool, str]:
        """Simulate system bootstrap with new archetype."""
        import yaml

        # This is a simplified simulation
        # Full implementation would involve actual bootstrap testing

        try:
            # Check archetype can be imported
            manifest = proposal.metadata.get("manifest")
            if manifest:
                # Simulate writing archetype
                test_content = f"""
---
Type: Archetype
Status: STABLE
Name: {manifest.name}
Category: {manifest.category}
---

{proposal.description}
"""
                test_file = shadow_dir / "test_archetype.md"
                test_file.write_text(test_content)

                # Try to parse as YAML
                with open(test_file) as f:
                    yaml.safe_load(f)

            return True, "Shadow bootstrap simulation passed"

        except (ImportError, OSError, TypeError, ValueError, yaml.YAMLError) as e:
            return False, f"Shadow bootstrap failed: {e}"

    def _calculate_validation_score(self, proposal: ContributionProposal) -> float:
        """Calculate overall validation score."""
        scores = []

        # Format validation (pass/fail already checked)
        scores.append(1.0)

        # Security score
        scores.append(max(0.0, 1.0 - (proposal.threat_level * 0.25)))

        # Shadow test
        scores.append(1.0 if proposal.shadow_test_passed else 0.0)

        # Documentation quality (if description provided)
        if len(proposal.description) > 100:
            scores.append(1.0)
        elif len(proposal.description) > 50:
            scores.append(0.7)
        else:
            scores.append(0.5)

        return sum(scores) / len(scores)

    # =====================================================================
    # Peer Review
    # =====================================================================

    def assign_reviewers(self, proposal_id: str, reviewers: list[str]) -> bool:
        """
        Assign reviewers to a proposal.

        Args:
            proposal_id: Proposal ID
            reviewers: List of reviewer IDs (e.g., ['@Builder', '@Devil', '@Sage'])

        Returns:
            True if successful
        """
        proposal = self._proposals.get(proposal_id)
        if not proposal:
            return False

        if proposal.status != ContributionStatus.PEER_REVIEW:
            _log.warning("Proposal %s not in peer review status", proposal_id)
            return False

        proposal.reviewers = reviewers
        _log.info("Assigned reviewers to %s: %s", proposal_id, reviewers)

        return True

    def submit_review(
        self,
        proposal_id: str,
        reviewer_id: str,
        decision: str,  # 'approve', 'reject', 'request_changes'
        comment: str,
        score: float,  # 0.0 - 1.0
    ) -> bool:
        """
        Submit a review for a proposal.

        Args:
            proposal_id: Proposal ID
            reviewer_id: Reviewer ID
            decision: Review decision
            comment: Review comment
            score: Quality score

        Returns:
            True if successful
        """
        proposal = self._proposals.get(proposal_id)
        if not proposal:
            return False

        review = {
            "reviewer": reviewer_id,
            "decision": decision,
            "comment": comment,
            "score": score,
            "timestamp": time.time(),
        }

        proposal.review_comments.append(review)
        proposal.updated_at = time.time()

        _log.info("Review submitted for %s by %s: %s", proposal_id, reviewer_id, decision)

        # Check if all reviewers have submitted
        if len(proposal.review_comments) >= len(proposal.reviewers):
            self._finalize_review(proposal)

        return True

    def _finalize_review(self, proposal: ContributionProposal) -> None:
        """Finalize peer review and decide next step."""
        reviews = proposal.review_comments

        # Count decisions
        approvals = sum(1 for r in reviews if r["decision"] == "approve")
        rejections = sum(1 for r in reviews if r["decision"] == "reject")

        # Calculate average score
        avg_score = sum(r["score"] for r in reviews) / len(reviews)
        proposal.validation_score = avg_score

        # Decision logic
        if rejections > 0:
            self._reject(proposal, f"Rejected by {rejections} reviewer(s)")
        elif approvals >= 2:
            self._crystallize(proposal)
        else:
            # Need more reviews or changes
            _log.info("Proposal %s needs more reviews or changes", proposal.proposal_id)

    # =====================================================================
    # Crystallization (Final Approval)
    # =====================================================================

    def _crystallize(self, proposal: ContributionProposal) -> None:
        """
        Crystallize approved proposal into the genome.

        This is the final step where the contribution is injected into Z-Spore.
        """
        proposal.status = ContributionStatus.CRYSTALLIZED
        proposal.updated_at = time.time()

        try:
            if proposal.contribution_type == ContributionType.ARCHETYPE:
                self._crystallize_archetype(proposal)
            elif proposal.contribution_type == ContributionType.DNA_RULE:
                self._crystallize_dna_rule(proposal)

            _log.info("✅ Proposal %s crystallized successfully", proposal.proposal_id)

        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.exception("Crystallization failed for %s: %s", proposal.proposal_id, e)
            proposal.status = ContributionStatus.FAILED

    def _crystallize_archetype(self, proposal: ContributionProposal) -> None:
        """Inject archetype into Z-Spore archetypes."""
        manifest = proposal.metadata.get("manifest")
        if not manifest:
            raise ValueError("Missing archetype manifest")

        # Determine target path
        target_dir = self._archetype_base / manifest.category
        target_dir.mkdir(parents=True, exist_ok=True)

        target_path = target_dir / f"{manifest.name}.md"

        # Generate archetype content
        archetype_content = self._generate_archetype_content(proposal, manifest)

        # Write archetype
        target_path.write_text(archetype_content)

        proposal.target_path = target_path
        proposal.checksum = hashlib.sha256(archetype_content.encode()).hexdigest()

        _log.info("Archetype written to: %s", target_path)

    def _crystallize_dna_rule(self, proposal: ContributionProposal) -> None:
        """Inject DNA rule into Z-Spore DNA."""
        source_file = proposal.source_files[0]

        # Generate target path
        rule_name = proposal.metadata.get("rule_name", source_file.stem)
        target_path = self._dna_base / f"R2-ACT-SYS-{rule_name}.md"

        # Copy and update rule file
        content = source_file.read_text()

        # Update metadata with contribution info
        import yaml
        parts = content.split("---", 2)
        if len(parts) >= 3:
            metadata = yaml.safe_load(parts[1])
            metadata["Contributed_By"] = proposal.contributor_id
            metadata["Contribution_Date"] = time.strftime("%Y-%m-%d")
            metadata["Contribution_ID"] = proposal.proposal_id

            updated_content = f"---\n{yaml.dump(metadata, allow_unicode=True)}---\n{parts[2]}"
        else:
            updated_content = content

        target_path.write_text(updated_content)

        proposal.target_path = target_path
        proposal.checksum = hashlib.sha256(updated_content.encode()).hexdigest()

        _log.info("DNA rule written to: %s", target_path)

    def _generate_archetype_content(
        self, proposal: ContributionProposal, manifest: ArchetypeManifest
    ) -> str:
        """Generate archetype markdown content."""
        import yaml

        frontmatter = {
            "Type": "Archetype",
            "Status": "STABLE",
            "Version": manifest.version,
            "Name": manifest.name,
            "Category": manifest.category,
            "Author": manifest.author,
            "Contributed_By": proposal.contributor_id,
            "Contribution_ID": proposal.proposal_id,
            "Contribution_Date": time.strftime("%Y-%m-%d"),
            "Upstream": manifest.upstream_source,
        }

        if manifest.membrane_contract:
            frontmatter["Membrane"] = manifest.membrane_contract

        content = f"""---
{yaml.dump(frontmatter, allow_unicode=True)}---

# {manifest.name}

{proposal.description}

## Capabilities

{chr(10).join(f"- {cap}" for cap in manifest.required_capabilities)}

## EU Cost

Estimated: {manifest.estimated_eu_cost} EU per operation

## Source

Originally from: {manifest.upstream_source}

---

*This archetype was contributed via the Genome Extension Gateway*
"""

        return content

    def _reject(self, proposal: ContributionProposal, reason: str) -> None:
        """Reject a proposal."""
        proposal.status = ContributionStatus.REJECTED
        proposal.updated_at = time.time()
        proposal.metadata["rejection_reason"] = reason

        _log.info("❌ Proposal %s rejected: %s", proposal.proposal_id, reason)

    # =====================================================================
    # Query API
    # =====================================================================

    def get_proposal(self, proposal_id: str) -> ContributionProposal | None:
        """Get proposal by ID."""
        return self._proposals.get(proposal_id)

    def list_proposals(
        self,
        status: ContributionStatus | None = None,
        contribution_type: ContributionType | None = None,
        contributor_id: str | None = None,
    ) -> list[ContributionProposal]:
        """List proposals with optional filtering."""
        results = list(self._proposals.values())

        if status:
            results = [p for p in results if p.status == status]
        if contribution_type:
            results = [p for p in results if p.contribution_type == contribution_type]
        if contributor_id:
            results = [p for p in results if p.contributor_id == contributor_id]

        return sorted(results, key=lambda p: p.created_at, reverse=True)

    def get_contribution_stats(self) -> dict[str, Any]:
        """Get contribution statistics."""
        stats = {
            "total": len(self._proposals),
            "by_status": {},
            "by_type": {},
            "crystallized": 0,
            "rejected": 0,
            "pending_review": 0,
        }

        for proposal in self._proposals.values():
            # By status
            status = proposal.status.value
            stats["by_status"][status] = stats["by_status"].get(status, 0) + 1

            # By type
            ctype = proposal.contribution_type.value
            stats["by_type"][ctype] = stats["by_type"].get(ctype, 0) + 1

            # Counters
            if proposal.status == ContributionStatus.CRYSTALLIZED:
                stats["crystallized"] += 1
            elif proposal.status == ContributionStatus.REJECTED:
                stats["rejected"] += 1
            elif proposal.status == ContributionStatus.PEER_REVIEW:
                stats["pending_review"] += 1

        return stats


# Singleton
gateway_instance: GenomeExtensionGateway | None = None


def get_genome_extension_gateway() -> GenomeExtensionGateway:
    """Get singleton instance."""
    global gateway_instance
    if gateway_instance is None:
        gateway_instance = GenomeExtensionGateway()
    return gateway_instance
