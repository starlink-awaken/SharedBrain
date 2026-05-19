---
Type: Tutorial
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-21'
Authority: docs/AGENTS.md
Layer: L2
Summary: Create custom roles and workers in B-OS - extend the system with specialized capabilities.
Tags:
  - tutorial
  - custom
  - roles
  - workers
  - advanced
---

## 0. 形式化摘要 ≝

```logic
Document(Tutorial03) :
    Define(Goal)    : 创建自定义 Role 和 Worker 扩展 B-OS
    Define(Scope)   : Role 定义、Worker 实现、Capability 分配
□ (Tutorial_Complete ↔ User_created_working_custom_role)
```

---

# Tutorial 3: Custom Roles and Workers

> **Level**: Intermediate  
> **Time**: 20 minutes  
> **Prerequisites**: [Tutorial 2: Using Swarm](tutorial-02-swarm.md)

---

## What You'll Learn

By the end of this tutorial, you'll be able to:

- ✅ Understand Role and Worker concepts
- ✅ Create a custom Role
- ✅ Create a custom Worker
- ✅ Assign capabilities to your Role
- ✅ Use your custom Role in tasks

---

## Concepts

### Role vs Worker

| Concept | What It Is | Analogy |
|---------|-----------|---------|
| **Role** | Set of capabilities and permissions | Job title (e.g., "Doctor") |
| **Worker** | Entity that executes tasks | Person doing the job |
| **Capability** | Specific skill or permission | Medical license, scalpel skills |

```mermaid
flowchart TB
    subgraph "Role: @DataScientist"
        Cap1[Capability: python]
        Cap2[Capability: pandas]
        Cap3[Capability: ml]
    end
    
    subgraph "Worker: ds-worker-1"
        W1[Execute Tasks]
    end
    
    Role -->|assigns| Cap1
    Role -->|assigns| Cap2
    Role -->|assigns| Cap3
    
    Role -.->|worn by| W1
```

---

## Exercise 1: Create a Custom Role

### Define Your Role

Create a role file:

```bash
mkdir -p ~/.config/bos/roles
```

```yaml
# ~/.config/bos/roles/data-scientist.yaml
name: "@DataScientist"
description: "Specialized in data analysis and machine learning"
version: "1.0.0"

capabilities:
  - name: python
    level: expert
  - name: pandas
    level: expert
  - name: numpy
    level: expert
  - name: scikit-learn
    level: intermediate
  - name: matplotlib
    level: intermediate

permissions:
  - read: "D-Memory/facts/*"
  - write: "D-Memory/facts/analysis/*"
  - execute: "D-Execution/workers/python/*"

resources:
  max_memory: "8G"
  max_cpu: 4
  max_task_time: 3600

constraints:
  - "Requires Python 3.11+"
  - "GPU optional for deep learning"
```

### Register the Role

```bash
# Register with B-OS
bos role register ~/.config/bos/roles/data-scientist.yaml

# Verify registration
bos role list
```

**Expected Output**:
```
Registered Roles:
  - @DataScientist (v1.0.0) - Specialized in data analysis and machine learning
  - @Developer (builtin)
  - @Operator (builtin)
  - @Prime (builtin)
```

---

## Exercise 2: Possess Your Role

### Activate the Role

```bash
# Possess the role
bos possess @DataScientist

# Verify possession
bos whoami
```

**Expected Output**:
```
Active Role: @DataScientist
Capabilities:
  - python (expert)
  - pandas (expert)
  - numpy (expert)
  - scikit-learn (intermediate)
  - matplotlib (intermediate)
```

### Test Role Capabilities

```bash
# This task will use your role's capabilities
bos task submit --intent "python: import pandas as pd; print(pd.__version__)"
```

---

## Exercise 3: Create a Custom Worker

### Worker Definition

Create a worker configuration:

```yaml
# ~/.config/bos/workers/ds-worker.yaml
name: "ds-worker-1"
description: "Data Science specialized worker"
version: "1.0.0"

type: python
executor: sandbox

roles:
  - @DataScientist

capabilities:
  - python
  - pandas
  - numpy
  - scikit-learn
  - matplotlib
  - jupyter

environment:
  python_version: "3.11"
  packages:
    - pandas==2.0.0
    - numpy==1.24.0
    - scikit-learn==1.3.0
    - matplotlib==3.7.0
    - jupyter==1.0.0

resources:
  memory: "8G"
  cpu: 4
  disk: "50G"

sandbox:
  type: container
  image: "python:3.11-slim"
  network: restricted
```

### Deploy the Worker

```bash
# Deploy worker
bos worker deploy ~/.config/bos/workers/ds-worker.yaml

# Check worker status
bos worker list
```

**Expected Output**:
```
Deployed Workers:
  - ds-worker-1: READY (Role: @DataScientist)
  - default-worker-1: READY (Role: @Developer)
  - default-worker-2: READY (Role: @Developer)
```

---

## Exercise 4: Role-Based Task Routing

### Submit Role-Specific Tasks

```bash
# This task will be routed to ds-worker-1 automatically
bos task submit \
  --intent "python: analyze dataset.csv and generate report" \
  --role @DataScientist

# Check which worker executed it
bos task status <task-id> | grep Worker
```

### Compare with Generic Worker

```bash
# Generic task (any worker)
bos task submit \
  --intent "echo 'Hello World'"

# Specialized task (specific worker)
bos task submit \
  --intent "python: train_model(data)" \
  --role @DataScientist
```

---

## Exercise 5: Create a Domain-Specific Role

### Example: Web Scraper Role

