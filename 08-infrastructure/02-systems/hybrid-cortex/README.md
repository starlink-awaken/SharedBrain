---
Type: System
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/02-systems/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
---

# HC-1: Hybrid Cortex Architecture

## Overview
Hybrid Cortex (HC-1) is the next-generation reasoning engine for SharedBrain. It moves beyond simple LLM calls to a structured, layered cognitive architecture.

## Layers

### L0: Adapter (The Mouth)
- **Role**: Unified interface for LLM providers.
- **Supported**: Ollama (Local), Gemini (Google), Claude (Anthropic).
- **Features**: Streaming, Tool Calling, JSON Mode.

### L1: Router (The Gatekeeper)
- **Role**: Intelligent request routing based on privacy, complexity, and cost.
- **Logic**:
  - **Privacy High**: Route to Local (Ollama).
  - **Complexity High**: Route to Frontier (Claude/Gemini Pro).
  - **Speed Critical**: Route to Flash/Haiku.

### L2: Memory Bridge (The Hippocampus)
- **Role**: Integration with Mnemosyne 2.0.
- **Features**:
  - **Short-term**: Context window management.
  - **Long-term**: Vector retrieval (RAG).
  - **Episodic**: Session history.

### L3: Reasoning Engine (The Prefrontal Cortex)
- **Role**: Core cognitive processing.
- **Modes**:
  - **Intuition (Fast)**: Direct answer (System 1).
  - **Analysis (Slow)**: Step-by-step reasoning (System 2).
  - **Synthesis (Creative)**: Multi-model consensus.

### L4: Context Pipeline (The Thalamus)
- **Role**: Input processing and context enrichment.
- **Features**: Prompt engineering, context injection, output formatting.

## Usage
```python
from hybrid_cortex import HybridCortex

cortex = HybridCortex()
response = cortex.process("What is the meaning of life?", mode="analysis")
print(response)
```
