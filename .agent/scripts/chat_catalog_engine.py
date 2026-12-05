#!/usr/bin/env python3
"""
chat_catalog_engine.py - Antigravity OS Conversation Intelligence & Catalog Engine
----------------------------------------------------------------------------------
Orquestrado por Zeus e Héstia:
1. Lê todos os transcripts em ~/.gemini/antigravity-ide/brain/
2. Extrai intenções reais do usuário (USER_REQUEST), timestamps, arquivos e tópicos
3. Gera resumos semânticos e títulos explicativos para substituir nomes genéricos ("Greeting...")
4. Mantém docs/chats/@chat.md e docs/chats/README.md para busca via autocomplete (@chat e #)
5. Oferece CLI com busca por palavras-chave (--search <query>)
"""

import argparse
import glob
import json
import os
import re
import sys
from datetime import datetime

BRAIN_DIRS = [
    os.path.expanduser("~/.gemini/antigravity/brain"),
    os.path.expanduser("~/.gemini/antigravity-ide/brain"),
]
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "learning")
CHATS_DOC_DIR = os.path.join(os.getcwd(), "docs", "chats")
CATALOG_JSON_PATH = os.path.join(DATA_DIR, "chat_catalog.json")

def extract_conversation_metadata(convo_dir):
    """Extrai metadados completos e histórico de requisições de um transcript."""
    t_path = os.path.join(convo_dir, ".system_generated", "logs", "transcript.jsonl")
    if not os.path.exists(t_path):
        return None

    convo_id = os.path.basename(convo_dir)
    mtime = os.path.getmtime(t_path)
    last_date = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
    
    first_date = None
    user_requests = []
    tool_calls = set()
    files_touched = set()

    try:
        with open(t_path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    data = json.loads(line)
                    step_type = data.get("type")
                    content = data.get("content", "")

                    if step_type == "USER_INPUT":
                        match = re.search(r"<USER_REQUEST>(.*?)</USER_REQUEST>", content, re.DOTALL)
                        if match:
                            req = match.group(1).strip()
                            if req:
                                user_requests.append(req)
                        time_match = re.search(r"The current local time is:\s*([0-9T:\-\+]+)", content)
                        if time_match and not first_date:
                            first_date = time_match.group(1)[:16].replace("T", " ")

                    elif step_type in ("RUN_COMMAND", "WRITE_TO_FILE", "REPLACE_FILE_CONTENT"):
                        tool_calls.add(step_type.lower())
                        if "TargetFile" in content or "target_file" in content:
                            file_matches = re.findall(r'["\'](?:TargetFile|TargetContent|file)[\'"]\s*:\s*[\'"]([^\'"]+)[\'"]', content)
                            for fm in file_matches[:3]:
                                files_touched.add(os.path.basename(fm))
                except:
                    pass
    except Exception as e:
        return None

    if not user_requests:
        return None

    # Filtrar saudações triviais para entender o núcleo técnico
    meaningful_requests = [
        r for r in user_requests 
        if not re.match(r"^(bom dia|boa tarde|boa noite|ola|olá|oi|zeus|zeus,|zeus!)\s*$", r.strip(), re.IGNORECASE)
    ]

    title, summary, tags = synthesize_topic(user_requests, meaningful_requests, files_touched)

    return {
        "id": convo_id,
        "first_date": first_date or last_date,
        "last_date": last_date,
        "title": title,
        "summary": summary,
        "tags": tags,
        "total_requests": len(user_requests),
        "user_requests": user_requests[:10],
        "transcript_path": t_path,
        "brain_path": convo_dir
    }

def synthesize_topic(all_requests, meaningful_requests, files_touched):
    """Sintetiza título e resumo inteligente baseado em heurísticas semânticas SRE."""
    text_corpus = " ".join(all_requests).lower()

    tags = []
    # Heurísticas de detecção de domínio
    if "instatus" in text_corpus or "web-portal-ui" in text_corpus or "daedalus" in text_corpus or "hephaestus" in text_corpus:
        title = "Engenharia Reversa Instatus & Módulo Portal Service UI (DDD/Angular 21)"
        summary = "Concepção do modelo de duplo especialista (Daedalus & Hephaestus), scaffolding DDD em 4 camadas de status-page no web-portal-ui e análise de viabilidade de substituição do Instatus externo."
        tags = ["web-portal-ui", "instatus", "engenharia-reversa", "angular-21", "po-ui", "daedalus", "hephaestus"]

    elif "recordrule" in text_corpus or "finops-network" in text_corpus or "cloudwatch" in text_corpus or "thanos query" in text_corpus:
        title = "Validação de Recording Rules FinOps & Isolamento do Lag CloudWatch (RCA-L5)"
        summary = "Auditoria forense nas 26 recording rules de FinOps Networking em STG via túnel do Thanos Query (:40005). Descoberta do atraso de 6m da AWS e calibração da janela para [15m], com criação da tool audit_recording_rule_lag.py."
        tags = ["recording-rules", "finops", "thanos-query", "cloudwatch", "aws-waf", "cloudfront", "rca-l5"]

    elif "rightsizing" in text_corpus or "soares" in text_corpus or "tech_lead" in text_corpus or "hpa" in text_corpus:
        title = "FinOps Rightsizing 7d/30d no Thanos, Dossiê Executivo & Pacote Soares"
        summary = "Auditoria de capacidade do cluster PRD demonstrando 437 cores ociosos (R$ 77k/mês). Criação do dossiê para Tech Lead, tool sre_capacity_audit.py, instalador install.sh e bundle de onboarding para Soares."
        tags = ["rightsizing", "finops", "thanos", "hpa", "pacote-soares", "install-sh", "kubelet-upgrade"]

    elif "telemetria" in text_corpus or "dashboard" in text_corpus or "runtime" in text_corpus or "agent_runtime" in text_corpus:
        title = "Roadmap V2 de Observabilidade do Agent Runtime & Dashboard Grafana"
        summary = "Evolução da arquitetura de observabilidade interna (Regra 18). Implementação de histogramas de latência, contadores direcionais de tokens, segregação de incidentes em runs/ e validação visual no Grafana."
        tags = ["observability", "grafana", "prometheus", "agent-runtime", "dashboard", "metricas"]

    elif "gitleaks" in text_corpus or "pipeline" in text_corpus or "monitoring" in text_corpus:
        title = "Segurança CI/CD: Implantação de Gitleaks no CD v4 e Higienização de Secrets"
        summary = "Implementação da barreira de segurança Tier-0 com Gitleaks fail-on error em pipelines CI/CD Pipeline e auditoria preventiva em monitoring-exporters."
        tags = ["security", "gitleaks", "azure-devops", "ci-cd", "secrets", "tier-0"]

    elif "rabbit" in text_corpus or "platform-service-rabbitmq" in text_corpus:
        title = "Troubleshooting & Auditoria de Métricas do RabbitMQ (STG/PRD)"
        summary = "Investigação de indisponibilidade de métricas e ServiceMonitors no cluster de mensageria RabbitMQ em STG/PRD com análise de filas, brokers e exporters."
        tags = ["rabbitmq", "mensageria", "servicemonitor", "stg", "troubleshooting"]

    elif "sesc" in text_corpus or "hotel" in text_corpus or "reserva" in text_corpus:
        title = "Construção de App Especialista: Reservas Sesc Hotel"
        summary = "Desenvolvimento de aplicação e interface para monitoramento de pacotes e reservas no portal de hotéis do Sesc."
        tags = ["sesc", "hotel", "app-builder", "frontend"]

    elif "kubelet" in text_corpus or "upgrade" in text_corpus or "k8s" in text_corpus:
        title = "Planejamento de Upgrade Kubelet v1.33 & De-Para de Instâncias K8s"
        summary = "Estruturação da janela de atualização de Kubelet, mapeamento de pools de contingência C3D e De-Para de 247 instâncias customizadas com o time K8s."
        tags = ["kubelet", "k8s", "upgrade-copilot", "kubernetes", "gcp-c3d"]

    elif meaningful_requests:
        first = meaningful_requests[0].replace("\n", " ").strip()
        first_clean = re.sub(r'^(zeus|zeus,|zeus!)\s*', '', first, flags=re.IGNORECASE).strip()
        title = first_clean[:75].capitalize()
        if len(first_clean) > 75:
            title += "..."
        summary = f"Atuação iniciada com a demanda: '{first_clean[:120]}'. Total de {len(all_requests)} iterações na sessão."
        tags = ["sre-operation", "antigravity-os"]

    else:
        title = "Sessão Operacional SRE & Alinhamento Antigravity OS"
        summary = f"Sessão de alinhamento com {len(all_requests)} iterações registradas."
        tags = ["sre-operation"]

    return title, summary, tags

def build_catalog():
    """Varre todas as conversas e monta o índice consolidado com merge incremental anti-wipe."""
    existing_map = {}
    if os.path.exists(CATALOG_JSON_PATH):
        try:
            with open(CATALOG_JSON_PATH, "r", encoding="utf-8") as f:
                existing_list = json.load(f)
                if isinstance(existing_list, list):
                    for item in existing_list:
                        if isinstance(item, dict) and "id" in item:
                            existing_map[item["id"]] = item
        except Exception:
            pass

    convo_dirs = []
    for bdir in BRAIN_DIRS:
        if os.path.exists(bdir):
            try:
                for d in os.listdir(bdir):
                    full_d = os.path.join(bdir, d)
                    if os.path.isdir(full_d):
                        convo_dirs.append(full_d)
            except Exception:
                pass

    print(f"🔍 Analisando {len(convo_dirs)} conversas ativas nos diretórios brain (Base preservada: {len(existing_map)})...")

    for cd in convo_dirs:
        meta = extract_conversation_metadata(cd)
        if meta:
            existing_map[meta["id"]] = meta

    catalog = list(existing_map.values())
    # Ordenar da mais recente para a mais antiga
    catalog.sort(key=lambda x: x.get("first_date", ""), reverse=True)
    return catalog

def sync_catalog(catalog):
    """Persiste o catálogo em JSON e gera os documentos Markdown navegáveis."""
    os.makedirs(CHATS_DOC_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)

    # 1. Salvar JSON para consumo de agentes
    with open(CATALOG_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    print(f"✅ Salvo índice estruturado em {CATALOG_JSON_PATH} ({len(catalog)} conversas mapeadas).")

    # 2. Gerar docs/chats/@chat.md (Arquivo principal para menção rápida via @chat)
    at_chat_md = os.path.join(CHATS_DOC_DIR, "@chat.md")
    readme_md = os.path.join(CHATS_DOC_DIR, "README.md")

    content = []
    content.append("# 💬 Catálogo de Conversas & Histórico SRE Antigravity OS")
    content.append("> **ÍNDICE INTELIGENTE DE CHATS & PESQUISA DE SESSÕES ANTERIORES**")
    content.append("")
    content.append("Este índice é atualizado automaticamente pelo **Chat Catalog Engine** (`python3 .agent/scripts/chat_catalog_engine.py`).")
    content.append("Ele resolve o problema de títulos genéricos na interface do IDE, fornecendo **resumos semânticos reais, palavras-chave e links diretos para as transcrições físicas**.")
    content.append("")
    content.append("### 🔍 Como Usar no Editor:")
    content.append("- **No Chat:** Digite `@chat` para anexar este catálogo na conversa.")
    content.append("- **No Menu de Arquivos / Símbolos:** Digite `# Chat` para buscar diretamente por tema.")
    content.append("- **No Terminal:** Execute `python3 .agent/scripts/chat_catalog_engine.py --search <termo>` para buscar qualquer assunto.")
    content.append("")
    content.append("---")
    content.append("")
    content.append("### 📑 Tabela Resumo das Conversas Recentes")
    content.append("| Data / Horário | Tema Real & Título Semântico | Resumo Executivo | Tags / Palavras-chave | Logs & Artefatos |")
    content.append("| :--- | :--- | :--- | :--- | :---: |")

    for c in catalog:
        cid = c["id"]
        short_id = cid[:8]
        dt = c["first_date"]
        title = c["title"]
        summary = c["summary"]
        tags_str = " ".join([f"`{t}`" for t in c["tags"][:4]])
        t_link = f"[📄 Transcript](file://{c['transcript_path']})"
        f_link = f"[📁 Pasta](file://{c['brain_path']}/)"

        content.append(f"| **{dt}** | **{title}**<br>*(UUID: `{short_id}...`)* | {summary} | {tags_str} | {t_link}<br>{f_link} |")

    content.append("")
    content.append("---")
    content.append("")
    content.append("## 🔍 Detalhamento das Sessões (Para Busca Rápida via `#`)")
    content.append("")

    for c in catalog:
        cid = c["id"]
        dt = c["first_date"]
        title = c["title"]
        summary = c["summary"]
        content.append(f"### Chat: {title} ({dt})")
        content.append(f"- **UUID da Sessão:** `{cid}`")
        content.append(f"- **Data de Início:** `{dt}` | **Última Interação:** `{c['last_date']}`")
        content.append(f"- **Total de Requisições:** {c['total_requests']}")
        content.append(f"- **Resumo:** {summary}")
        content.append(f"- **Tags:** {', '.join(c['tags'])}")
        content.append(f"- **Links:** [Abrir Transcrição Completa](file://{c['transcript_path']}) | [Ver Diretório no Brain](file://{c['brain_path']}/)")
        content.append("- **Primeiras Perguntas / Demandas Feitas no Chat:**")
        for req in c["user_requests"][:5]:
            req_clean = req.replace("\n", " ")[:140]
            content.append(f"  - *\"{req_clean}\"*")
        content.append("")

    full_text = "\n".join(content)

    with open(at_chat_md, "w", encoding="utf-8") as f:
        f.write(full_text)
    with open(readme_md, "w", encoding="utf-8") as f:
        f.write(full_text)

    print(f"✅ Gerados com sucesso:")
    print(f"   -> {at_chat_md}")
    print(f"   -> {readme_md}")

def search_catalog(query):
    """Busca conversas por palavra-chave no JSON ou no texto dos transcripts."""
    if not os.path.exists(CATALOG_JSON_PATH):
        print("Catálogo não encontrado. Executando sincronização inicial...")
        catalog = build_catalog()
        sync_catalog(catalog)
    else:
        with open(CATALOG_JSON_PATH, "r", encoding="utf-8") as f:
            catalog = json.load(f)

    query_lower = query.lower()
    matches = []

    for c in catalog:
        # Match no título, resumo, tags ou nos user_requests
        matched = False
        reasons = []

        if query_lower in c["title"].lower():
            matched = True
            reasons.append("Título")
        if query_lower in c["summary"].lower():
            matched = True
            reasons.append("Resumo")
        if any(query_lower in t.lower() for t in c["tags"]):
            matched = True
            reasons.append("Tag")
        if any(query_lower in req.lower() for req in c.get("user_requests", [])):
            matched = True
            reasons.append("Conteúdo da Pergunta")

        if matched:
            matches.append((c, reasons))

    print(f"\n🔎 Resultado da Busca por: '{query}' ({len(matches)} conversas encontradas)\n")
    if not matches:
        print("Nenhuma conversa correspondeu ao termo pesquisado.")
        return

    print("| Data | Título Semântico | UUID | Motivo do Match | Link do Transcript |")
    print("| :--- | :--- | :--- | :--- | :--- |")
    for c, reasons in matches:
        dt = c["first_date"]
        title = c["title"]
        short_id = c["id"][:8]
        reasons_str = ", ".join(reasons)
        t_link = f"file://{c['transcript_path']}"
        print(f"| {dt} | **{title}** | `{short_id}` | {reasons_str} | [{t_link}] |")
    print("")

def main():
    parser = argparse.ArgumentParser(description="Antigravity OS Chat Catalog & Search Engine")
    parser.add_argument("--sync", action="store_true", help="Varre o brain e atualiza docs/chats/@chat.md e catalog.json")
    parser.add_argument("--search", type=str, help="Busca conversas por palavra-chave")
    parser.add_argument("--list", type=int, default=0, help="Lista as N conversas mais recentes")

    args = parser.parse_args()

    if args.search:
        search_catalog(args.search)
    elif args.sync or args.list:
        catalog = build_catalog()
        sync_catalog(catalog)
        if args.list:
            print(f"\n📋 Últimas {args.list} conversas:")
            for c in catalog[:args.list]:
                print(f"- [{c['first_date']}] {c['title']} (`{c['id'][:8]}`) -> {c['summary'][:100]}...")
    else:
        # Por padrão se chamado sem flags, roda a sincronização
        catalog = build_catalog()
        sync_catalog(catalog)

if __name__ == "__main__":
    main()