```yaml
# ~/.config/bos/roles/web-scraper.yaml
name: "@WebScraper"
description: "Specialized in web scraping and data extraction"
version: "1.0.0"

capabilities:
  - name: http
    level: expert
  - name: selenium
    level: expert
  - name: beautifulsoup
    level: expert
  - name: scrapy
    level: intermediate
  - name: proxy-rotation
    level: intermediate

permissions:
  - read: "D-Memory/facts/web/*"
  - write: "D-Memory/facts/scraped/*"
  - execute: "D-Execution/workers/sandbox/*"

constraints:
  - "Rate limiting: 1 request per second"
  - "User-Agent rotation required"
  - "Respect robots.txt"
```

### Register and Test

```bash
# Register
bos role register ~/.config/bos/roles/web-scraper.yaml

# Possess
bos possess @WebScraper

# Test
bos task submit \
  --intent "scrape https://example.com and extract all links" \
  --role @WebScraper
```

---

## Exercise 6: Role Hierarchy

### Inheriting from Base Roles

```yaml
# ~/.config/bos/roles/senior-developer.yaml
name: "@SeniorDeveloper"
description: "Experienced developer with deployment privileges"
version: "1.0.0"

extends: "@Developer"  # Inherit all Developer capabilities

capabilities:
  # Additional capabilities
  - name: kubernetes
    level: expert
  - name: terraform
    level: intermediate
  - name: ci-cd
    level: expert

permissions:
  # Additional permissions
  - write: "D-Execution/deployments/*"
  - execute: "D-Execution/workers/production/*"

constraints:
  - "Code review required for production"
  - "Two-factor auth required"
```

### Role Tree

```mermaid
flowchart TB
    Root[@Base]
    Dev[@Developer]
    Senior[@SeniorDeveloper]
    Data[@DataScientist]
    
    Root --> Dev
    Root --> Data
    Dev --> Senior
```

---

## Exercise 7: Dynamic Capability Assignment

### Grant Temporary Capabilities

```bash
# Grant temporary access
bos role grant @DataScientist temporary:gpu-access --duration 1h

# Use GPU
bos task submit \
  --intent "python: train_neural_network()" \
  --role @DataScientist \
  --require gpu

# Revoke after use
bos role revoke @DataScientist temporary:gpu-access
```

---

## Best Practices

### Role Design Principles

1. **Single Responsibility**: Each role should have a clear purpose
2. **Least Privilege**: Only grant necessary permissions
3. **Versioning**: Use semantic versioning for roles
4. **Documentation**: Document capabilities and constraints

### Worker Design

1. **Resource Limits**: Set appropriate memory/CPU limits
2. **Sandboxing**: Always use sandboxed execution
3. **Health Checks**: Implement proper health endpoints
4. **Logging**: Log all actions for audit

### Security

```yaml
# Good: Limited permissions
permissions:
  - read: "D-Memory/facts/public/*"
  - write: "D-Memory/facts/temp/*"

# Bad: Overly broad
permissions:
  - read: "D-Memory/*"  # Too broad!
  - write: "*"          # Dangerous!
```

---

## Troubleshooting

### "Role not found"

**Problem**: Role not registered

**Solution**:
```bash
# Check registration
bos role list

# Re-register
bos role register ~/.config/bos/roles/your-role.yaml

# Check file syntax
bos role validate ~/.config/bos/roles/your-role.yaml
```

### "Capability not available"

**Problem**: Worker doesn't have required capability

**Solution**:
```bash
# Check role capabilities
bos role show @YourRole

# Update worker
bos worker update ds-worker-1 --add-capability missing-capability
```

### "Permission denied"

**Problem**: Role lacks required permission

**Solution**:
```bash
# Check current permissions
bos role show @YourRole --permissions

# Edit role file to add permission
# Then re-register
bos role update ~/.config/bos/roles/your-role.yaml
```

---

## Quick Reference

```bash
# Role management
bos role list                    # List all roles
bos role show @RoleName          # Show role details
bos role register <file.yaml>    # Register new role
bos role update <file.yaml>      # Update existing role
bos role delete @RoleName        # Delete role

# Possession
bos possess @RoleName            # Activate role
bos unpossess                    # Release role
bos whoami                       # Show current role

# Worker management
bos worker list                  # List workers
bos worker deploy <file.yaml>    # Deploy worker
bos worker scale <name> --replicas N
bos worker logs <name>
```

---

## Example: Complete Data Pipeline Role

```yaml
name: "@DataEngineer"
description: "End-to-end data pipeline specialist"
version: "1.0.0"

capabilities:
  - python
  - pandas
  - sqlalchemy
  - airflow
  - dbt
  - kafka

permissions:
  # Data sources
  - read: "D-Harvest/sources/*"
  
  # Transformations
  - write: "D-Memory/facts/transformed/*"
  
  # Pipeline execution
  - execute: "D-Execution/pipelines/*"
  
  # Monitoring
  - read: "D-Monitoring/metrics/*"

resources:
  max_memory: "16G"
  max_cpu: 8
  max_task_time: 7200

workflows:
  - name: "ETL Pipeline"
    steps:
      - extract
      - transform
      - load
      - validate
  
  - name: "Stream Processing"
    steps:
      - consume
      - process
      - persist
```

---

## Next Steps

- **[User Manual](../02-user-manual/user-manual.md)** - Complete feature reference
- **[Developer Guide](../../02-developers/README.md)** - Build custom extensions
- **[CLI Guide](../03-guides/cli-guide.md)** - Advanced CLI usage

---

*Last Updated: 2026-03-21*  
*Previous: [Tutorial 2: Using Swarm](tutorial-02-swarm.md)*
