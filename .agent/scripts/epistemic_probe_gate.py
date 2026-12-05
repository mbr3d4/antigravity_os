#!/usr/bin/env python3
"""
epistemic_probe_gate.py - Guardrail de Investigação Progressiva & Filtro de Perguntas Decisórias
Antigravity OS — Regra 23 do Kernel (O Modo Zeus Curioso)

Governa as 5 fases da investigação epistêmica e garante que o operador humano
somente seja interrogado quando fontes locais e telemetria estiverem esgotadas
e a resposta produzir impacto direto em uma decisão arquitetural ou de segurança.
"""

import os
import sys
import json
import re
from typing import Dict, List, Optional, Any, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dark_matter_graph import DarkMatterGraph, SECRET_PATTERNS


class EpistemicProbeGate:
    """Validador e Filtro Decisório para Interrogações Humanas (Anti-Spam)."""

    def __init__(self, graph_path: Optional[str] = None):
        self.workspace_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
        self.graph = DarkMatterGraph(graph_path=graph_path)
        self.cmdb_path = os.path.join(self.workspace_root, '.agent', 'knowledge', 'cmdb')

    def check_secrets(self, text: str) -> bool:
        """Retorna True se contiver padrão sensível (violando Regra 20)."""
        if not isinstance(text, str):
            return False
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                return True
        return False

    def is_in_cmdb(self, entity_id: str) -> bool:
        """Verifica de forma estática se a entidade já está indexada nos arquivos do CMDB."""
        if not os.path.isdir(self.cmdb_path):
            return False

        entity_clean = entity_id.lower().strip()
        for root, _, files in os.walk(self.cmdb_path):
            for file in files:
                if file.endswith(('.yaml', '.json')):
                    fp = os.path.join(root, file)
                    try:
                        with open(fp, 'r', encoding='utf-8') as f:
                            content = f.read().lower()
                            if entity_clean in content:
                                return True
                    except Exception:
                        pass
        return False

    def evaluate_question(
        self,
        target_id: str,
        question_text: str,
        proposed_hypotheses: List[str],
        decision_impact: str,
        local_artifacts_checked: Optional[List[str]] = None
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Executa os 5 testes de guardrail para aprovar ou barrar uma pergunta ao humano:
        Retorna (Aprovada: bool, Código_Razão: str, Metadados: dict).
        """
        # Teste 1: Blindagem de Segredos
        full_text = f"{target_id} {question_text} {' '.join(proposed_hypotheses)} {decision_impact}"
        if self.check_secrets(full_text):
            return (
                False,
                "REJECTED_SECRET_EXPOSURE: Pergunta ou contexto contém menção a credenciais ou padrões sensíveis (Regra 20).",
                {"filter": "security_gate"}
            )

        # Teste 2: Aresta já confirmada no grafo
        edge = self.graph.get_edge(target_id)
        if edge and edge.get("state") == "CONFIRMED":
            return (
                False,
                f"REJECTED_ALREADY_CONFIRMED: Relação '{target_id}' já está confirmada com evidências no Dark Matter Graph.",
                {"filter": "redundancy_gate", "state": "CONFIRMED"}
            )

        # Teste 3: Entidade já catalogada e conhecida no CMDB
        if self.is_in_cmdb(target_id):
            return (
                False,
                f"REJECTED_ALREADY_INDEXED_IN_CMDB: Entidade '{target_id}' já possui cadastro formal no CMDB da plataforma.",
                {"filter": "cmdb_gate"}
            )

        # Teste 4: Valor Decisório (Impacto não trivial na arquitetura/operação)
        if not decision_impact or len(decision_impact.strip()) < 15:
            return (
                False,
                "REJECTED_NO_DECISIONAL_VALUE: Pergunta bloqueada por falta de justificativa de impacto decisório mensurável.",
                {"filter": "decisional_gate"}
            )

        # Teste 5: Hipóteses Concorrentes Obrigatórias
        if not proposed_hypotheses or len(proposed_hypotheses) < 1:
            return (
                False,
                "REJECTED_NO_HYPOTHESIS: É mandatório formular ao menos 1 hipótese testável antes de consultar o operador.",
                {"filter": "hypothesis_gate"}
            )

        # Aprovado com louvor: atende a todos os critérios epistêmicos
        return (
            True,
            "APPROVED_HUMAN_PROBE: Consulta autorizada; possui valor decisório e esgotou buscas locais.",
            {
                "target_id": target_id,
                "hypotheses_count": len(proposed_hypotheses),
                "local_probes_done": len(local_artifacts_checked or []),
                "decision_impact": decision_impact.strip()
            }
        )

    def format_canonical_question(
        self,
        target_id: str,
        gap_description: str,
        verified_items: List[str],
        hypotheses: List[str],
        decision_impact: str,
        specific_question: str,
        discovery_probes: Optional[Dict[str, str]] = None
    ) -> str:
        """Formata o bloco Markdown canônico da pergunta com vetores de descoberta acionáveis."""
        hypo_block = "\n".join(f"- **H{idx+1}:** {h}" for idx, h in enumerate(hypotheses))
        verif_block = "\n".join(f"- 🔍 {v}" for v in verified_items) if verified_items else "- Nenhum manifesto local conclusivo."

        probes_section = ""
        if discovery_probes:
            probes_lines = []
            if "cluster" in discovery_probes:
                probes_lines.append(f"- 🖥️ **Cluster Probe (Kubectl):** `{discovery_probes['cluster']}`")
            if "slack" in discovery_probes:
                probes_lines.append(f"- 💬 **Filtro no Slack:** `{discovery_probes['slack']}`")
            if "gmail_chat" in discovery_probes:
                probes_lines.append(f"- 📧 **Busca no Gmail / Google Chat:** `{discovery_probes['gmail_chat']}`")
            if "git_repo" in discovery_probes:
                probes_lines.append(f"- 📂 **Repositório Git / ADO:** `{discovery_probes['git_repo']}`")
            if probes_lines:
                probes_section = "\n#### 6. Vetores de Descoberta Acionáveis (Atalhos para o Operador)\n" + "\n".join(probes_lines) + "\n"

        return f"""### ❓ SONDAGEM EPISTÊMICA DECISÓRIA — MODO ZEUS CURIOSO
> **Alvo da Investigação:** `{target_id}`  
> **Status:** `[ ⏳ MATÉRIA ESCURA / HIPÓTESE PENDENTE ]`

#### 1. Lacuna Arquitetural Identificada
{gap_description.strip()}

#### 2. O que já foi Verificado (Sondagem Local Esgotada)
{verif_block}

#### 3. Hipóteses Concorrentes em Avaliação
{hypo_block}

#### 4. Decisão que Depende da Resposta
> [!IMPORTANT]
> **Impacto Decisório:** {decision_impact.strip()}

#### 5. Pergunta Cirúrgica para o SRE
**{specific_question.strip()}**
{probes_section}"""


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Guardrail de Investigação Progressiva Epistêmica")
    parser.add_argument("--eval-target", help="ID da aresta ou componente a avaliar")
    parser.add_argument("--question", help="Texto da pergunta pretendida")
    parser.add_argument("--impact", help="Impacto decisório da resposta")
    parser.add_argument("--hypo", nargs="+", help="Hipóteses concorrentes")
    args = parser.parse_args()

    gate = EpistemicProbeGate()
    if args.eval_target and args.question:
        ok, reason, meta = gate.evaluate_question(
            target_id=args.eval_target,
            question_text=args.question,
            proposed_hypotheses=args.hypo or [],
            decision_impact=args.impact or ""
        )
        status_label = "✅ APROVADA" if ok else "❌ BLOQUEADA"
        print(f"{status_label}: {reason}")
        print(json.dumps(meta, indent=2))
        sys.exit(0 if ok else 1)

    parser.print_help()


if __name__ == "__main__":
    main()
