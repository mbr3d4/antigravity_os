#!/usr/bin/env python3
"""
ivp_epistemic_bridge.py - Ponte de Integração entre o IVP (Aletheia), CMDB (Héstia) e Dark Matter Graph
Antigravity OS — Regra 23 do Kernel & Standard KRN-STD-005

Conecta o fluxo de incidentes (runs/) e o auditor independente (Aletheia)
ao Grafo de Matéria Escura, garantindo que diagnósticos consultem a topologia
e que incidentes resolvidos promovam o aprendizado arquitetural determinístico.
"""

import os
import sys
import json
from typing import Dict, List, Optional, Any, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dark_matter_graph import DarkMatterGraph, EpistemicIntegrityError


class IVPEpistemicBridge:
    """Orquestra a consulta e atualização do Dark Matter Graph pelo IVP e Héstia."""

    def __init__(self, graph_path: Optional[str] = None):
        self.graph = DarkMatterGraph(graph_path=graph_path)

    def enrich_knowledge_bundle(self, component_ids: List[str]) -> Dict[str, Any]:
        """
        Fase 1 (Héstia): Enriquece o Knowledge Bundle do incidente com a topologia conhecida,
        as arestas de matéria escura (UNKNOWN) e as hipóteses ativas relacionadas.
        """
        bundle = {
            "queried_components": component_ids,
            "confirmed_dependencies": [],
            "dark_matter_gaps": [],
            "contradicted_paths": [],
            "active_hypotheses": []
        }

        component_set = set(component_ids)

        for edge in self.graph.data.get("edges", []):
            src = edge.get("source")
            tgt = edge.get("target")

            # Verifica se a aresta se conecta a algum componente pesquisado
            if src in component_set or tgt in component_set:
                edge_info = {
                    "edge_id": edge["id"],
                    "source": src,
                    "target": tgt,
                    "relation_type": edge.get("relation_type"),
                    "state": edge.get("state"),
                    "scope": edge.get("scope", {})
                }

                if edge["state"] == "CONFIRMED":
                    bundle["confirmed_dependencies"].append(edge_info)
                elif edge["state"] in ("UNKNOWN", "HYPOTHESIS"):
                    bundle["dark_matter_gaps"].append(edge_info)
                elif edge["state"] == "CONTRADICTED":
                    bundle["contradicted_paths"].append(edge_info)

                for h in edge.get("hypotheses", []):
                    if h.get("status") == "active":
                        bundle["active_hypotheses"].append({
                            "edge_id": edge["id"],
                            "hypothesis_id": h["id"],
                            "description": h["description"]
                        })

        return bundle

    def audit_hypothesis(
        self,
        source: str,
        target: str,
        relation_type: str,
        proposed_explanation: str
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Fase 2 (Aletheia): Audita se a hipótese formulada colide com caminhos contraditados
        ou se baseia em arestas confirmadas.
        Retorna (Aprovada: bool, Parecer: str, Detalhes: dict).
        """
        matching_edges = [
            e for e in self.graph.data.get("edges", [])
            if (e.get("source") == source and e.get("target") == target)
            or (e.get("source") == target and e.get("target") == source)
        ]

        if not matching_edges:
            return (
                True,
                "NEUTRAL_GAP: Nenhuma aresta prévia catalogada. Incerteza aceita como hipótese inicial.",
                {"state": "NEW_GAP", "risk_level": "MEDIUM"}
            )

        for edge in matching_edges:
            if edge["state"] == "CONTRADICTED":
                return (
                    False,
                    f"VETO_ALETHEIA: Hipótese colide com aresta CONTRADITADA '{edge['id']}'. Evidências históricas refutam essa ligação.",
                    {"conflicting_edge": edge["id"], "state": "CONTRADICTED", "risk_level": "CRITICAL"}
                )

            if edge["state"] == "CONFIRMED" and edge.get("relation_type") == relation_type:
                return (
                    True,
                    f"AFFIRMED_TOPOLOGY: Hipótese alinhada com dependência CONFIRMADA '{edge['id']}'.",
                    {"matched_edge": edge["id"], "state": "CONFIRMED", "risk_level": "LOW"}
                )

        return (
            True,
            "SUPPORTED_INVESTIGATION: Relação existe no grafo em estado preliminar.",
            {"state": matching_edges[0]["state"], "risk_level": "LOW"}
        )

    def sync_resolved_incident(self, case_json_path: str, graph_json_path: Optional[str] = None) -> List[str]:
        """
        Fase 4 (Zeus & Héstia): Quando um incidente é resolvido com RCA-L5 e Verification Score 1.0,
        extrai as descobertas causais do graph.json e sincroniza com o Dark Matter Graph.
        """
        if not os.path.exists(case_json_path):
            raise FileNotFoundError(f"Case file not found: {case_json_path}")

        with open(case_json_path, 'r', encoding='utf-8') as f:
            case_data = json.load(f)

        # Invariante IVP: Apenas casos RESOLVED com RCA-L5 podem promover dependências a CONFIRMED
        status = case_data.get("status")
        rca_level = case_data.get("rca_level")
        verif_score = case_data.get("verification_score") or case_data.get("scores", {}).get("verification_score", 0.0)

        if status != "RESOLVED" or rca_level != "RCA-L5" or verif_score < 1.0:
            return []  # Não sincroniza casos não conclusivos

        incident_id = case_data.get("id") or case_data.get("incident_id", "unknown_incident")
        promoted_edges = []

        if graph_json_path and os.path.exists(graph_json_path):
            with open(graph_json_path, 'r', encoding='utf-8') as f:
                graph_data = json.load(f)

            # Mapeia nós de causa raiz confirmados
            for edge in graph_data.get("edges", []):
                rel = edge.get("relationship", "unknown")
                src = edge.get("from")
                tgt = edge.get("to")

                if not src or not tgt:
                    continue

                # Garante que nós existam no Dark Matter Graph
                if not self.graph.get_node(src):
                    self.graph.add_node(src, "service", src, metadata={"origin_incident": incident_id})
                if not self.graph.get_node(tgt):
                    self.graph.add_node(tgt, "service", tgt, metadata={"origin_incident": incident_id})

                edge_id = f"edge_{src}_{tgt}".replace("-", "_")
                existing = self.graph.get_edge(edge_id)

                if not existing:
                    self.graph.add_edge(
                        edge_id=edge_id,
                        source=src,
                        target=tgt,
                        relation_type="http_rest" if "http" in rel else "unknown",
                        initial_state="UNKNOWN"
                    )

                # Transita com segurança para CONFIRMED via regras da máquina de estados
                current_state = self.graph.get_edge(edge_id)["state"]
                if current_state != "CONFIRMED":
                    # Se estiver em UNKNOWN, passa primeiro por HYPOTHESIS/SUPPORTED
                    if current_state == "UNKNOWN":
                        self.graph.transition_state(
                            edge_id, "HYPOTHESIS",
                            justification=f"Hipótese levantada na resolução do incidente {incident_id}.",
                            validation_criteria="incident_investigation"
                        )
                    if self.graph.get_edge(edge_id)["state"] == "HYPOTHESIS":
                        self.graph.transition_state(
                            edge_id, "SUPPORTED",
                            justification=f"Evidências correlacionadas em {incident_id}.",
                            evidence_refs=[case_json_path],
                            validation_criteria="incident_evidence_correlation"
                        )
                    # Transição final para CONFIRMED
                    self.graph.transition_state(
                        edge_id, "CONFIRMED",
                        justification=f"Comprovado empiricamente no incidente {incident_id} (RCA-L5 / Verification 1.0).",
                        evidence_refs=[case_json_path],
                        validation_criteria="aletheia_rca_l5_post_verification"
                    )
                    promoted_edges.append(edge_id)

            self.graph.save()

        return promoted_edges

    def check_edge_compact(self, source: str, target: str) -> str:
        """
        Consulta rápida de aresta em formato low-token (1 linha).
        Retorna o estado da dependência entre source e target.
        """
        for edge in self.graph.data.get("edges", []):
            src = edge.get("source")
            tgt = edge.get("target")
            if (src == source and tgt == target) or (src == target and tgt == source):
                st = edge.get("state")
                rel = edge.get("relation_type", "unknown")
                hypos = len(edge.get("hypotheses", []))
                return f"[{st}] Dependência '{src}' ↔ '{tgt}' ({rel}) | Hipóteses: {hypos} | ID: {edge['id']}"

        return f"[UNKNOWN] Nenhuma dependência catalogada entre '{source}' e '{target}' (Gap de Matéria Escura)."


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Ponte IVP ↔ Dark Matter Graph")
    parser.add_argument("--sync-incident", help="Caminho para o case.json de um incidente")
    parser.add_argument("--incident-graph", help="Caminho para o graph.json correspondente")
    parser.add_argument("--query-bundle", nargs="+", help="Lista de componentes para gerar bundle")
    parser.add_argument("--check-edge", nargs=2, metavar=("SOURCE", "TARGET"), help="Consulta rápida de aresta entre dois nós")
    parser.add_argument("--compact", action="store_true", help="Formato ultra-compacto (Low-Token)")
    args = parser.parse_args()

    bridge = IVPEpistemicBridge()

    if args.check_edge:
        print(bridge.check_edge_compact(args.check_edge[0], args.check_edge[1]))
        sys.exit(0)

    if args.query_bundle:
        b = bridge.enrich_knowledge_bundle(args.query_bundle)
        if args.compact:
            conf = [e['edge_id'] for e in b['confirmed_dependencies']] or ["Nenhuma"]
            gaps = [f"{e['edge_id']}({e['state']})" for e in b['dark_matter_gaps']] or ["Nenhum"]
            print(f"📦 BUNDLE ({', '.join(args.query_bundle)}) | CONFIRMED: {', '.join(conf)} | GAPS: {', '.join(gaps)} | HIPÓTESES ATIVAS: {len(b['active_hypotheses'])}")
        else:
            print(json.dumps(b, indent=2))
        sys.exit(0)

    if args.sync_incident:
        promoted = bridge.sync_resolved_incident(args.sync_incident, args.incident_graph)
        print(f"✅ Sincronização concluída. Arestas promovidas a CONFIRMED: {promoted}")
        sys.exit(0)

    parser.print_help()


if __name__ == "__main__":
    main()
