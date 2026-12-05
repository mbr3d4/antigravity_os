#!/usr/bin/env python3
"""
dark_matter_graph.py - Motor Determinístico do Dark Matter Graph & Validador Epistêmico
Antigravity OS — Regra 23 do Kernel (Curiosidade Epistêmica Ativa)

Gerencia nós, arestas, hipóteses concorrentes e transições de estado epistêmico
com estrita integridade referencial, validação de regras de confirmação e blindagem de segredos.
"""

import os
import sys
import json
import re
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Tuple

# Taxonomia formal de 5 estados epistêmicos
VALID_STATES = {"UNKNOWN", "HYPOTHESIS", "SUPPORTED", "CONFIRMED", "CONTRADICTED"}

# Relações permitidas
VALID_RELATIONS = {
    "http_rest",
    "identity_auth",
    "authorization_roles",
    "messaging_amqp",
    "database_sql",
    "database_nosql",
    "grpc",
    "configuration",
    "unknown"
}

# Tipos de nós
VALID_NODE_TYPES = {
    "service",
    "workload",
    "datastore",
    "identity_provider",
    "broker",
    "external_service",
    "ingress",
    "gateway"
}

# Matriz de transições permitidas (from_state -> set(to_state))
ALLOWED_TRANSITIONS = {
    "UNKNOWN": {"HYPOTHESIS", "CONTRADICTED"},
    "HYPOTHESIS": {"SUPPORTED", "CONTRADICTED", "UNKNOWN"},
    "SUPPORTED": {"CONFIRMED", "CONTRADICTED", "HYPOTHESIS"},
    "CONFIRMED": {"CONTRADICTED", "HYPOTHESIS"},
    "CONTRADICTED": {"HYPOTHESIS"}
}

# Expressões regulares para detecção de segredos em texto claro
SECRET_PATTERNS = [
    re.compile(r'(?i)(password|passwd|pwd|secret|api_key|apikey|token|bearer)\s*[:=]\s*["\']?[a-zA-Z0-9_\-\.]{8,}'),
    re.compile(r'-----BEGIN (RSA|EC|DSA|OPENSSH|PGP|PRIVATE) KEY-----'),
    re.compile(r'(?i)hooks\.slack\.com/services/T[a-zA-Z0-9_]+/B[a-zA-Z0-9_]+/[a-zA-Z0-9_]+')
]


class EpistemicIntegrityError(Exception):
    """Lançado quando uma regra de integridade referencial ou transição epistêmica é violada."""
    pass


class SecretExposureError(Exception):
    """Lançado quando um segredo em texto claro é detectado nos payloads."""
    pass


def now_iso() -> str:
    """Retorna timestamp ISO-8601 com timezone UTC."""
    return datetime.now(timezone.utc).isoformat()


def check_no_secrets(text: str, context: str = ""):
    """Valida ausência de credenciais em texto claro."""
    if not isinstance(text, str):
        return
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            raise SecretExposureError(
                f"Violação da Regra 20 (Zero Plaintext Secrets) em {context}: Padrão sensível detectado."
            )


