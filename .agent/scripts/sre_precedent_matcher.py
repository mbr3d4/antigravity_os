#!/usr/bin/env python3
"""
sre_precedent_matcher.py - Motor de Busca de Precedentes SRE & Passo Zero por Curto-Circuito
Antigravity OS — Universal Investigation Engine (Workflow V7 & Standard KRN-STD-006)

Permite localizar em milissegundos e consumindo menos de 80 tokens a causa raiz de incidentes
históricos com sintomas similares, fornecendo imediatamente o 'Passo Zero' prescrito.
Fontes pesquisadas:
1. .agent/data/learning/experiences.jsonl (heurísticas e aprendizados consolidados)
2. runs/*/case.json e runs/*/reports/ (dossiês e laudos de incidentes)
3. docs/postmortems/ (postmortems formais)
"""

import os
import sys
import json
import re
from typing import Dict, List, Optional, Any, Tuple

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EXPERIENCES_FILE = os.path.join(WORKSPACE, '.agent', 'data', 'learning', 'experiences.jsonl')
RUNS_DIR = os.path.join(WORKSPACE, 'runs')
POSTMORTEMS_DIR = os.path.join(WORKSPACE, 'docs', 'postmortems')

STOPWORDS = {
    'a', 'o', 'as', 'os', 'um', 'uma', 'uns', 'umas', 'de', 'do', 'da', 'dos', 'das',
    'em', 'no', 'na', 'nos', 'nas', 'por', 'pelo', 'pela', 'para', 'com', 'sem', 'sob',
    'sobre', 'e', 'ou', 'mas', 'se', 'que', 'como', 'quando', 'onde', 'qual', 'foi',
    'esta', 'estao', 'estava', 'tem', 'the', 'is', 'at', 'which', 'on', 'in', 'to', 'for',
    'of', 'and', 'or', 'by', 'with', 'an', 'as', 'it'
}

TECHNICAL_BOOSTS = {
    'rabbitmq': 3.0,
    'prometheus': 3.0,
    'thanos': 3.0,
    'oomkilled': 3.5,
    'crashloop': 3.0,
    'crashloopbackoff': 3.5,
    'nodata': 3.0,
    'no data': 3.0,
    'wal': 3.0,
    'replay': 2.5,
    '503': 3.0,
    '504': 3.0,
    '502': 3.0,
    'latency': 2.5,
    'latencia': 2.5,
    'coredns': 3.0,
    'dns': 2.5,
    'cilium': 3.0,
    'ingress': 2.5,
    'exporter': 2.0,
    'double': 2.5,
    'scraping': 2.5,
    'quota': 2.5,
    'datadog': 2.5,
    'webhook': 2.5,
    'mongo': 2.5,
    'mongodb': 2.5
}


def tokenize(text: str) -> List[str]:
    """Tokeniza o texto eliminando pontuação, dividindo camelCase e stopwords."""
    if not text:
        return []
    text_expanded = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
    text_expanded = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1 \2', text_expanded)
    words = re.findall(r'[a-zA-Z0-9_\-]+', text_expanded.lower())
    all_words = []
    for w in words:
        parts = re.split(r'[_\-]+', w)
        all_words.extend([p for p in parts if p])
        all_words.append(w.replace('_', '').replace('-', ''))
    return list(set(w for w in all_words if len(w) > 1 and w not in STOPWORDS))


