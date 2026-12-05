"""
test_epistemic_engine.py - Suíte de Testes Automatizados do Epistemic Curiosity Engine
Antigravity OS — Regra 23 do Kernel

Cobre os 12 critérios de aceite da Missão Arquitetural:
1. Validação de schema e integridade referencial.
2. Transições válidas de estado.
3. Transições inválidas bloqueadas.
4. Preservação de evidências contraditórias.
5. Impossibilidade de promover a CONFIRMED sem evidência verificada.
6. Isolamento de ambientes e escopos.
7. Ausência de exposição de segredos em registros.
8. Supressão de perguntas redundantes (Guardrail Anti-Spam).
9. Persistência e recuperação dos dados em nova execução.
10. Tratamento de fontes parciais ou incompletas.
11. Ausência de operações mutantes externas nos testes.
12. Comportamento adequado sob evidência insuficiente.
"""

import os
import sys
import json
import pytest

# Insere o diretório de scripts no sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))

from dark_matter_graph import (
    DarkMatterGraph,
    EpistemicIntegrityError,
    SecretExposureError,
    VALID_STATES
)
from ivp_epistemic_bridge import IVPEpistemicBridge
from epistemic_probe_gate import EpistemicProbeGate
from epistemic_scorecard import EpistemicScorecard


@pytest.fixture
def temp_graph_file(tmp_path):
    """Fixture que fornece um caminho de arquivo temporário isolado para os testes."""
    return str(tmp_path / "test_dark_matter_graph.json")


@pytest.fixture
def epistemic_graph(temp_graph_file):
    """Fixture que cria uma instância nova e limpa do DarkMatterGraph."""
    graph = DarkMatterGraph(graph_path=temp_graph_file)
    # Popula com 2 nós base
    graph.add_node("service_a", "service", "Service A")
    graph.add_node("service_b", "service", "Service B")
    return graph


def test_01_schema_and_referential_integrity(epistemic_graph):
    """Critério 1: Validação de schema e integridade referencial."""
    # Aresta com nós existentes deve passar
    edge = epistemic_graph.add_edge("edge_ab", "service_a", "service_b", "http_rest")
    assert edge["id"] == "edge_ab"
    assert edge["state"] == "UNKNOWN"

    # Aresta com nó de origem inexistente DEVE falhar
    with pytest.raises(EpistemicIntegrityError, match="Nó de origem não encontrado"):
        epistemic_graph.add_edge("edge_invalid_src", "non_existent_node", "service_b")

    # Aresta com nó de destino inexistente DEVE falhar
    with pytest.raises(EpistemicIntegrityError, match="Nó de destino não encontrado"):
        epistemic_graph.add_edge("edge_invalid_tgt", "service_a", "non_existent_node")


def test_02_legal_state_transitions(epistemic_graph):
    """Critério 2: Transições válidas de estado (UNKNOWN -> HYPOTHESIS -> SUPPORTED -> CONFIRMED)."""
    epistemic_graph.add_edge("edge_flow", "service_a", "service_b", "identity_auth")

    # 1. UNKNOWN -> HYPOTHESIS
    epistemic_graph.transition_state(
        "edge_flow",
        "HYPOTHESIS",
        justification="Formulada hipótese H1 de autenticação via OIDC.",
        validation_criteria="hypothesis_registration"
    )
    assert epistemic_graph.get_edge("edge_flow")["state"] == "HYPOTHESIS"

    # 2. HYPOTHESIS -> SUPPORTED (com evidência preliminar)
    epistemic_graph.transition_state(
        "edge_flow",
        "SUPPORTED",
        justification="Encontrado arquivo de configuração com URL do JWKS.",
        evidence_refs=["docs/architectures/sample.md"],
        validation_criteria="static_manifest_inspection"
    )
    assert epistemic_graph.get_edge("edge_flow")["state"] == "SUPPORTED"

    # 3. SUPPORTED -> CONFIRMED (com evidência conclusiva e critério)
    epistemic_graph.transition_state(
        "edge_flow",
        "CONFIRMED",
        justification="Validado tráfego e assinatura JWT confirmada empiricamente.",
        evidence_refs=["telemetry/ingress_trace_01.json"],
        validation_criteria="empirical_token_verification"
    )
    edge = epistemic_graph.get_edge("edge_flow")
    assert edge["state"] == "CONFIRMED"
    assert "last_verified_at" in edge
    assert len(edge["transitions"]) == 3


