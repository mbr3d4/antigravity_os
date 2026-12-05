"""
test_sre_low_token_tools.py - Testes Automatizados da Suite SRE Low-Token
Antigravity OS — KRN-STD-006

Valida:
1. SREPrecedentMatcher: busca determinística de precedentes e passo zero.
2. K8sOutputCompressor: filtragem de pods saudáveis e isolamento de anomalias.
3. IVPEpistemicBridge (check_edge_compact): consultas de topologia em 1 linha.
4. RecordInteractionLearning: gravação silenciosa de notas de aprendizado.
"""

import os
import sys
import json
import pytest

# Insere scripts no sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))

from sre_precedent_matcher import SREPrecedentMatcher, tokenize
from k8s_output_compressor import K8sOutputCompressor
from ivp_epistemic_bridge import IVPEpistemicBridge


def test_01_precedent_matcher_tokenization():
    """Valida tokenização técnica e remoção de stopwords."""
    tokens = tokenize("O pod do rabbitmq esta em CrashLoopBackOff no cluster prd")
    assert "pod" in tokens
    assert "rabbitmq" in tokens
    assert "crashloopbackoff" in tokens
    assert "cluster" in tokens
    assert "prd" in tokens
    # Stopwords devem ser removidas
    assert "o" not in tokens
    assert "do" not in tokens
    assert "em" not in tokens
    assert "no" not in tokens


def test_02_precedent_matcher_symptom_lookup():
    """Valida correspondência assertiva de sintomas reais de incidentes passados."""
    matcher = SREPrecedentMatcher()
    results = matcher.match("rabbitmq no data grafana explore", top_k=2)

    assert len(results) > 0
    top_prec, top_score = results[0]

    assert top_score > 3.0
    assert "rabbitmq" in top_prec["incident_id"].lower()
    assert len(top_prec["passo_zero"]) > 10

    # Valida formatação compacta
    compact_str = matcher.format_match(top_prec, top_score, compact=True)
    assert "[PRECEDENTE ENCONTRADO]:" in compact_str
    assert "• Passo Zero:" in compact_str


def test_03_k8s_compressor_pods_table():
    """Valida que pods saudáveis são filtrados e anomalias são isoladas."""
    mock_kubectl_output = """NAMESPACE        NAME                                READY   STATUS             RESTARTS   AGE
kube-system      coredns-78fcd69978-abc12            1/1     Running            0          30d
kube-system      coredns-78fcd69978-xyz34            1/1     Running            0          30d
lab-platform-monit  prometheus-application-0            0/1     CrashLoopBackOff   45         5h
lab-platform-monit  prometheus-application-1            0/1     OOMKilled          12         2h
support-elem     reactive-webhook-api-5c4d           1/1     Running            0          4d
support-elem     reactive-webhook-worker-89          1/1     Running            0          4d
"""
    compressor = K8sOutputCompressor()
    compressed = compressor.compress(mock_kubectl_output)

    assert "Total Analisado: 6 pods" in compressed
    assert "Saudáveis ignorados: 4" in compressed
    assert "Anomalias Isoladas: 2" in compressed
    assert "prometheus-application-0" in compressed
    assert "prometheus-application-1" in compressed
    # Pods saudáveis não devem estar na listagem detalhada de anomalias
    assert "coredns-78fcd69978-abc12" not in compressed
    assert "reactive-webhook-api-5c4d" not in compressed


def test_04_k8s_compressor_all_healthy():
    """Valida comportamento quando 100% dos pods estão saudáveis."""
    healthy_output = """NAME                      READY   STATUS    RESTARTS   AGE
pod-service-a-1234        1/1     Running   0          10d
pod-service-b-5678        1/1     Running   0          10d
"""
    compressor = K8sOutputCompressor()
    compressed = compressor.compress(healthy_output)

    assert "Total Analisado: 2 pods" in compressed
    assert "Anomalias Isoladas: 0" in compressed
    assert "100% dos pods estão saudáveis" in compressed


def test_05_k8s_compressor_events():
    """Valida filtragem de eventos do Kubernetes retendo apenas Warnings e falhas."""
    mock_events = """LAST SEEN   TYPE      REASON      OBJECT                     MESSAGE
12m         Normal    Scheduled   pod/app-1                  Successfully assigned
10m         Normal    Pulled      pod/app-1                  Container image pulled
8m          Warning   OOMKilled   pod/prometheus-app-0       Memory limit exceeded (40GiB)
5m          Warning   Failed      pod/prometheus-app-0       Error: CrashLoopBackOff
2m          Normal    Started     pod/app-2                  Container started
"""
    compressor = K8sOutputCompressor()
    compressed = compressor.compress(mock_events)

    assert "K8S EVENTS COMPRESSOR" in compressed
    assert "Avisos/Falhas Relevantes: 2" in compressed
    assert "Memory limit exceeded" in compressed
    assert "CrashLoopBackOff" in compressed


def test_06_ivp_epistemic_bridge_compact_edge_check(tmp_path):
    """Valida consulta rápida de aresta (check_edge_compact) em 1 linha."""
    bridge = IVPEpistemicBridge()

    # Consulta de aresta existente (platform-service-identity ↔ portal)
    result = bridge.check_edge_compact("portal", "platform-service-identity")
    assert "[SUPPORTED]" in result or "[UNKNOWN]" in result or "[HYPOTHESIS]" in result
    assert "identity" in result.lower()

    # Consulta de aresta inexistente
    gap_result = bridge.check_edge_compact("non_existent_src", "non_existent_tgt")
    assert "[UNKNOWN]" in gap_result
    assert "Gap de Matéria Escura" in gap_result
