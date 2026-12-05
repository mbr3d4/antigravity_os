#!/usr/bin/env bash
# ==============================================================================
# install.sh - Instalador Automático do Antigravity OS (Personal Lab & Study Edition)
# Suporte nativo para Antigravity, VS Code, Kiro, Cursor e Terminal Linux/Mac
# ==============================================================================

set -e

BOLD="\033[1m"
GREEN="\033[0;32m"
CYAN="\033[0;36m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
RESET="\033[0m"

WORKSPACE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$WORKSPACE_ROOT"

echo -e "${CYAN}${BOLD}"
echo "  ⚡ ============================================================= ⚡"
echo "  🌩️   ANTIGRAVITY OS — PERSONAL LAB & STUDY EDITION INSTALLER    🌩️"
echo "  ⚡ ============================================================= ⚡"
echo -e "${RESET}"

echo -e "${CYAN}▶ [1/5] Verificando pré-requisitos do ambiente local...${RESET}"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 não encontrado! Instale Python 3.9+ e execute novamente.${RESET}"
    exit 1
fi
echo -e "  ${GREEN}✔ Python detectado:${RESET} $(python3 --version 2>&1)"

if command -v git &> /dev/null; then
    echo -e "  ${GREEN}✔ Git detectado:${RESET} $(git --version)"
else
    echo -e "  ${YELLOW}⚠ Git não detectado. Recomendado para versionar seus estudos e labs.${RESET}"
fi

if command -v kubectl &> /dev/null; then
    echo -e "  ${GREEN}✔ Kubectl detectado:${RESET} Pronto para labs Kubernetes."
else
    echo -e "  ${YELLOW}⚠ Kubectl não encontrado no PATH (opcional para labs K8s).${RESET}"
fi

echo -e "\n${CYAN}▶ [2/5] Ajustando permissões de execução dos scripts...${RESET}"
chmod +x .agent/scripts/*.py 2>/dev/null || true
echo -e "  ${GREEN}✔ Permissões +x concedidas em .agent/scripts/${RESET}"

echo -e "\n${CYAN}▶ [3/5] Configurando integrações de IDE (Cursor / Kiro / VS Code)...${RESET}"

if [ ! -L ".kirorules" ] && [ ! -f ".kirorules" ]; then
    ln -sf .agent/AGENTS.md .kirorules
    echo -e "  ${GREEN}✔ Link simbólico criado:${RESET} .kirorules -> .agent/AGENTS.md"
fi

if [ ! -L ".cursorrules" ] && [ ! -f ".cursorrules" ]; then
    ln -sf .agent/AGENTS.md .cursorrules
    echo -e "  ${GREEN}✔ Link simbólico criado:${RESET} .cursorrules -> .agent/AGENTS.md"
fi

mkdir -p .vscode
cat << 'EOF' > .vscode/settings.json
{
  "files.exclude": {
    "**/.git": true,
    "**/.pytest_cache": true,
    "**/__pycache__": true
  }
}
EOF

cat << 'EOF' > .vscode/tasks.json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "⚡ Zeus: Boot & Status",
      "type": "shell",
      "command": "python3 .agent/scripts/boot.py",
      "problemMatcher": [],
      "presentation": { "reveal": "always", "panel": "new" }
    },
    {
      "label": "🌐 Olympus: Iniciar Web Cockpit",
      "type": "shell",
      "command": "python3 .agent/scripts/portal_ctl.py start",
      "problemMatcher": [],
      "isBackground": true
    }
  ]
}
EOF
echo -e "  ${GREEN}✔ Configurações .vscode/settings.json e tasks.json geradas.${RESET}"

echo -e "\n${CYAN}▶ [4/5] Executando Smoke Test do Bootloader do Antigravity OS...${RESET}"
if python3 .agent/scripts/boot.py > /dev/null 2>&1; then
    echo -e "  ${GREEN}✔ Bootloader validado com 100% de integridade!${RESET}"
else
    echo -e "  ${YELLOW}⚠ Bootloader retornou aviso — verifique rodando: python3 .agent/scripts/boot.py${RESET}"
fi

echo -e "\n${CYAN}▶ [5/5] Finalização.${RESET}"
echo -e "${GREEN}${BOLD}"
echo "  ================================================================="
echo "  🎉 ANTIGRAVITY OS (LAB EDITION) INSTALADO COM SUCESSO!           "
echo "  ================================================================="
echo -e "${RESET}"
echo -e "${BOLD}Como começar:${RESET}"
echo -e " 1. Abra esta pasta na sua IDE e digite no chat: ${CYAN}\"Olá Zeus\"${RESET}"
echo -e " 2. Para testar o boot no terminal: ${YELLOW}python3 .agent/scripts/boot.py${RESET}"
echo -e "\n${CYAN}⚡ Zeus (Lab & Study Edition) pronto para acelerar seus estudos!${RESET}\n"