def test_03_illegal_transitions_blocked(epistemic_graph):
    """Critério 3: Bloqueio estrito de transições ilegais (UNKNOWN -> CONFIRMED direto)."""
    epistemic_graph.add_edge("edge_jump", "service_a", "service_b", "http_rest")

    # Salto ilegal direto de UNKNOWN para CONFIRMED deve ser barrado
    with pytest.raises(EpistemicIntegrityError, match="Transição ilegal rejeitada"):
        epistemic_graph.transition_state(
            "edge_jump",
            "CONFIRMED",
            justification="Tentativa de confirmação sem passar por hipótese.",
            evidence_refs=["some_evidence.json"],
            validation_criteria="illegal_criteria"
        )


def test_04_preservation_of_contradictory_evidence(epistemic_graph):
    """Critério 4: Preservação de evidências contraditórias sem mutação destrutiva."""
    epistemic_graph.add_edge("edge_contradict", "service_a", "service_b", "messaging_amqp")

    epistemic_graph.transition_state(
        "edge_contradict",
        "HYPOTHESIS",
        justification="Hipótese de consumo da fila X pelo Service B.",
        validation_criteria="hypothesis_step"
    )

    # Hipótese é contraditada por evidência
    epistemic_graph.transition_state(
        "edge_contradict",
        "CONTRADICTED",
        justification="Fila X é consumida exclusivamente pelo Service C; Service B rejeitado no RabbitMQ.",
        evidence_refs=["rabbitmq/vhost_consumers_dump.json"],
        validation_criteria="counter_evidence_verified"
    )

    edge = epistemic_graph.get_edge("edge_contradict")
    assert edge["state"] == "CONTRADICTED"
    assert len(edge["transitions"]) == 2
    # Transição anterior deve continuar preservada no histórico
    assert edge["transitions"][0]["from_state"] == "UNKNOWN"
    assert edge["transitions"][0]["to_state"] == "HYPOTHESIS"
    assert edge["transitions"][1]["to_state"] == "CONTRADICTED"


def test_05_cannot_promote_to_confirmed_without_evidence(epistemic_graph):
    """Critério 5: Impossibilidade de promover a CONFIRMED sem satisfazer evidências e critérios."""
    epistemic_graph.add_edge("edge_no_ev", "service_a", "service_b", "http_rest")

    epistemic_graph.transition_state(
        "edge_no_ev",
        "HYPOTHESIS",
        justification="Hipótese preliminar registrada.",
        validation_criteria="preliminary_criteria"
    )
    epistemic_graph.transition_state(
        "edge_no_ev",
        "SUPPORTED",
        justification="Evidência teórica documentada.",
        evidence_refs=["doc_ref.md"],
        validation_criteria="doc_criteria"
    )

    # Tentativa de confirmar sem passar evidência nova nem manter antiga
    edge = epistemic_graph.get_edge("edge_no_ev")
    edge["evidence_refs"] = []  # Esvazia evidências

    with pytest.raises(EpistemicIntegrityError, match="Impossível promover 'edge_no_ev' a CONFIRMED sem evidências"):
        epistemic_graph.transition_state(
            "edge_no_ev",
            "CONFIRMED",
            justification="Confirmando sem nenhuma evidência no payload.",
            evidence_refs=[],
            validation_criteria="empty_validation"
        )


def test_06_environment_and_scope_isolation(epistemic_graph):
    """Critério 6: Isolamento de ambientes e escopos (STAGING vs PRODUCTION)."""
    edge_stg = epistemic_graph.add_edge(
        "edge_stg", "service_a", "service_b", "http_rest",
        scope={"environment": "STAGING", "cluster": "vsp-stg"}
    )
    edge_prd = epistemic_graph.add_edge(
        "edge_prd", "service_a", "service_b", "http_rest",
        scope={"environment": "PRODUCTION", "cluster": "lab-platform-prd"}
    )

    assert edge_stg["scope"]["environment"] == "STAGING"
    assert edge_prd["scope"]["environment"] == "PRODUCTION"
    assert edge_stg["id"] != edge_prd["id"]


