# 📜 Master Scripts Documentation

This directory contains the central automation and validation scripts used across the workspace.

---

## 🛠️ Main Scripts

### 1. `verify_all.py`
**Purpose**: Comprehensive verification of the entire project state.
- Runs security scans, linting, schema validation, and E2E tests.
- **Usage**: `python .agent/scripts/verify_all.py . --url <baseUrl>`

### 2. `checklist.py`
**Purpose**: Light-weight, priority-based project audit.
- Focuses on "Critical" and "Warning" blockers.
- **Usage**: `python .agent/scripts/checklist.py .`

### 3. `security_redactor.py`
**Purpose**: Identifies and redacts sensitive information in logs and YAML files.
- **Usage**: `python .agent/scripts/security_redactor.py <directory_or_file>`

### 4. `generate_map.py`
**Purpose**: Refreshes the `PROJECT_MAP.md` index of all files in the repository.
- **Usage**: `python .agent/scripts/generate_map.py`

---

## 🛡️ SRE Safety Note
All scripts that interact with live cluster data or production configurations are designed to be "read-only" or "safe-output-only". No script performs destructive operations without explicit approval or pipeline execution.