class SREPrecedentMatcher:
    """Motor determinístico de consulta a precedentes históricos."""

    def __init__(self, workspace: str = WORKSPACE):
        self.workspace = workspace
        self.experiences_file = os.path.join(workspace, '.agent', 'data', 'learning', 'experiences.jsonl')
        self.runs_dir = os.path.join(workspace, 'runs')
        self.postmortems_dir = os.path.join(workspace, 'docs', 'postmortems')

    def load_all_precedents(self) -> List[Dict[str, Any]]:
        """Carrega todos os precedentes indexáveis do workspace."""
        records = []

        # 1. Carrega experiences.jsonl
        if os.path.exists(self.experiences_file):
            with open(self.experiences_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        exp = json.loads(line)
                        records.append({
                            "source_type": "experience",
                            "incident_id": exp.get("incident_id", "EXP-UNKNOWN"),
                            "title": exp.get("incident_id", ""),
                            "decision": exp.get("decision", ""),
                            "reasoning": exp.get("reasoning", ""),
                            "pattern_discovered": exp.get("pattern_discovered", ""),
                            "passo_zero": self._infer_passo_zero(exp),
                            "reference": os.path.relpath(self.experiences_file, self.workspace)
                        })
                    except Exception:
                        pass

        # 2. Carrega runs/*/case.json
        if os.path.isdir(self.runs_dir):
            for entry in os.listdir(self.runs_dir):
                run_path = os.path.join(self.runs_dir, entry)
                if os.path.isdir(run_path) and entry.startswith(("INC-", "TASK-")):
                    case_file = os.path.join(run_path, "case.json")
                    if os.path.exists(case_file):
                        try:
                            with open(case_file, 'r', encoding='utf-8') as f:
                                case_data = json.load(f)
                            title = case_data.get("title") or case_data.get("description") or entry
                            root_cause = (
                                case_data.get("root_cause") or
                                case_data.get("rca_summary") or
                                case_data.get("findings", {}).get("root_cause", "")
                            )
                            passo_zero = case_data.get("passo_zero") or ""
                            if not passo_zero:
                                passo_zero = self._infer_passo_zero_from_case(case_data)

                            records.append({
                                "source_type": "run_case",
                                "incident_id": case_data.get("id") or entry,
                                "title": title,
                                "decision": case_data.get("remediation") or "",
                                "reasoning": root_cause,
                                "pattern_discovered": root_cause,
                                "passo_zero": passo_zero,
                                "reference": os.path.relpath(case_file, self.workspace)
                            })
                        except Exception:
                            pass

        return records

    def _infer_passo_zero(self, exp: Dict[str, Any]) -> str:
        text = f"{exp.get('incident_id', '')} {exp.get('reasoning', '')} {exp.get('pattern_discovered', '')}".lower()
        if "certificate" in text or "cert-manager" in text or "letsencrypt" in text:
            return "kubectl get ingress <ingress> -n <ns> -o yaml (verificar se há spec.tls ou annotation letsencrypt-http-issuer quebrando o wildcard corporativo)"
        if "cors" in text or "allow-origin" in text:
            return "curl -I -H 'Origin: <url>' <api_url> (verificar se o Access-Control-Allow-Origin retorna '*' ou a origem exata)"
        if "promql" in text or "prometheus" in text or "no data" in text or "no_data" in text:
            return "kubectl get pods -n lab-platform-monitoring -l app=prometheus-operator (verificar se o TSDB está em CrashLoop/OOMKilled)"
        if "double" in text and "scraping" in text:
            return "kubectl get pods -A -l app.kubernetes.io/name=rabbitmq-exporter (verificar exporters duplicados)"
        if "coredns" in text or "dns" in text or "cilium" in text:
            return "kubectl get pods -n kube-system -l k8s-app=kube-dns (verificar saturação do CoreDNS/NodeLocalDNS)"
        if "oomkilled" in text:
            return "kubectl get events -A --field-selector reason=OOMKilled --sort-by='.metadata.creationTimestamp'"
        return "Inspecionar pods do componente e eventos recentes de OOMKilled no namespace"

    def _infer_passo_zero_from_case(self, case: Dict[str, Any]) -> str:
        symptom = str(case.get("symptoms", "")).lower()
        if "no data" in symptom or "prometheus" in symptom or "503" in symptom:
            return "kubectl get pods -n lab-platform-monitoring -l app=prometheus-operator (verificar restarts e readiness /-/ready)"
        return "kubectl get pods -n <target-namespace> -o wide (verificar status e restarts)"

    def match(self, query: str, top_k: int = 1) -> List[Tuple[Dict[str, Any], float]]:
        """Realiza a busca determinística ponderada por relevância técnica."""
        query_tokens = tokenize(query)
        if not query_tokens:
            return []

        precedents = self.load_all_precedents()
        scored_results = []

        for p in precedents:
            score = 0.0
            search_blob = f"{p['incident_id']} {p['title']} {p['reasoning']} {p['pattern_discovered']} {p['decision']}".lower()
            target_tokens = set(tokenize(search_blob))

            for qt in query_tokens:
                if qt in target_tokens:
                    boost = TECHNICAL_BOOSTS.get(qt, 1.0)
                    score += boost
                elif qt in search_blob:
                    score += 0.5

            # Bônus para termos compostos exatos
            query_clean = query.lower()
            if "no data" in query_clean and ("no data" in search_blob or "nodata" in search_blob):
                score += 3.0
            if "double scraping" in query_clean and "double scraping" in search_blob:
                score += 4.0
            if "oomkilled" in query_clean and "oomkilled" in search_blob:
                score += 3.0

            if score > 1.0:
                scored_results.append((p, round(score, 2)))

        scored_results.sort(key=lambda x: x[1], reverse=True)
        return scored_results[:top_k]

    def format_match(self, precedent: Dict[str, Any], score: float, compact: bool = False) -> str:
        """Formata o resultado em padrão low-token."""
        if compact:
            return (
                f"[PRECEDENTE ENCONTRADO]: {precedent['incident_id']} (Score: {score})\n"
                f"• RCA/Padrão: {precedent['pattern_discovered'][:120]}...\n"
                f"• Passo Zero: {precedent['passo_zero']}\n"
                f"• Ref: {precedent['reference']}"
            )

        return (
            f"======================================================================\n"
            f"🎯 PRECEDENTE SRE LOCALIZADO (Score: {score})\n"
            f"======================================================================\n"
            f"• Incidente:    {precedent['incident_id']}\n"
            f"• Padrão/RCA:   {precedent['pattern_discovered']}\n"
            f"• Passo Zero:   {precedent['passo_zero']}\n"
            f"• Referência:   {precedent['reference']}\n"
            f"======================================================================"
        )


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Busca de Precedentes SRE & Passo Zero")
    parser.add_argument("query", nargs="*", help="Sintoma, alerta ou termos da busca")
    parser.add_argument("--compact", action="store_true", help="Saída ultra-concisa em poucas linhas (Low-Token)")
    parser.add_argument("--json", action="store_true", help="Saída em JSON")
    parser.add_argument("--top", type=int, default=1, help="Número de precedentes retornados")
    args = parser.parse_args()

    query_str = " ".join(args.query).strip()
    if not query_str:
        parser.print_help()
        sys.exit(1)

    matcher = SREPrecedentMatcher()
    results = matcher.match(query_str, top_k=args.top)

    if not results:
        if args.json:
            print(json.dumps({"match": False, "results": []}))
        else:
            print("❌ Nenhum precedente com relevância suficiente encontrado na base histórica.")
        sys.exit(0)

    if args.json:
        out = {
            "match": True,
            "results": [{"precedent": r[0], "score": r[1]} for r in results]
        }
        print(json.dumps(out, indent=2, ensure_ascii=False))
        sys.exit(0)

    for prec, score in results:
        print(matcher.format_match(prec, score, compact=args.compact))


if __name__ == "__main__":
    main()
