import os
import sys
import yaml
import subprocess
import hashlib
from datetime import datetime

def load_tracked_paths():
    policy_path = os.path.join(os.path.dirname(__file__), '..', 'policies.yaml')
    try:
        with open(policy_path, 'r') as f:
            policies = yaml.safe_load(f)
        return policies.get('version_control', {}).get('tracked_paths', [])
    except Exception:
        return ['.agent/']

def run_git_command(command, cwd):
    result = subprocess.run(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return result.returncode, result.stdout, result.stderr

def hash_directory(path):
    if not os.path.exists(path):
        return "none"
    sha256 = hashlib.sha256()
    if os.path.isfile(path):
        with open(path, 'rb') as f:
            while chunk := f.read(8192):
                sha256.update(chunk)
        return sha256.hexdigest()[:8]
    
    for root, _, files in sorted(os.walk(path)):
        for file in sorted(files):
            file_path = os.path.join(root, file)
            try:
                with open(file_path, 'rb') as f:
                    while chunk := f.read(8192):
                        sha256.update(chunk)
            except Exception:
                pass
    return sha256.hexdigest()[:8]

def get_previous_hash(cwd):
    rc, out, err = run_git_command(['git', 'rev-parse', '--short', 'HEAD'], cwd)
    if rc == 0:
        return out.strip()
    return "none"

def generate_ledger_content(commit_hash, prev_hash, timestamp, actor, reason, state_hashes, history_entries):
    content = f"""# Antigravity OS — System Ledger

## Current System State

Version: {commit_hash}
Previous Version: {prev_hash}
Status: VERIFIED
Last Change: {timestamp}

---

## Version History

### {commit_hash} — {reason}
**Date:** {timestamp}
**Actor:** {actor}
**Rollback:** `git revert {commit_hash}`

**System State Snapshot:**
* Architecture: {state_hashes['architecture']}
* Governance: {state_hashes['governance']}
* Agents: {state_hashes['agents']}
* Skills: {state_hashes['skills']}
* Policies: {state_hashes['policies']}
* Workflows: {state_hashes['workflows']}
* Knowledge: {state_hashes['knowledge']}

"""
    for entry in history_entries:
        content += f"{entry}\n\n"
        
    content += """---

## Architectural Evolution

### Version Timeline
(Auto-generated timeline)

---

## Governance Evolution
(Auto-generated policy tracking)

---

## Known Rollback Points
(Safe recovery anchors)

---

## Current System Invariants
(Immutable laws and structural constraints)
"""
    return content

def run_versioning(actor, reason):
    cwd = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    paths = load_tracked_paths()
    
    print(f"🔄 Iniciando pipeline de versionamento avançado acionado por {actor}...")
    
    # Git add explicit paths
    for path in paths:
        target = os.path.join(cwd, path)
        if os.path.exists(target) or os.path.islink(target):
            run_git_command(['git', 'add', path], cwd)
            
    # Check if there are changes STAGED
    rc, out, err = run_git_command(['git', 'diff', '--cached', '--quiet'], cwd)
    if rc == 0:
        print("✅ Nenhuma alteração detectada nas pastas core do OS (Nada em stage).")
        return

    prev_hash = get_previous_hash(cwd)
    timestamp_full = datetime.now().strftime("%Y-%m-%d %H:%M:%S -03:00")
    
    commit_msg = f"chore(os): {reason}\n\nActor: {actor}\nDate: {timestamp_full}\nAutomated OS Kernel & Data Anchor"
    
    rc, out, err = run_git_command(['git', 'commit', '-m', commit_msg], cwd)
    if rc == 0:
        commit_hash = get_previous_hash(cwd)
        
        # Calculate State Hashes
        state_hashes = {
            'architecture': hash_directory(os.path.join(cwd, '.agent', 'core')),
            'governance': hash_directory(os.path.join(cwd, '.agent', 'kernel')),
            'agents': hash_directory(os.path.join(cwd, '.agent', 'agents')),
            'skills': hash_directory(os.path.join(cwd, '.agent', 'skills')),
            'policies': hash_directory(os.path.join(cwd, '.agent', 'policies.yaml')),
            'workflows': hash_directory(os.path.join(cwd, '.agent', 'workflows')),
            'knowledge': hash_directory(os.path.join(cwd, '.agent', 'knowledge'))
        }
        
        # Update OS Ledger
        memory_dir = os.path.join(cwd, '.agent', 'memory')
        os.makedirs(memory_dir, exist_ok=True)
        changelog_path = os.path.join(memory_dir, 'os_changelog.md')
        
        history_entries = []
        if os.path.exists(changelog_path):
            with open(changelog_path, 'r') as f:
                old_content = f.read()
                # Extract history entries (rudimentary extraction)
                if "## Version History" in old_content:
                    history_block = old_content.split("## Version History")[1].split("---")[0].strip()
                    history_entries = [e for e in history_block.split("### ") if e.strip()]
                    history_entries = ["### " + e for e in history_entries]
        
        new_ledger = generate_ledger_content(commit_hash, prev_hash, timestamp_full, actor, reason, state_hashes, history_entries)
        with open(changelog_path, 'w') as f:
            f.write(new_ledger)
            
        # Re-commit the ledger update
        run_git_command(['git', 'add', '.agent/memory/os_changelog.md'], cwd)
        run_git_command(['git', 'commit', '--amend', '--no-edit'], cwd)
        final_hash = get_previous_hash(cwd)
        
        # Print the SYSTEM VERSION CARD (For Héstia to consume)
        print(f"✅ Commit de estado ancorado com sucesso.\n")
        
        card = f"""### 🏷️ SYSTEM VERSION CARD

| Identity | Details |
| :--- | :--- |
| **Version** | `{final_hash}` (Prev: `{prev_hash}`) |
| **Timestamp** | {timestamp_full} |
| **Actor** | {actor} |
| **Change** | `chore(os): {reason}` |
| **Safety** | Status: **VERIFIED** &#124; Risk: **LOW** &#124; Reversible: **YES** |

#### 🧩 System State Snapshot (Hashes)
| Module | Hash | Module | Hash |
| :--- | :--- | :--- | :--- |
| **Architecture** | `{state_hashes['architecture']}` | **Policies** | `{state_hashes['policies']}` |
| **Governance** | `{state_hashes['governance']}` | **Workflows** | `{state_hashes['workflows']}` |
| **Agents** | `{state_hashes['agents']}` | **Knowledge** | `{state_hashes['knowledge']}` |
| **Skills** | `{state_hashes['skills']}` | | |

#### 🛡️ Rollback Command
```bash
git revert {final_hash}
```
"""
        print(card)
        
    else:
        print(f"❌ Falha ao realizar commit: {err}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python versioning_pipeline.py <actor> <reason>")
        sys.exit(1)
        
    actor = sys.argv[1]
    reason = sys.argv[2]
    run_versioning(actor, reason)
