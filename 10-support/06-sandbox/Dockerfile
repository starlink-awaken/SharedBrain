FROM node:20-slim

# Install Python & basic tools
RUN apt-get update && apt-get install -y python3 python3-pip && rm -rf /var/lib/apt/lists/*

# Set up Workspace
WORKDIR /app

# Pre-set Environment for Sovereignty
ENV SHAREDBRAIN_SANDBOX=1
ENV PYTHONPATH=/app/core:/app/standards

# Default Metadata
LABEL project="SharedBrain"
LABEL version="5.0.0"
LABEL tier="B"

# Entry point will be dynamically overridden by manager
CMD ["python3", "-c", "print('SharedBrain Drone Active')"]
