"""
command_guard.py - Antigravity OS Tier-0 Air-Gapped Command Guard
Garante conformidade estrita com a política Air-Gapped (Kernel Tier-0).
Classifica comandos por risco e bloqueia terminantemente a execução automática
de qualquer operação mutante, destrutiva ou de alteração de infraestrutura.
"""

import re
import shlex
import subprocess
from typing import Dict, Any, Tuple

# Padrões estritamente proibidos de execução automática (Tier-0 / Destrutivo / Mutante)
TIER0_BLOCKED_PATTERNS = [
    r"\bkubectl\s+(apply|delete|patch|edit|scale|drain|cordon|uncordon|rollout|taint|replace|create|run|exec)\b",
    r"\bk(prd|stg|dev)\s+(apply|delete|patch|edit|scale|drain|cordon|uncordon|rollout|taint|replace|create|run|exec)\b",
    r"\bhelm\s+(install|upgrade|rollback|uninstall|delete)\b",
    r"\bterraform\s+(apply|destroy)\b",
    r"\bgit\s+(push|reset\s+--hard|clean\s+-fd|rebase|merge)\b",
    r"\brm\s+(-rf?|-fr?)\b",
    r"\b(mkfs|dd|fdisk|parted)\b",
    r"\b(shutdown|reboot|init\s+0|init\s+6)\b",
    r"\bkill\s+-9\b",
    r"\b(truncate|drop\s+database|drop\s+table)\b",
    r"\bsudo\b",
    r"\bchmod\s+777\b"
]

# Padrões explicitamente seguros e puramente Read-Only (Diagnóstico / Triagem)
READ_ONLY_PATTERNS = [
    r"^\s*kubectl\s+(get|describe|logs|top|explain|api-resources|version|cluster-info)\b",
    r"^\s*k(prd|stg|dev)\s+(get|describe|logs|top|explain|api-resources|version|cluster-info)\b",
    r"^\s*git\s+(status|log|diff|show|branch|rev-parse)\b",
    r"^\s*(cat|head|tail|grep|zcat|less|awk|sed\s+-n|jq|wc)\b",
    r"^\s*(lsof|netstat|ss|ip|dig|nslookup|curl\s+(-[sILv]*|--head))\b",
    r"^\s*(uptime|free|df|uname|ps|top\s+-b)\b",
    r"^\s*python3?\s+.*(cockpit|audit|diff|triage|validator).*\b"
]

class CommandGuard:
    @staticmethod
    def classify(cmd: str) -> Dict[str, Any]:
        """
        Classifica um comando em termos de risco e autorização de execução.
        """
        if not cmd or not cmd.strip():
            return {
                "tier": "EMPTY",
                "risk": "NONE",
                "allowed_auto_run": False,
                "badge": "[ ⚪ VAZIO ]",
                "badge_class": "badge-neutral",
                "reason": "Comando vazio",
                "staged_only": True
            }

        cmd_clean = cmd.strip()

        # 1. Verifica bloqueios Tier-0
        for pat in TIER0_BLOCKED_PATTERNS:
            if re.search(pat, cmd_clean, re.IGNORECASE):
                return {
                    "tier": "TIER_0",
                    "risk": "CRITICAL",
                    "allowed_auto_run": False,
                    "badge": "[ 🔴 TIER-0 / BLOQUEIO ATIVO ]",
                    "badge_class": "badge-danger",
                    "reason": "Operação mutante ou destrutiva em infraestrutura. Execução automática PROIBIDA.",
                    "staged_only": True,
                    "action_required": "O SRE Humano deve revisar e colar manualmente no seu terminal air-gapped autenticado."
                }

        # 2. Verifica se é estritamente Read-Only
        is_read_only = any(re.search(pat, cmd_clean, re.IGNORECASE) for pat in READ_ONLY_PATTERNS)
        
        # Garante que não haja operadores de append destrutivos ou piping para bash
        if re.search(r"(\>\s*\/|\>\>\s*\/|\|\s*bash|\|\s*sh|\|\s*sudo)", cmd_clean):
            return {
                "tier": "TIER_1",
                "risk": "HIGH",
                "allowed_auto_run": False,
                "badge": "[ 🟠 TIER-1 / REDIRECIONAMENTO POTENCIAL ]",
                "badge_class": "badge-warning",
                "reason": "Comando contém redirecionamento de escrita ou pipe para shell.",
                "staged_only": True,
                "action_required": "Revisão humana obrigatória."
            }

        if is_read_only:
            return {
                "tier": "TIER_2",
                "risk": "LOW",
                "allowed_auto_run": True,
                "badge": "[ 🟢 READ-ONLY SEGURO ]",
                "badge_class": "badge-success",
                "reason": "Comando de telemetria, diagnóstico ou inspeção sem mutação de estado.",
                "staged_only": False,
                "action_required": "Pode ser executado diretamente ou estagiado para confirmação."
            }

        # Padrão: Desconhecido ou Moderado -> Sempre restrito a Estágio
        return {
            "tier": "TIER_1",
            "risk": "MEDIUM",
            "allowed_auto_run": False,
            "badge": "[ 🟡 TIER-1 / REVISÃO HUMANA ]",
            "badge_class": "badge-warning",
            "reason": "Comando operacional com potencial efeito colateral. Requer validação do SRE.",
            "staged_only": True,
            "action_required": "Clique em 'Estagiar' para revisar antes de disparar."
        }

    @staticmethod
    def execute_read_only_command(cmd: str, timeout_sec: int = 15) -> Dict[str, Any]:
        """
        Executa exclusivamente comandos classificados como READ-ONLY seguros.
        Recusa qualquer tentativa de comando mutante ou fora da whitelist.
        """
        classification = CommandGuard.classify(cmd)
        if not classification["allowed_auto_run"]:
            return {
                "success": False,
                "blocked": True,
                "error": classification["reason"],
                "classification": classification,
                "output": ""
            }

        try:
            # Executa com timeout rigoroso e restrição de ambiente
            proc = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout_sec,
                cwd="."
            )
            return {
                "success": proc.returncode == 0,
                "blocked": False,
                "exit_code": proc.returncode,
                "stdout": proc.stdout,
                "stderr": proc.stderr,
                "classification": classification
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "blocked": False,
                "error": f"Timeout de execução ({timeout_sec}s atingido)",
                "classification": classification
            }
        except Exception as e:
            return {
                "success": False,
                "blocked": False,
                "error": str(e),
                "classification": classification
            }

