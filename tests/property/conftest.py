"""
---
Type: TestConfiguration
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Test
Summary: "Hypothesis configuration for property-based testing"
---

Property-Based Testing Configuration
====================================

This module configures Hypothesis for property-based testing of the
Meta-Protocol Engine. It defines test profiles and shared fixtures.
"""

from hypothesis import settings

# Register the meta_protocol profile for property-based tests
settings.register_profile(
    "meta_protocol",
    max_examples=100,
    deadline=None,  # No deadline for complex property tests
    print_blob=True,  # Print failing examples for debugging
)

# Use the meta_protocol profile by default
settings.load_profile("meta_protocol")
