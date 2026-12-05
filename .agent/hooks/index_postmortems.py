#!/usr/bin/env python3
"""
Antigravity SRE - Postmortem Indexer
Varre docs/postmortems/extracted_text/*.txt e gera incident-index.json + pattern-signatures.json
Zero dependencias externas. Heuristica por keywords.
"""
import os
import re
import json
import hashlib

EXTRACTED_DIR = "docs/postmortems/extracted_text"
MEMORY_DIR = ".agent/memory"

# Categorias de causa raiz mapeadas por keywords
ROOT_CAUSE_KEYWORDS = {
    "memory_exhaustion": ["memória", "memory", "oom", "swap", "16gb", "2gb", "200mb", "heap", "falta de memória"],
    "cpu_throttling": ["cpu", "consumo de cpu", "cpu elevado", "throttling", "processamento"],
    "network_ingress": ["ingress", "nginx", "roteamento", "conexões", "lentidão", "latência", "rate de sucesso"],
    "message_broker_overload": ["rabbitmq", "message broker", "mensageria", "filas", "fila", "mensagens", "vhost"],
    "node_capacity": ["node", "nó", "capacity", "alocação de pods", "outofcapacity", "esgotamento"],
    "dns_failure": ["dns", "resolução", "rede", "instabilidade na rede"],
    "certificate_error": ["cert-manager", "certificado", "tls", "ssl", "403"],
    "disk_exhaustion": ["disco", "disk", "pvc", "storage", "persistentvolume"],
    "deploy_pipeline": ["esteira", "deploy", "pipeline", "ci/cd", "ci/cd pipeline"],
    "scaling_failure": ["hpa", "autoscaler", "escalonamento", "scaling", "réplicas", "replicas"],
    "configuration_error": ["configuração", "configuration", "parâmetro", "parametro", "configurado inadequadamente"],
}

# Componentes afetados mapeados por keywords
COMPONENT_KEYWORDS = {
    "message-broker": ["message broker", "rabbitmq", "cloudamqp", "mensageria"],
    "ingress-nginx": ["ingress", "nginx", "roteamento"],
    "monitoring": ["monitoring", "telemetria", "apm", "datadog", "prometheus", "grafana"],
    "kube-system": ["node", "nó", "kubelet", "containerd", "kubernetes"],
    "webhook-service": ["reactive webhook", "webhook"],
    "platform-service-swiftmessenger": ["swiftmessenger", "swift messenger"],
    "lab-app-system": ["lab apps audit", "audit bridge", "roteamento"],
    "harbor": ["harbor", "registry", "container registry"],
    "deploy-pipelines": ["esteira", "pipeline", "ci/cd pipeline", "build agent"],
}

# Sintomas extraidos por keywords
SYMPTOM_KEYWORDS = {
    "pod_restart": ["reinício", "reinicio", "restart", "reciclagem", "morreu", "finalização"],
    "high_memory": ["memória", "memory", "consumo de memória", "escalada de memória"],
    "high_cpu": ["cpu", "consumo de cpu", "cpu elevado"],
    "connection_drop": ["conexões", "canceladas", "cancelamento", "timeout"],
    "queue_backlog": ["fila", "mensagens acumuladas", "backlog", "volume de mensagens"],
    "ha_break": ["indisponibilidade", "instabilidade", "fora do ar"],
    "latency": ["lentidão", "latência", "lento"],
    "pod_pending": ["pending", "pendente", "não conseguiu alocar"],
    "disk_pressure": ["disco", "disk pressure", "storage"],
}


def extract_date(filename):
    match = re.search(r'(\d{4}-\d{2}-\d{2})', filename)
    if match:
        return match.group(1)
    match = re.search(r'(\d{4}-\d{2}-\d{2})', filename.replace('_ ', '-'))
    return match.group(1) if match else "unknown"


def extract_environment(text):
    text_lower = text.lower()
    if "produção" in text_lower or "producao" in text_lower or "prd" in text_lower:
        return "prd"
    elif "staging" in text_lower or "stg" in text_lower or "homologação" in text_lower:
        return "stg"
    elif "dev" in text_lower or "desenvolvimento" in text_lower:
        return "dev"
    return "prd"  # Default: most postmortems are production


