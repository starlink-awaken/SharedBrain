with open("tests/unit/organs/D-Execution/test_vision_digestor.py") as f:
    content = f.read()

old_schema = """            \"\"\"CREATE TABLE IF NOT EXISTS metabolic_particles (
                id TEXT PRIMARY KEY,
                parent_id TEXT,
                root_id TEXT,
                intent TEXT,
                stage TEXT,
                birth_time REAL,
                assignment_time REAL,
                completion_time REAL,
                estimated_eu REAL,
                actual_eu REAL,
                symphony_phase INTEGER,
                priority INTEGER,
                dependencies TEXT,
                payload TEXT,
                output TEXT,
                error_log TEXT
            )\"\"\""""

new_schema = """            \"\"\"CREATE TABLE IF NOT EXISTS metabolic_particles (
                id TEXT PRIMARY KEY,
                parent_id TEXT,
                root_id TEXT,
                intent TEXT,
                stage TEXT,
                birth_time REAL,
                assignment_time REAL,
                completion_time REAL,
                estimated_eu REAL,
                actual_eu REAL,
                expected_nectar REAL,
                required_capabilities TEXT,
                retry_count INTEGER,
                max_retries INTEGER,
                created_at REAL,
                symphony_phase INTEGER,
                priority INTEGER,
                dependencies TEXT,
                payload TEXT,
                output TEXT,
                error_log TEXT
            )\"\"\""""

content = content.replace(old_schema, new_schema)

with open("tests/unit/organs/D-Execution/test_vision_digestor.py", "w") as f:
    f.write(content)