def test_07_absence_of_secret_exposure(epistemic_graph):
    """Critério 7: Ausência de exposição de segredos em registros (Regra 20 do Kernel)."""
    # 1. Tentativa de inserir senha no label do nó
    with pytest.raises(SecretExposureError, match="Violação da Regra 20"):
        epistemic_graph.add_node("bad_node", "service", "label with password=MySecretPassword123")

    # 2. Tentativa de inserir token na justificativa da transição
    epistemic_graph.add_edge("edge_sec", "service_a", "service_b", "http_rest")
    with pytest.raises(SecretExposureError, match="Violação da Regra 20"):
        epistemic_graph.transition_state(
            "edge_sec",
            "HYPOTHESIS",
            justification="Usamos token=abcdef1234567890 para testar o endpoint.",
            validation_criteria="test_criteria"
        )

    # 3. Referência segura a segredo (apenas nome/key_ref) deve passar com sucesso
    epistemic_graph.add_secret_reference(
        "edge_sec",
        key_ref="JWT_SIGNING_KEY_REF",
        vault_path="kv/data/stg/auth",
        description="Ponteiro para chave OIDC no Azure Key Vault"
    )
    edge = epistemic_graph.get_edge("edge_sec")
    assert len(edge["secret_references"]) == 1
    assert edge["secret_references"][0]["key_ref"] == "JWT_SIGNING_KEY_REF"


def test_08_suppression_of_redundant_questions(epistemic_graph):
    """Critério 8: Supressão de perguntas redundantes (Guardrail Decisório Anti-Spam)."""
    epistemic_graph.add_edge("edge_confirmed", "service_a", "service_b", "http_rest")
    epistemic_graph.transition_state(
        "edge_confirmed",
        "HYPOTHESIS",
        justification="Hipótese inicial para teste de spam.",
        validation_criteria="criteria_h"
    )
    epistemic_graph.transition_state(
        "edge_confirmed",
        "SUPPORTED",
        justification="Suportado por manifesto existente.",
        evidence_refs=["manifest.yaml"],
        validation_criteria="criteria_s"
    )
    epistemic_graph.transition_state(
        "edge_confirmed",
        "CONFIRMED",
        justification="Comprovado empiricamente por trace.",
        evidence_refs=["trace.json"],
        validation_criteria="criteria_c"
    )

    # Aresta já confirmada: perguntar ao humano deve ser bloqueado
    can_ask, reason = epistemic_graph.can_ask_human("edge_confirmed")
    assert can_ask is False
    assert "BLOCKED_ALREADY_CONFIRMED" in reason

    # Nó existente no grafo: perguntar se o nó existe deve ser bloqueado
    can_ask, reason = epistemic_graph.can_ask_human("service_a")
    assert can_ask is False
    assert "BLOCKED_NODE_EXISTS" in reason

    # Aresta desconhecida em aberto: perguntar DEVE ser permitido
    epistemic_graph.add_edge("edge_gap", "service_a", "service_b", "unknown")
    can_ask, reason = epistemic_graph.can_ask_human("edge_gap")
    assert can_ask is True
    assert "PERMITTED_DECISIONAL" in reason


def test_09_persistence_and_reload_parity(epistemic_graph, temp_graph_file):
    """Critério 9: Persistência e recuperação dos dados em nova execução com 100% de paridade."""
    epistemic_graph.add_edge("edge_persist", "service_a", "service_b", "database_sql")
    epistemic_graph.transition_state(
        "edge_persist",
        "HYPOTHESIS",
        justification="Hipótese de conexão PostgreSQL entre os serviços.",
        validation_criteria="hypothesis_step"
    )
    epistemic_graph.save()

    # Cria nova instância apontando para o mesmo arquivo em disco
    reloaded_graph = DarkMatterGraph(graph_path=temp_graph_file)
    reloaded_graph.validate_integrity()

    assert reloaded_graph.get_node("service_a") is not None
    assert reloaded_graph.get_node("service_b") is not None
    edge = reloaded_graph.get_edge("edge_persist")
    assert edge is not None
    assert edge["state"] == "HYPOTHESIS"
    assert edge["relation_type"] == "database_sql"
    assert len(edge["transitions"]) == 1