def classify_by_keywords(text, keyword_map):
    text_lower = text.lower()
    scores = {}
    for category, keywords in keyword_map.items():
        score = sum(1 for kw in keywords if kw.lower() in text_lower)
        if score > 0:
            scores[category] = score
    if scores:
        return sorted(scores, key=scores.get, reverse=True)
    return ["unknown"]


def extract_title(filename):
    name = os.path.splitext(filename)[0]
    name = re.sub(r'\.docx|\.pdf|\.txt', '', name, flags=re.IGNORECASE)
    name = re.sub(r'^\d{4}-\d{2}-\d{2}[_ ]*', '', name)
    return name.strip()


def generate_id(date, title):
    slug = re.sub(r'[^a-z0-9]+', '-', title.lower())[:40]
    return f"{date}-{slug}".rstrip('-')


def extract_resolution(text):
    text_lower = text.lower()
    markers = ["mitigação e resolução", "mitigação", "resolução", "solução"]
    for marker in markers:
        idx = text_lower.find(marker)
        if idx != -1:
            chunk = text[idx:idx+500]
            return chunk[:300].strip()
    return "Ver postmortem original para detalhes."


def index_postmortems():
    incidents = []
    all_symptoms = {}

    files = sorted([f for f in os.listdir(EXTRACTED_DIR) if f.endswith('.txt')])
    print(f"Indexando {len(files)} postmortems...")

    for filename in files:
        if filename == "Template.docx.txt" or filename.startswith("_data-iso"):
            continue

        filepath = os.path.join(EXTRACTED_DIR, filename)
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()

        date = extract_date(filename)
        title = extract_title(filename)
        incident_id = generate_id(date, title)
        env = extract_environment(text)
        root_causes = classify_by_keywords(text, ROOT_CAUSE_KEYWORDS)
        components = classify_by_keywords(text, COMPONENT_KEYWORDS)
        symptoms = classify_by_keywords(text, SYMPTOM_KEYWORDS)
        resolution = extract_resolution(text)

        incident = {
            "id": incident_id,
            "date": date,
            "title": title,
            "environment": env,
            "affected_component": components[0] if components else "unknown",
            "root_cause_category": root_causes[0] if root_causes else "unknown",
            "root_cause_secondary": root_causes[1] if len(root_causes) > 1 else None,
            "symptoms": symptoms[:5],
            "resolution_summary": resolution,
            "source_file": filepath
        }
        incidents.append(incident)

        # Acumula sintomas para pattern signatures
        key = tuple(sorted(symptoms[:3]))
        if key not in all_symptoms:
            all_symptoms[key] = {
                "signature": list(key),
                "known_cause": root_causes[0] if root_causes else "unknown",
                "historical_matches": [],
                "confidence_boost": 20
            }
        all_symptoms[key]["historical_matches"].append(incident_id)
        if len(all_symptoms[key]["historical_matches"]) > 1:
            all_symptoms[key]["confidence_boost"] = min(
                40, 20 + (len(all_symptoms[key]["historical_matches"]) * 5)
            )

        print(f"  [{date}] {title[:50]}... -> {root_causes[0]}")

    # Salvar incident-index.json
    index_path = os.path.join(MEMORY_DIR, "incident-index.json")
    with open(index_path, 'w', encoding='utf-8') as f:
        json.dump({"incidents": incidents, "total": len(incidents)}, f, indent=2, ensure_ascii=False)
    print(f"\nSalvo: {index_path} ({len(incidents)} incidentes)")

    # Salvar pattern-signatures.json
    patterns = list(all_symptoms.values())
    patterns_path = os.path.join(MEMORY_DIR, "pattern-signatures.json")
    with open(patterns_path, 'w', encoding='utf-8') as f:
        json.dump({"patterns": patterns, "total": len(patterns)}, f, indent=2, ensure_ascii=False)
    print(f"Salvo: {patterns_path} ({len(patterns)} padrões)")


if __name__ == "__main__":
    os.makedirs(MEMORY_DIR, exist_ok=True)
    index_postmortems()