class DarkMatterGraph:
    """Motor de Grafo Epistêmico para Arquiteturas do Antigravity OS."""

    def __init__(self, graph_path: Optional[str] = None):
        self.workspace_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
        self.graph_path = graph_path or os.path.join(
            self.workspace_root, '.agent', 'knowledge', 'topology', 'dark_matter_graph.json'
        )
        self.data: Dict[str, Any] = {
            "schema_version": "1.0.0",
            "updated_at": now_iso(),
            "description": "Grafo de Dependências Conhecidas e Matéria Escura Arquitetural (Antigravity OS)",
            "nodes": [],
            "edges": []
        }
        if os.path.exists(self.graph_path):
            self.load()

    def load(self):
        """Carrega e valida o arquivo JSON do disco."""
        with open(self.graph_path, 'r', encoding='utf-8') as f:
            loaded = json.load(f)
        self.data = loaded
        self.validate_integrity()

    def save(self):
        """Valida e persiste atomicamente o grafo no disco."""
        self.validate_integrity()
        self.data["updated_at"] = now_iso()
        os.makedirs(os.path.dirname(self.graph_path), exist_ok=True)
        temp_path = f"{self.graph_path}.tmp"
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
        os.replace(temp_path, self.graph_path)

    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        for n in self.data["nodes"]:
            if n["id"] == node_id:
                return n
        return None

    def get_edge(self, edge_id: str) -> Optional[Dict[str, Any]]:
        for e in self.data["edges"]:
            if e["id"] == edge_id:
                return e
        return None

    def add_node(
        self,
        node_id: str,
        node_type: str,
        label: str,
        environment_scope: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Adiciona ou atualiza um nó no grafo."""
        check_no_secrets(node_id, f"node_id:{node_id}")
        check_no_secrets(label, f"label:{label}")
        if metadata:
            check_no_secrets(json.dumps(metadata), f"metadata do nó {node_id}")

        if node_type not in VALID_NODE_TYPES:
            raise EpistemicIntegrityError(f"Tipo de nó inválido: '{node_type}'. Permitidos: {VALID_NODE_TYPES}")

        existing = self.get_node(node_id)
        if existing:
            existing["type"] = node_type
            existing["label"] = label
            if environment_scope is not None:
                existing["environment_scope"] = environment_scope
            if metadata is not None:
                existing["metadata"] = metadata
            return existing

        node = {
            "id": node_id,
            "type": node_type,
            "label": label,
            "environment_scope": environment_scope or ["STAGING", "PRODUCTION"],
            "metadata": metadata or {}
        }
        self.data["nodes"].append(node)
        return node

    def add_edge(
        self,
        edge_id: str,
        source: str,
        target: str,
        relation_type: str = "unknown",
        initial_state: str = "UNKNOWN",
        scope: Optional[Dict[str, str]] = None,
        limitations: str = "",
        initial_hypotheses: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Adiciona uma aresta com validação referencial de nós existentes."""
        check_no_secrets(edge_id, f"edge_id:{edge_id}")
        check_no_secrets(limitations, f"limitations:{edge_id}")

        if initial_state not in VALID_STATES:
            raise EpistemicIntegrityError(f"Estado inicial inválido: '{initial_state}'")

        if relation_type not in VALID_RELATIONS:
            raise EpistemicIntegrityError(f"Tipo de relação inválido: '{relation_type}'")

        # Integridade referencial: nós de origem e destino devem existir
        if not self.get_node(source):
            raise EpistemicIntegrityError(f"Nó de origem não encontrado no grafo: '{source}'")
        if not self.get_node(target):
            raise EpistemicIntegrityError(f"Nó de destino não encontrado no grafo: '{target}'")

        # Se já existe, atualiza metadados básicos
        existing = self.get_edge(edge_id)
        if existing:
            existing["relation_type"] = relation_type
            if limitations:
                existing["limitations"] = limitations
            return existing

        edge = {
            "id": edge_id,
            "source": source,
            "target": target,
            "relation_type": relation_type,
            "state": initial_state,
            "scope": scope or {"environment": "STAGING"},
            "hypotheses": initial_hypotheses or [],
            "evidence_refs": [],
            "transitions": [],
            "limitations": limitations,
            "secret_references": [],
            "updated_at": now_iso()
        }
        self.data["edges"].append(edge)
        return edge

    def add_secret_reference(
        self,
        edge_id: str,
        key_ref: str,
        vault_path: Optional[str] = None,
        variable_group: Optional[str] = None,
        description: str = ""
    ):
        """Adiciona um ponteiro não-sensível a um segredo, barrando qualquer valor real."""
        check_no_secrets(key_ref, "key_ref")
        check_no_secrets(description, "description")
        edge = self.get_edge(edge_id)
        if not edge:
            raise EpistemicIntegrityError(f"Aresta não encontrada: '{edge_id}'")

        ref = {
            "key_ref": key_ref,
            "vault_path": vault_path or "",
            "variable_group": variable_group or "",
            "description": description
        }
        edge.setdefault("secret_references", []).append(ref)

    def transition_state(
        self,
        edge_id: str,
        to_state: str,
        justification: str,
        evidence_refs: Optional[List[str]] = None,
        validation_criteria: str = "",
        actor: str = "zeus",
        scope: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Executa uma transição formal na máquina de estados epistêmica com verificação de regras."""
        check_no_secrets(justification, f"justification em {edge_id}")
        check_no_secrets(validation_criteria, f"validation_criteria em {edge_id}")

        edge = self.get_edge(edge_id)
        if not edge:
            raise EpistemicIntegrityError(f"Aresta não encontrada para transição: '{edge_id}'")

        from_state = edge["state"]
        evidence_refs = evidence_refs or []

        if to_state not in VALID_STATES:
            raise EpistemicIntegrityError(f"Estado de destino inválido: '{to_state}'")

        if to_state == from_state:
            return edge  # Transição nula (idempotente)

        # Regra 1: Validação da matriz de transição
        allowed = ALLOWED_TRANSITIONS.get(from_state, set())
        if to_state not in allowed:
            raise EpistemicIntegrityError(
                f"Transição ilegal rejeitada: '{from_state}' -> '{to_state}'. "
                f"Transições permitidas a partir de '{from_state}': {allowed}"
            )

        # Regra 2: Bloqueio estrito de CONFIRMED sem evidências e critério explícito
        if to_state == "CONFIRMED":
            if not evidence_refs and not edge.get("evidence_refs"):
                raise EpistemicIntegrityError(
                    f"Violação Epistêmica: Impossível promover '{edge_id}' a CONFIRMED sem evidências físicas rastreáveis."
                )
            if not validation_criteria or len(validation_criteria.strip()) < 5:
                raise EpistemicIntegrityError(
                    f"Violação Epistêmica: Impossível promover '{edge_id}' a CONFIRMED sem critério de validação declarado."
                )

        # Regra 3: Justificativa obrigatória
        if not justification or len(justification.strip()) < 10:
            raise EpistemicIntegrityError("Justificativa de transição deve conter no mínimo 10 caracteres explicativos.")

        # Constrói registro append-only de transição
        transition_record = {
            "from_state": from_state,
            "to_state": to_state,
            "justification": justification.strip(),
            "evidence_refs": evidence_refs,
            "timestamp": now_iso(),
            "scope": scope or edge.get("scope", {}),
            "actor": actor,
            "validation_criteria": validation_criteria.strip() or "none"
        }

        # Atualiza a aresta
        edge["state"] = to_state
        edge["updated_at"] = now_iso()
        if to_state == "CONFIRMED":
            edge["last_verified_at"] = now_iso()
        for ref in evidence_refs:
            if ref not in edge["evidence_refs"]:
                edge["evidence_refs"].append(ref)

        edge.setdefault("transitions", []).append(transition_record)
        return edge

    def record_hypothesis(
        self,
        edge_id: str,
        hypothesis_id: str,
        description: str,
        supporting_evidence: Optional[List[str]] = None,
        counter_evidence: Optional[List[str]] = None,
        status: str = "active"
    ) -> Dict[str, Any]:
        """Registra uma hipótese concorrente para a aresta sem apagar as existentes."""
        check_no_secrets(description, f"hypothesis {hypothesis_id}")
        edge = self.get_edge(edge_id)
        if not edge:
            raise EpistemicIntegrityError(f"Aresta não encontrada: '{edge_id}'")

        if not re.match(r"^H[0-9]+$", hypothesis_id):
            raise EpistemicIntegrityError(f"ID de hipótese inválido: '{hypothesis_id}'. Deve seguir padrão H1, H2, etc.")

        hypotheses = edge.setdefault("hypotheses", [])
        for h in hypotheses:
            if h["id"] == hypothesis_id:
                h["description"] = description
                h["status"] = status
                if supporting_evidence:
                    h["supporting_evidence"] = list(set(h.get("supporting_evidence", []) + supporting_evidence))
                if counter_evidence:
                    h["counter_evidence"] = list(set(h.get("counter_evidence", []) + counter_evidence))
                return h

        hypo = {
            "id": hypothesis_id,
            "description": description,
            "supporting_evidence": supporting_evidence or [],
            "counter_evidence": counter_evidence or [],
            "status": status
        }
        hypotheses.append(hypo)
        return hypo

    def validate_integrity(self) -> Tuple[bool, List[str]]:
        """Executa auditoria determinística completa de integridade referencial e lógica."""
        errors = []
        node_ids = {n["id"] for n in self.data.get("nodes", [])}

        # 1. Validação de nós
        for n in self.data.get("nodes", []):
            if "id" not in n or not n["id"]:
                errors.append("Nó sem ID.")
            if n.get("type") not in VALID_NODE_TYPES:
                errors.append(f"Nó '{n.get('id')}' com tipo inválido: {n.get('type')}")

        # 2. Validação de arestas
        for e in self.data.get("edges", []):
            eid = e.get("id", "unnamed")
            if e.get("source") not in node_ids:
                errors.append(f"Aresta '{eid}': nó de origem '{e.get('source')}' não existe no grafo.")
            if e.get("target") not in node_ids:
                errors.append(f"Aresta '{eid}': nó de destino '{e.get('target')}' não existe no grafo.")
            if e.get("state") not in VALID_STATES:
                errors.append(f"Aresta '{eid}': estado '{e.get('state')}' é inválido.")
            if e.get("relation_type") not in VALID_RELATIONS:
                errors.append(f"Aresta '{eid}': tipo de relação '{e.get('relation_type')}' é inválido.")

            # Invariante: CONFIRMED exige evidências físicas
            if e.get("state") == "CONFIRMED" and not e.get("evidence_refs"):
                errors.append(f"Aresta '{eid}' está CONFIRMED mas não possui nenhuma evidence_ref associada.")

        if errors:
            raise EpistemicIntegrityError(f"Falha de integridade no Dark Matter Graph:\n" + "\n".join(f"- {err}" for err in errors))
        return True, []

    def can_ask_human(self, target_id: str) -> Tuple[bool, str]:
        """
        Guardrail Decisório Anti-Spam:
        Avalia se é lícito interrogar o operador humano sobre uma entidade/aresta.
        Retorna (Permitido: bool, Motivo: str).
        """
        edge = self.get_edge(target_id)
        if edge:
            if edge["state"] == "CONFIRMED":
                return False, f"BLOCKED_ALREADY_CONFIRMED: Aresta '{target_id}' já está confirmada com evidências."
            if edge["state"] == "CONTRADICTED" and not edge.get("hypotheses"):
                return False, "BLOCKED_NO_ACTIVE_HYPOTHESIS: Relação já refutada; formule nova hipótese antes de perguntar."
            return True, f"PERMITTED_DECISIONAL: Aresta '{target_id}' em estado '{edge['state']}' com lacuna ativa."

        node = self.get_node(target_id)
        if node:
            return False, f"BLOCKED_NODE_EXISTS: Nó '{target_id}' já existe e está catalogado no grafo."

        return True, f"PERMITTED_NEW_ENTITY: Entidade '{target_id}' não catalogada; pergunta com valor decisório."

    def summary(self) -> Dict[str, Any]:
        """Retorna resumo executivo de métricas do grafo."""
        states_count = {s: 0 for s in VALID_STATES}
        for e in self.data.get("edges", []):
            st = e.get("state", "UNKNOWN")
            states_count[st] = states_count.get(st, 0) + 1

        total_hypotheses = sum(len(e.get("hypotheses", [])) for e in self.data.get("edges", []))
        total_transitions = sum(len(e.get("transitions", [])) for e in self.data.get("edges", []))

        return {
            "total_nodes": len(self.data.get("nodes", [])),
            "total_edges": len(self.data.get("edges", [])),
            "states": states_count,
            "total_hypotheses": total_hypotheses,
            "total_transitions": total_transitions,
            "epistemic_gaps_count": states_count["UNKNOWN"] + states_count["HYPOTHESIS"],
            "confirmed_count": states_count["CONFIRMED"]
        }


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Motor do Dark Matter Graph & Validador Epistêmico")
    parser.add_argument("--validate", action="store_true", help="Valida a integridade do grafo em disco")
    parser.add_argument("--summary", action="store_true", help="Exibe resumo executivo do grafo")
    parser.add_argument("--json", action="store_true", help="Saída em JSON")
    args = parser.parse_args()

    graph = DarkMatterGraph()
    if args.validate:
        try:
            graph.validate_integrity()
            print("✅ Dark Matter Graph: Integridade referencial e epistêmica 100% válida.")
            sys.exit(0)
        except Exception as e:
            print(f"❌ Falha de validação: {e}")
            sys.exit(1)

    if args.summary:
        s = graph.summary()
        if args.json:
            print(json.dumps(s, indent=2))
        else:
            print("\n" + "="*50)
            print("🗺️  DARK MATTER GRAPH — RESUMO EXECUTIVO")
            print("="*50)
            print(f"Total de Nós: {s['total_nodes']}")
            print(f"Total de Arestas: {s['total_edges']}")
            print(f"  • UNKNOWN:       {s['states']['UNKNOWN']}")
            print(f"  • HYPOTHESIS:    {s['states']['HYPOTHESIS']}")
            print(f"  • SUPPORTED:     {s['states']['SUPPORTED']}")
            print(f"  • CONFIRMED:     {s['states']['CONFIRMED']}")
            print(f"  • CONTRADICTED:  {s['states']['CONTRADICTED']}")
            print(f"Lacunas Ativas (Gaps): {s['epistemic_gaps_count']}")
            print("="*50)
        sys.exit(0)

    parser.print_help()


if __name__ == "__main__":
    main()