def test_10_missing_or_partial_sources(epistemic_graph):
    """Critérios 10 & 12: Comportamento quando fontes são parciais ou incompletas."""
    # Aresta pode permanecer explicitamente como UNKNOWN com limitações declaradas
    edge = epistemic_graph.add_edge(
        "edge_dark", "service_a", "service_b",
        relation_type="unknown",
        initial_state="UNKNOWN",
        limitations="Tráfego não instrumentado no Prometheus e ausência de traces no APM."
    )
    assert edge["state"] == "UNKNOWN"
    assert "Tráfego não instrumentado" in edge["limitations"]

    # Validação do grafo deve passar 100% mesmo com arestas em UNKNOWN
    is_valid, errors = epistemic_graph.validate_integrity()
    assert is_valid is True
    assert len(errors) == 0

    # Resumo deve contabilizar o gap corretamente
    summary = epistemic_graph.summary()
    assert summary["states"]["UNKNOWN"] >= 1
    assert summary["epistemic_gaps_count"] >= 1


def test_11_ivp_epistemic_bridge_enrichment_and_audit(temp_graph_file):
    """Etapa 3: Testa IVPEpistemicBridge - enriquecimento Héstia e auditoria Aletheia."""
    graph = DarkMatterGraph(graph_path=temp_graph_file)
    graph.add_node("node_x", "service", "Node X")
    graph.add_node("node_y", "service", "Node Y")
    graph.add_node("node_z", "service", "Node Z")

    # Aresta confirmada X -> Y
    graph.add_edge("edge_xy", "node_x", "node_y", "http_rest")
    graph.transition_state("edge_xy", "HYPOTHESIS", justification="Hipótese H1 devidamente fundamentada", validation_criteria="criterio_h1")
    graph.transition_state("edge_xy", "SUPPORTED", justification="Evidência teórica documentada e referenciada", evidence_refs=["e1"], validation_criteria="criterio_s1")
    graph.transition_state("edge_xy", "CONFIRMED", justification="Comprovado empiricamente por inspeção", evidence_refs=["e2"], validation_criteria="criterio_c1")

    # Aresta contraditada Y -> Z
    graph.add_edge("edge_yz", "node_y", "node_z", "messaging_amqp")
    graph.transition_state("edge_yz", "HYPOTHESIS", justification="Hipótese H2 devidamente fundamentada", validation_criteria="criterio_h2")
    graph.transition_state("edge_yz", "CONTRADICTED", justification="Refutada por logs conclusivos do broker", evidence_refs=["e3"], validation_criteria="c_refute")

    # Aresta UNKNOWN Z -> X com hipótese ativa
    graph.add_edge("edge_zx", "node_z", "node_x", "unknown")
    graph.record_hypothesis("edge_zx", "H1", "Hipótese ativa de comunicação Z->X")

    graph.save()

    bridge = IVPEpistemicBridge(graph_path=temp_graph_file)

    # 1. Enriquecimento Héstia para node_x
    bundle = bridge.enrich_knowledge_bundle(["node_x"])
    assert "node_x" in bundle["queried_components"]
    assert len(bundle["confirmed_dependencies"]) == 1
    assert bundle["confirmed_dependencies"][0]["edge_id"] == "edge_xy"
    assert len(bundle["dark_matter_gaps"]) == 1
    assert bundle["dark_matter_gaps"][0]["edge_id"] == "edge_zx"
    assert len(bundle["active_hypotheses"]) == 1
    assert bundle["active_hypotheses"][0]["hypothesis_id"] == "H1"

    # 2. Auditoria Aletheia: Hipótese colidindo com aresta CONTRADITADA deve ser VETADA
    approved, reason, details = bridge.audit_hypothesis("node_y", "node_z", "messaging_amqp", "Proposta de rota AMQP")
    assert approved is False
    assert "VETO_ALETHEIA" in reason
    assert details["state"] == "CONTRADICTED"

    # 3. Auditoria Aletheia: Hipótese alinhada com dependência CONFIRMADA
    approved, reason, details = bridge.audit_hypothesis("node_x", "node_y", "http_rest", "Proposta de rota HTTP")
    assert approved is True
    assert "AFFIRMED_TOPOLOGY" in reason
    assert details["state"] == "CONFIRMED"

    # 4. Auditoria Aletheia: Componentes novos sem aresta prévia
    approved, reason, details = bridge.audit_hypothesis("node_x", "non_existing", "grpc", "Proposta nova")
    assert approved is True
    assert "NEUTRAL_GAP" in reason


