#!/usr/bin/env python3
"""
Workspace Auditor (Héstia) - Source of Truth Enforcer
Esse script verifica se a árvore de diretórios do workspace SRE está de acordo
com a documentação oficial (docs/PROJECT_DOCS_GUIDE.md) e ajuda os agentes a
localizarem os diretórios corretos para salvar arquivos.
"""

import os
import sys
import argparse
from pathlib import Path

# Configuração da Fonte da Verdade
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
DOCS_GUIDE_PATH = WORKSPACE_ROOT / "docs" / "PROJECT_DOCS_GUIDE.md"

# Diretórios raízes obrigatórios
MANDATORY_ROOT_DIRS = ["data", "docs", "infra", "runs", ".agent"]

# Arquivos permitidos na raiz (whitelist)
ROOT_WHITELIST = [
    "README.md",
    "ROADMAP_AGENTES.md",
    "GEMINI.md",
    "PROJECT_MAP.md",
    "antigravity-cli.py",
    "run_simulation.sh",
    ".gitignore"
]

# Mapa de localização heurístico (Keyword -> Path)
LOCATE_MAP = {
    "roadmap": "docs/sre-analysis/Roadmap/",
    "backlog": "docs/sre-analysis/Roadmap/",
    "postmortem": "docs/postmortems/",
    "runbook": "docs/runbooks/",
    "dashboard": "docs/sre-analysis/dashboards/",
    "metric": "data/metrics/",
    "alert": "docs/sre-analysis/alerts/",
    "dump": "data/dumps/",
    "script": "infra/scripts/",
    "pipeline": "infra/devops/pipelines/",
    "knowledge": "docs/",
    "state": "runs/"
}

def check_mandatory_dirs():
    """Verifica se as raízes documentadas existem."""
    missing = []
    for d in MANDATORY_ROOT_DIRS:
        if not (WORKSPACE_ROOT / d).is_dir():
            missing.append(d)
    return missing

def find_orphan_files():
    """Busca arquivos indesejados (ex: .md, .yaml) na raiz do projeto."""
    orphans = []
    for item in WORKSPACE_ROOT.iterdir():
        if item.is_file():
            if item.name not in ROOT_WHITELIST and not item.name.startswith("."):
                # Se for .md, .yaml, .json solto na raiz, é flagrado
                if item.suffix in [".md", ".yaml", ".yml", ".json", ".txt"]:
                    orphans.append(item.name)
    return orphans

def audit():
    """Executa a auditoria completa do workspace."""
    print("🏛️ [Héstia] Iniciando auditoria do Workspace da Lab Platform...")
    print(f"📍 Raiz detectada: {WORKSPACE_ROOT}\n")
    
    missing_dirs = check_mandatory_dirs()
    orphans = find_orphan_files()
    
    issues_found = False
    
    if missing_dirs:
        issues_found = True
        print("❌ [FALHA] Diretórios raiz obrigatórios ausentes:")
        for d in missing_dirs:
            print(f"   - {d}/")
    else:
        print("✅ [OK] Todos os diretórios raiz obrigatórios (data, docs, infra, runs) estão presentes.")
        
    if orphans:
        issues_found = True
        print("\n❌ [FALHA] Arquivos órfãos detectados na raiz do projeto (Violação do TIER 0):")
        for f in orphans:
            print(f"   - {f}")
        print("\n💡 Ação Exigida: Remova ou mova estes arquivos para o diretório correto (use 'locate').")
    else:
        print("✅ [OK] Nenhum arquivo órfão solto na raiz.")
        
    if issues_found:
        sys.exit(1)
    else:
        print("\n🎉 Auditoria concluída. O Templo está higienizado.")
        sys.exit(0)

def locate(keyword):
    """Localiza o diretório oficial para um dado contexto."""
    keyword = keyword.lower()
    
    for key, path in LOCATE_MAP.items():
        if key in keyword:
            abs_path = WORKSPACE_ROOT / path
            print(f"📂 Caminho Oficial: {abs_path}")
            sys.exit(0)
            
    print(f"⚠️ Não encontrei um diretório explícito para '{keyword}'.")
    print("💡 Regras Gerais:")
    print("   - Documentação, análises e roadmaps: docs/")
    print("   - Manifestos, Kustomize e Scripts: infra/")
    print("   - Artefatos temporários de execução de agente: runs/")
    sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Workspace Auditor SRE (Héstia)")
    subparsers = parser.add_subparsers(dest="command", help="Comandos disponíveis")
    
    # Audit command
    subparsers.add_parser("audit", help="Audita a higiene da árvore de diretórios")
    
    # Locate command
    locate_parser = subparsers.add_parser("locate", help="Encontra o diretório correto para um arquivo")
    locate_parser.add_argument("keyword", help="Palavra-chave (ex: roadmap, runbook, script)")

    args = parser.parse_args()

    if args.command == "audit":
        audit()
    elif args.command == "locate":
        locate(args.keyword)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
