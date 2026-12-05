#!/usr/bin/env python3
"""
doc_gap_detector.py - Detector de Lacunas e Oportunidades de Contribuição para a Documentação Oficial Lab Platform
Varre nosso acervo operacional (postmortems, padrões de arquitetura, incidentes e contratos) e cruza
com o repositório 'docs/architectures/docs/' para identificar:
  1. MISSING_RUNBOOK: Alertas reais sem runbook dedicado
  2. MISSING_FAQ: Incidentes e bugs resolvidos sem entrada no FAQ oficial
  3. MISSING_GUIDE: Padrões arquiteturais e convenções consolidadas sem documentação correspondente
"""

import os
import sys
import json
import yaml
import re

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DOCS_DIR = os.path.join(BASE_DIR, 'docs/architectures', 'docs')
PATTERNS_DIR = os.path.join(BASE_DIR, '.agent', 'knowledge', 'patterns')
POSTMORTEMS_DIR = os.path.join(BASE_DIR, 'docs', 'postmortems')
STANDARDS_DIR = os.path.join(BASE_DIR, '.agent', 'kernel', 'standards')
RUNBOOKS_DIR = os.path.join(DOCS_DIR, 'conventions', 'observability', 'alerts', 'documentation')

def get_existing_runbooks():
    if not os.path.exists(RUNBOOKS_DIR):
        return set()
    runbooks = set()
    for root, _, files in os.walk(RUNBOOKS_DIR):
        for f in files:
            if f.endswith('.md'):
                runbooks.add(f.replace('.md', '').lower())
                # Also directory name if index.md
                parent = os.path.basename(root).lower()
                runbooks.add(parent)
    return runbooks