def test_12_ivp_epistemic_bridge_incident_sync(temp_graph_file, tmp_path):
    """Etapa 3: Testa sincronização e promoção determinística pós-incidente RCA-L5."""
    graph = DarkMatterGraph(graph_path=temp_graph_file)
    graph.add_node("svc_origin", "service", "Origin Service")
    graph.add_node("svc_target", "service", "Target Service")
    graph.save()

    bridge = IVPEpistemicBridge(graph_path=temp_graph_file)

    case_file = tmp_path / "case.json"
    incident_graph_file = tmp_path / "graph.json"

    incident_graph_data = {
        "nodes": [
            {"id": "svc_origin", "type": "service"},
            {"id": "svc_target", "type": "service"}
        ],
        "edges": [
            {"from": "svc_origin", "to": "svc_target", "relationship": "http_calls"}
        ]
    }
    with open(incident_graph_file, "w", encoding="utf-8") as f:
        json.dump(incident_graph_data, f)

    # Caso 1: Incidente em andamento (não resolvido) -> Não deve promover nada
    case_data_unresolved = {
        "id": "INC-TEST-01",
        "status": "INVESTIGATING",
        "rca_level": "RCA-L2",
        "verification_score": 0.5
    }
    with open(case_file, "w", encoding="utf-8") as f:
        json.dump(case_data_unresolved, f)

    promoted = bridge.sync_resolved_incident(str(case_file), str(incident_graph_file))
    assert promoted == []

    # Caso 2: Incidente resolvido mas sem RCA-L5 e Score 1.0 -> Não deve promover
    case_data_partial = {
        "id": "INC-TEST-02",
        "status": "RESOLVED",
        "rca_level": "RCA-L4",
        "verification_score": 0.9
    }
    with open(case_file, "w", encoding="utf-8") as f:
        json.dump(case_data_partial, f)

    promoted = bridge.sync_resolved_incident(str(case_file), str(incident_graph_file))
    assert promoted == []

    # Caso 3: Incidente concluído com RCA-L5 e Verification Score 1.0 -> Promove para CONFIRMED
    case_data_l5 = {
        "id": "INC-TEST-03",
        "status": "RESOLVED",
        "rca_level": "RCA-L5",
        "verification_score": 1.0
    }
    with open(case_file, "w", encoding="utf-8") as f:
        json.dump(case_data_l5, f)

    promoted = bridge.sync_resolved_incident(str(case_file), str(incident_graph_file))
    assert len(promoted) == 1
    edge_id = promoted[0]

    # Verifica se a aresta foi promovida a CONFIRMED no grafo
    updated_edge = bridge.graph.get_edge(edge_id)
    assert updated_edge is not None
    assert updated_edge["state"] == "CONFIRMED"
    assert len(updated_edge["transitions"]) == 3  # UNKNOWN -> HYPOTHESIS -> SUPPORTED -> CONFIRMED


