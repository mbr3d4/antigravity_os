import os
import sys

def check_root_pollution(workspace_root):
    allowed_dirs = {'.agent', 'runs', 'docs', 'infra', 'data', '_obsoleto', '.git'}
    allowed_files = {'.gitignore', 'README.md', 'antigravity-cli.py'}
    
    issues = []
    try:
        items = os.listdir(workspace_root)
        for item in items:
            item_path = os.path.join(workspace_root, item)
            if os.path.isdir(item_path):
                if item not in allowed_dirs:
                    issues.append(f"[WARNING] Diretório não permitido na raiz: {item}/")
            else:
                if item not in allowed_files:
                    issues.append(f"[WARNING] Arquivo não permitido na raiz: {item}")
    except Exception as e:
        issues.append(f"[ERROR] Não foi possível ler o diretório raiz: {e}")
        
    return issues

def check_core_directories(workspace_root):
    required_dirs = ['.agent', 'runs', 'docs', 'infra', 'data']
    issues = []
    
    for d in required_dirs:
        path = os.path.join(workspace_root, d)
        if not os.path.isdir(path):
            issues.append(f"[CRITICAL] Diretório SRE obrigatório ausente: {d}/")
            
    # Check .agent core folders
    agent_core_dirs = ['topology', 'memory', 'state', 'hooks', 'playbooks', 'rules', 'skills', 'workflows']
    agent_path = os.path.join(workspace_root, '.agent')
    if os.path.isdir(agent_path):
        for d in agent_core_dirs:
            if not os.path.isdir(os.path.join(agent_path, d)):
                issues.append(f"[CRITICAL] Subdiretório obrigatório do cérebro ausente: .agent/{d}/")

    return issues

def check_hardcoded_paths(workspace_root):
    issues = []
    directories_to_scan = [os.path.join(workspace_root, '.agent'), os.path.join(workspace_root, 'docs')]
    
    forbidden_terms = [
        'Postmortem/', 
        '.antigravity/'
    ]
    
    for d in directories_to_scan:
        if not os.path.isdir(d):
            continue
        for root, _, files in os.walk(d):
            if 'devops-templates' in root or 'temp_dashs' in root:
                continue
            for file in files:
                if not file.endswith(('.md', '.yaml', '.yml', '.py', '.json')):
                    continue
                filepath = os.path.join(root, file)
                # Ignore self and its rules file
                if filepath.endswith('sre_housekeeping.py') or filepath.endswith('platform-maintainer/SKILL.md'):
                    continue
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        for line_idx, line in enumerate(lines):
                            for term in forbidden_terms:
                                # We only alert if it is an exact obsolete match (not a newly fixed path like docs/postmortems/)
                                if term in line and 'docs/postmortems/' not in line and '~/.gemini/antigravity' not in line:
                                    issues.append(f"[WARNING] Caminho obsoleto '{term}' detectado em: {os.path.relpath(filepath, workspace_root)} (Linha {line_idx+1})")
                except Exception:
                    pass
                    
    return issues

def run_audit():
    workspace_root = sys.argv[1] if len(sys.argv) > 1 else '.'
    print("=" * 60)
    print("🚀 Iniciando Auditoria SRE de Plataforma (Platform Maintainer)")
    print("=" * 60)
    
    pollution_issues = check_root_pollution(workspace_root)
    core_issues = check_core_directories(workspace_root)
    path_issues = check_hardcoded_paths(workspace_root)
    
    all_issues = pollution_issues + core_issues + path_issues
    
    if not all_issues:
        print("\n✅ STATUS: PASSED - O workspace está perfeitamente aderente aos padrões SRE.")
        sys.exit(0)
    else:
        print("\n❌ STATUS: FAILED - Anomalias estruturais detectadas:")
        for issue in all_issues:
            if "[CRITICAL]" in issue:
                print(f"  🔴 {issue}")
            else:
                print(f"  🟡 {issue}")
        print("\nPara manter o selo de governança, o Agente Maintainer deve corrigir esses pontos.")
        sys.exit(1)

if __name__ == "__main__":
    run_audit()