def get_existing_faq():
    faq_file = os.path.join(DOCS_DIR, 'faq.md')
    if not os.path.exists(faq_file):
        return ""
    with open(faq_file, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read().lower()

def get_all_doc_files():
    doc_files = []
    for root, _, files in os.walk(DOCS_DIR):
        for f in files:
            if f.endswith('.md'):
                doc_files.append(os.path.relpath(os.path.join(root, f), DOCS_DIR).lower())
    return doc_files

def detect_missing_runbooks():
    existing = get_existing_runbooks()
    gaps = []
    
    # Check known alerts from doc_anchors and active incident cases
    anchors_file = os.path.join(BASE_DIR, '.agent', 'knowledge', 'cmdb', 'doc_anchors.json')
    if os.path.exists(anchors_file):
        with open(anchors_file, 'r') as f:
            data = json.load(f)
            anchors = data.get('alert_anchors', {})
            for alert_name, url in anchors.items():
                alert_clean = alert_name.lower().replace('-', '').replace('_', '')
                # If it only links to an anchor table in monitoring.md, it lacks a dedicated runbook!
                if "conventions/observability/alerts/documentation" not in url:
                    gaps.append({
                        "type": "MISSING_RUNBOOK",
                        "target_name": alert_name,
                        "suggested_path": f"conventions/observability/alerts/documentation/{alert_name}/index.md",
                        "current_status": "Apenas âncora em tabela genérica de monitoramento",
                        "priority": "HIGH" if "critical" in alert_name.lower() or "error" in alert_name.lower() else "MEDIUM",
                        "rationale": f"Alerta '{alert_name}' não possui runbook dedicado com fluxo passo a passo de troubleshooting e remediação."
                    })
    return gaps

def detect_missing_faqs():
    existing_faq = get_existing_faq()
    gaps = []
    
    # Scan patterns in .agent/knowledge/patterns/
    if os.path.exists(PATTERNS_DIR):
        for f in sorted(os.listdir(PATTERNS_DIR)):
            if f.endswith('.yaml') or f.endswith('.md'):
                p_path = os.path.join(PATTERNS_DIR, f)
                with open(p_path, 'r', errors='ignore') as fp:
                    content = fp.read()
                
                name_clean = f.replace('.yaml', '').replace('.md', '').replace('_', ' ')
                # Check if keywords appear in faq.md
                keywords = name_clean.split()
                matches = sum(1 for kw in keywords if len(kw) > 3 and kw.lower() in existing_faq)
                
                if matches < 2:
                    gaps.append({
                        "type": "MISSING_FAQ",
                        "target_name": f.replace('.yaml', '').replace('.md', ''),
                        "category": "Troubleshooting & Casos Reais de Produção",
                        "suggested_section": "Troubleshooting de Infraestrutura" if "k8s" in f or "gcp" in f else "Banco de Dados e Mensageria" if "rabbit" in f or "mongo" in f else "Geral",
                        "source_file": os.path.relpath(p_path, BASE_DIR),
                        "priority": "HIGH" if "quota" in f or "ulimit" in f or "oidc" in f or "leak" in f else "MEDIUM",
                        "rationale": f"Padrão operacional '{name_clean}' catalogado após incidente real não possui entrada no FAQ oficial da plataforma."
                    })
    return gaps

def detect_missing_guides():
    all_docs = " ".join(get_all_doc_files())
    gaps = []
    
    # 1. Contrato V8 de Alertas
    if "alert-contract-v8" not in all_docs and "governance-v8" not in all_docs:
        gaps.append({
            "type": "MISSING_GUIDE",
            "target_name": "contrato-governanca-alertas-v8",
            "suggested_path": "conventions/observability/alerts/contrato-governanca-alertas-v8.md",
            "source_file": ".agent/kernel/standards/alert_governance_standard.md",
            "priority": "P0_CRITICAL",
            "rationale": "A documentação oficial ainda descreve o padrão legado; o Contrato V8 (4 pilares, Kustomize JSON6902 'op: test', drill-down PromQL) não está publicado."
        })
        
    # 2. Guia de Prevenção de Double Scraping no Prometheus
    if "double-scraping" not in all_docs:
        gaps.append({
            "type": "MISSING_GUIDE",
            "target_name": "guia-boas-praticas-exporters-promql",
            "suggested_path": "conventions/observability/metrics/exporters/guia-boas-praticas-exporters-promql.md",
            "source_file": "docs/postmortems/INC-20260916-RABBITMQ-DOUBLE-SCRAPING.md",
            "priority": "HIGH",
            "rationale": "Lição aprendida do incidente de double scraping (exporters paralelos inflando sum() global sem namespace) não documentada para as squads."
        })
        
    # 3. Guia de Resiliência de Upgrades K8s & Quotas de CPU GCP
    if "upgrade-resilience" not in all_docs and "anti-update-myopia" not in all_docs:
        gaps.append({
            "type": "MISSING_GUIDE",
            "target_name": "resiliencia-upgrades-kubernetes-k8s",
            "suggested_path": "conventions/operations/resiliencia-upgrades-kubernetes-k8s.md",
            "source_file": "docs/upgrades/UPG-20260919-PRD/PLANO_MESTRE_CONSOLIDADO_TAB1784.md",
            "priority": "HIGH",
            "rationale": "Metodologia de upgrade sem downtime no K8s (v1.31 -> v1.33), saturação de cotas N2 (1000 CPUs), migração N2D e Lei Anti-Update-Myopia."
        })
        
    # 4. Diretrizes de Governança de Agentes de IA & Sandboxing
    if "ai-governance" not in all_docs and "smart-harness" not in all_docs:
        gaps.append({
            "type": "MISSING_GUIDE",
            "target_name": "governanca-agentes-ia-sandboxing",
            "suggested_path": "conventions/security/governanca-agentes-ia-sandboxing.md",
            "source_file": "docs/architectures/smart_harness_ai_governance.md",
            "priority": "MEDIUM",
            "rationale": "Modelo de segurança RBAC para Agentes Cognitivos (DevOps Read-Only vs SRE Read-Write pós-alerta) e arquitetura de MCPs corporativos."
        })
        
    return gaps

def main():
    print("🔎 VARREDURA DE LACUNAS E OPORTUNIDADES DE CONTRIBUIÇÃO (DOC GAP DETECTOR)...")
    
    missing_runbooks = detect_missing_runbooks()
    missing_faqs = detect_missing_faqs()
    missing_guides = detect_missing_guides()
    
    total_gaps = len(missing_runbooks) + len(missing_faqs) + len(missing_guides)
    
    if "--json" in sys.argv:
        print(json.dumps({
            "missing_guides": missing_guides,
            "missing_faqs": missing_faqs[:10], # sample
            "missing_runbooks": missing_runbooks[:10], # sample
            "total_gaps": total_gaps
        }, indent=2, ensure_ascii=False))
        return

    print("\n" + "=" * 80)
    print(f"📊 OPORTUNIDADES DETECTADAS ({total_gaps} lacunas no repositório oficial da Lab Platform):")
    print("=" * 80)
    
    print(f"\n📘 1. GUIAS & PADRÕES ARQUITETURAIS RECOMENDADOS PARA PUBLICAÇÃO ({len(missing_guides)}):")
    for g in missing_guides:
        print(f"  • [{g['priority']}] {g['target_name']}")
        print(f"    - Destino Sugerido: docs/{g['suggested_path']}")
        print(f"    - Fonte Interna:    {g['source_file']}")
        print(f"    - Racional:         {g['rationale']}")
        
    print(f"\n❓ 2. TROUBLESHOOTINGS & CASOS DE FAQ REAIS NÃO DOCUMENTADOS (Amostra de {len(missing_faqs)}):")
    for f in missing_faqs[:8]:
        print(f"  • [{f['priority']}] {f['target_name']}")
        print(f"    - Seção FAQ:      {f['suggested_section']}")
        print(f"    - Fonte Interna:  {f['source_file']}")
        print(f"    - Racional:       {f['rationale']}")
        
    print(f"\n🚨 3. RUNBOOKS DE ALERTAS FALTANTES NA DOC PRIVADA (Amostra de {len(missing_runbooks)}):")
    for r in missing_runbooks[:8]:
        print(f"  • [{r['priority']}] {r['target_name']}")
        print(f"    - Destino:        docs/{r['suggested_path']}")
        print(f"    - Status Atual:   {r['current_status']}")

    print("\n" + "=" * 80)
    print("💡 Use 'python3 .agent/scripts/doc_publisher.py --candidate <target_name>' para gerar e publicar!")
    print("=" * 80)

if __name__ == '__main__':
    main()