def test_13_epistemic_probe_gate(temp_graph_file):
    """Etapa 4: Testa o EpistemicProbeGate e guardrails de interrogação humana."""
    graph = DarkMatterGraph(graph_path=temp_graph_file)
    graph.add_node("app_front", "service", "Frontend App")
    graph.add_node("app_back", "service", "Backend App")
    graph.add_edge("edge_confirmed_fb", "app_front", "app_back", "http_rest")
    graph.transition_state("edge_confirmed_fb", "HYPOTHESIS", justification="Hipótese inicial devidamente formulada", validation_criteria="criterio_h")
    graph.transition_state("edge_confirmed_fb", "SUPPORTED", justification="Evidência teórica documentada", evidence_refs=["e"], validation_criteria="criterio_s")
    graph.transition_state("edge_confirmed_fb", "CONFIRMED", justification="Confirmado empiricamente por traces", evidence_refs=["e2"], validation_criteria="criterio_c")
    graph.add_edge("edge_gap_fb", "app_front", "app_back", "unknown")
    graph.save()

    gate = EpistemicProbeGate(graph_path=temp_graph_file)

    # 1. Rejeição por detecção de segredos (Regra 20)
    ok, reason, _ = gate.evaluate_question(
        target_id="edge_gap_fb",
        question_text="Qual é a password=MinhaSenhaSecreta utilizada?",
        proposed_hypotheses=["H1: senha padrão"],
        decision_impact="Impacto relevante na autenticação da plataforma."
    )
    assert ok is False
    assert "REJECTED_SECRET_EXPOSURE" in reason

    # 2. Rejeição por aresta já confirmada
    ok, reason, _ = gate.evaluate_question(
        target_id="edge_confirmed_fb",
        question_text="Como os serviços conversam?",
        proposed_hypotheses=["H1: http rest"],
        decision_impact="Impacto relevante na arquitetura da plataforma."
    )
    assert ok is False
    assert "REJECTED_ALREADY_CONFIRMED" in reason

    # 3. Rejeição por falta de impacto decisório
    ok, reason, _ = gate.evaluate_question(
        target_id="edge_gap_fb",
        question_text="Como os serviços conversam?",
        proposed_hypotheses=["H1: grpc"],
        decision_impact=""  # Vazio
    )
    assert ok is False
    assert "REJECTED_NO_DECISIONAL_VALUE" in reason

    # 4. Rejeição por falta de hipóteses concorrentes
    ok, reason, _ = gate.evaluate_question(
        target_id="edge_gap_fb",
        question_text="Como os serviços conversam?",
        proposed_hypotheses=[],  # Sem hipótese
        decision_impact="Impacto relevante na arquitetura da plataforma."
    )
    assert ok is False
    assert "REJECTED_NO_HYPOTHESIS" in reason

    # 5. Aprovação com louvor quando todos os critérios são satisfeitos
    ok, reason, meta = gate.evaluate_question(
        target_id="edge_gap_fb",
        question_text="O tráfego de autenticação passa pelo Ingress Controller ou vai direto ao Pod?",
        proposed_hypotheses=["H1: Rota via Ingress", "H2: Conexão direta Pod-to-Pod via Service"],
        decision_impact="Define se devemos calibrar o PrometheusRule no Ingress ou no Pod exporter.",
        local_artifacts_checked=["manifest.yaml", "service.yaml"]
    )
    assert ok is True
    assert "APPROVED_HUMAN_PROBE" in reason
    assert meta["hypotheses_count"] == 2

    # 6. Formatação canônica
    formatted = gate.format_canonical_question(
        target_id="edge_gap_fb",
        gap_description="Tráfego não instrumentado entre app_front e app_back.",
        verified_items=["service.yaml lido sem selectors de ingress"],
        hypotheses=["H1: Rota direta", "H2: Rota Ingress"],
        decision_impact="Define o threshold de alerta PromQL.",
        specific_question="Existe VirtualService Istio intermediando a rota?"
    )
    assert "### ❓ SONDAGEM EPISTÊMICA DECISÓRIA — MODO ZEUS CURIOSO" in formatted
    assert "Existe VirtualService Istio intermediando a rota?" in formatted


def test_14_epistemic_scorecard_and_ledger(temp_graph_file, tmp_path):
    """Etapa 6: Testa cálculo de métricas e persistência no ledger append-only."""
    graph = DarkMatterGraph(graph_path=temp_graph_file)
    graph.add_node("srv_1", "service", "Srv 1")
    graph.add_node("srv_2", "service", "Srv 2")
    graph.add_edge("edge_1", "srv_1", "srv_2", "http_rest")
    graph.transition_state("edge_1", "HYPOTHESIS", justification="Hipótese inicial devidamente formulada", validation_criteria="criterio_h")
    graph.transition_state("edge_1", "SUPPORTED", justification="Evidência teórica documentada", evidence_refs=["e1"], validation_criteria="criterio_s")
    graph.transition_state("edge_1", "CONFIRMED", justification="Confirmado empiricamente por traces", evidence_refs=["e2"], validation_criteria="criterio_c")
    graph.save()

    test_ledger = str(tmp_path / "epistemic_scorecard.jsonl")
    scorecard = EpistemicScorecard(graph_path=temp_graph_file, ledger_path=test_ledger)

    # 1. Cálculo do scorecard
    metrics = scorecard.calculate_scorecard()
    assert metrics["graph_integrity_score"] == 1.0
    assert metrics["topology_metrics"]["total_nodes"] == 2
    assert metrics["topology_metrics"]["total_edges"] == 1
    assert metrics["topology_metrics"]["resolution_rate_pct"] == 100.0
    assert metrics["verification_status"] == "VERIFIED_BY_ENGINE"

    # 2. Persistência append-only no ledger
    scorecard.record_snapshot()
    assert os.path.exists(test_ledger)

    with open(test_ledger, "r", encoding="utf-8") as f:
        lines = f.readlines()
    assert len(lines) == 1
    recorded = json.loads(lines[0])
    assert recorded["topology_metrics"]["total_edges"] == 1
    assert recorded["graph_integrity_score"] == 1.0

