#!/usr/bin/env python3
"""
index_doc_anchors.py - Indexador Canônico de Páginas e Âncoras de Documentação LabPlatform
Antigravity OS - SRE Knowledge Engine (Tier-0 Safe / Read-Only)

Varre docs/architectures/docs/ e extrai:
1. Mapeamento exato de Âncoras de Alertas (<a id="...">, {#...})
2. Páginas dedicadas de Runbooks (conventions/observability/alerts/documentation/*.md)
3. URLs canônicas da plataforma (https://lab.app/doc/private/<route>)
4. Salva em .agent/knowledge/cmdb/doc_anchors.yaml e doc_anchors.json
"""

import os
import re
import yaml
import json
import sys

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DOCS_DIR = os.path.join(WORKSPACE_ROOT, 'docs/architectures', 'docs')
CMDB_DIR = os.path.join(WORKSPACE_ROOT, '.agent', 'knowledge', 'cmdb')
BASE_URL = "https://lab.app/doc/private"

def slugify(text):
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    return re.sub(r'[-\s]+', '-', text)

def build_index():
    if not os.path.exists(DOCS_DIR):
        print(f"❌ Diretório de documentação não encontrado: {DOCS_DIR}", file=sys.stderr)
        return

    index = {
        "metadata": {
            "source": "docs/architectures",
            "base_url": BASE_URL,
            "generated_at": "2026-09-22"
        },
        "alert_anchors": {},
        "alert_runbook_pages": {},
        "all_anchors": {},
        "pages": {}
    }

    for root, _, files in os.walk(DOCS_DIR):
        for f in files:
            if not f.endswith('.md'):
                continue

            file_abs = os.path.join(root, f)
            rel_path = os.path.relpath(file_abs, DOCS_DIR)
            
            # Cálculo de URL canônica do MkDocs
            if f == 'index.md':
                route = os.path.dirname(rel_path)
            else:
                route = os.path.splitext(rel_path)[0]
                
            clean_route = route.replace('\\', '/')
            if clean_route == '.' or clean_route == '':
                page_url = f"{BASE_URL}/"
            else:
                page_url = f"{BASE_URL}/{clean_route}/"

            with open(file_abs, 'r', encoding='utf-8', errors='ignore') as mf:
                content = mf.read()

            title = ""
            for line in content.splitlines():
                if line.startswith('# '):
                    title = line.replace('# ', '').strip()
                    break

            index["pages"][clean_route] = {
                "title": title,
                "file": rel_path,
                "url": page_url
            }

            # 1. Runbooks dedicados de alertas
            if 'alerts/documentation' in rel_path or 'conventions/observability/alerts/documentation' in rel_path:
                alert_id = os.path.splitext(f)[0]
                index["alert_runbook_pages"][alert_id] = {
                    "alert_name": alert_id,
                    "title": title,
                    "file": rel_path,
                    "url": page_url
                }
                index["alert_anchors"][alert_id] = page_url

            # 2. Âncoras explícitas HTML <a id="..."> ou <a name="...">
            html_anchors = re.findall(r'<a\s+[^>]*id=[\"\']([a-zA-Z0-9_\-]+)[\"\']', content)
            for anc in html_anchors:
                full_anc_url = f"{page_url}#{anc}"
                index["all_anchors"][anc] = full_anc_url
                # Se parecer nome de alerta ou estiver em página operacional
                if 'monitoring' in rel_path or 'alerts' in rel_path or '_' in anc:
                    index["alert_anchors"][anc] = full_anc_url

            # 3. Âncoras explícitas MkDocs {#id}
            attr_anchors = re.findall(r'\{\s*#([a-zA-Z0-9_\-]+)\s*\}', content)
            for anc in attr_anchors:
                full_anc_url = f"{page_url}#{anc}"
                index["all_anchors"][anc] = full_anc_url
                if 'monitoring' in rel_path or 'alerts' in rel_path or '_' in anc:
                    index["alert_anchors"][anc] = full_anc_url

    # Salva no CMDB
    yaml_target = os.path.join(CMDB_DIR, 'doc_anchors.yaml')
    json_target = os.path.join(CMDB_DIR, 'doc_anchors.json')
    
    with open(yaml_target, 'w', encoding='utf-8') as yf:
        yaml.dump(index, yf, sort_keys=False, allow_unicode=True)

    with open(json_target, 'w', encoding='utf-8') as jf:
        json.dump(index, jf, indent=2, ensure_ascii=False)

    print(f"\n📚 INDEXAÇÃO DE DOCUMENTAÇÃO LabAPPS CONCLUÍDA")
    print("=" * 80)
    print(f"📄 Total de Páginas Mapeadas: {len(index['pages'])}")
    print(f"🚨 Total de Âncoras de Alertas Indexadas: {len(index['alert_anchors'])}")
    print(f"📖 Páginas Dedicadas de Runbooks: {len(index['alert_runbook_pages'])}")
    print(f"🔗 Total Geral de Âncoras Registradas: {len(index['all_anchors'])}")
    print(f"💾 Salvo em: {yaml_target} e {json_target}")
    print("=" * 80)

if __name__ == "__main__":
    build_index()
