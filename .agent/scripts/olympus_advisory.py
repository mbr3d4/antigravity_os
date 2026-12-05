#!/usr/bin/env python3
"""
olympus_advisory.py - Motor de Aconselhamento Proativo do Antigravity OS (Dicas do Olimpo)
Modo: Estudos, Arquitetura & Labs Pessoais.

Transforma o histórico de estudos, diários Obsidian, laboratórios e aprendizados
em orientação proativa, boas práticas de engenharia e disciplina técnica.
"""

import os
import re
import json
import glob
import argparse
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.abspath(os.path.join(SCRIPT_DIR, '..', '..'))


def get_latest_journal():
    pattern = os.path.join(WORKSPACE, 'docs', 'journal', '*', '*', '*.md')
    files = glob.glob(pattern)
    if not files:
        return None, None
    dated = []
    for f in files:
        b = os.path.basename(f)
        m = re.match(r'(\d{4}-\d{2}-\d{2})\.md$', b)
        if m:
            dated.append((m.group(1), f))
    if not dated:
        return None, None
    dated.sort(key=lambda x: x[0], reverse=True)
    return dated[0]


def load_feedback_ledger():
    """Lê o ledger de feedback e retorna o estado de supressão, snooze e reforço."""
    ledger_file = os.path.join(WORKSPACE, '.agent', 'data', 'learning', 'feedback_ledger.jsonl')
    if not os.path.exists(ledger_file):
        return {}
    feedback_state = {}
    now = datetime.now()
    try:
        with open(ledger_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    target_id = data.get('target_id')
                    state = data.get('state')
                    snooze_until = data.get('snooze_until')
                    is_snoozed = False
                    if state == 'SNOOZED' and snooze_until:
                        try:
                            if now < datetime.fromisoformat(snooze_until):
                                is_snoozed = True
                        except Exception:
                            pass
                    feedback_state[target_id] = {
                        'state': state,
                        'is_snoozed': is_snoozed,
                        'action': data.get('action'),
                        'reward': data.get('reward', 0.0),
                        'timestamp': data.get('timestamp'),
                    }
                except Exception:
                    pass
    except Exception:
        pass
    return feedback_state


def analyze_context():
    """Varre diários, labs e runs ativos para gerar dicas contextuais."""
    latest_date, journal_path = get_latest_journal()
    journal_content = ""
    if journal_path and os.path.exists(journal_path):
        with open(journal_path, 'r', encoding='utf-8') as f:
            journal_content = f.read()

    labs_dir = os.path.join(WORKSPACE, 'labs')
    active_labs = []
    if os.path.isdir(labs_dir):
        active_labs = [
            d for d in sorted(os.listdir(labs_dir))
            if os.path.isdir(os.path.join(labs_dir, d)) and not d.startswith('.')
        ]

    runs_dir = os.path.join(WORKSPACE, 'runs')
    active_runs = []
    if os.path.isdir(runs_dir):
        active_runs = [
            d for d in sorted(os.listdir(runs_dir))
            if os.path.isdir(os.path.join(runs_dir, d)) and not d.startswith('.')
        ]

    return {
        'current_date': latest_date or datetime.now().strftime('%Y-%m-%d'),
        'journal_file': os.path.relpath(journal_path, WORKSPACE) if journal_path else None,
        'journal_content': journal_content,
        'active_labs': active_labs,
        'active_runs': active_runs,
    }


def generate_advisories(context):
    """Gera recomendações proativas baseadas no estado real do workspace de estudos/labs."""
    candidates = []

    if not context.get('journal_file'):
        candidates.append({
            'id': 'ADV-LAB-FIRST-JOURNAL',
            'category': 'Estudos & Memória',
            'category_badge': '📚 Estudos',
            'priority': 'P1',
            'priority_badge': '`[ P1 ]`',
            'title': 'Inicialize seu Diário de Estudos & Labs (Obsidian)',
            'advice': 'Nenhum diário registrado em `docs/journal/` ainda. Documente seus experimentos, descobertas e hipóteses para que o Antigravity OS faça handover automático entre sessões.',
            'origin': 'Workspace Fresh Boot',
            'suggested_action': 'Inicie um estudo ou lab e peça ao Zeus para registrar no diário.'
        })

    if not context.get('active_labs'):
        candidates.append({
            'id': 'ADV-LAB-FIRST-EXPERIMENT',
            'category': 'Laboratórios',
            'category_badge': '🧪 Labs',
            'priority': 'P1',
            'priority_badge': '`[ P1 ]`',
            'title': 'Pronto para o Primeiro Laboratório Reprodutível',
            'advice': 'O diretório `labs/` está limpo e pronto para receber seus ambientes (Kubernetes/Kind/k3s, Observabilidade, Cilium, Terraform, Python, etc.) com manifestos completos e validação automatizada.',
            'origin': 'Labs Engine Ready',
            'suggested_action': 'Defina o tema do seu primeiro lab e acione o conselho de especialistas.'
        })

    feedback_ledger = load_feedback_ledger()
    active_advisories = []
    for adv in candidates:
        fb = feedback_ledger.get(adv['id'], {})
        if fb.get('state') in ('RESOLVED', 'DISMISSED'):
            continue
        if fb.get('is_snoozed'):
            continue
        active_advisories.append(adv)

    return active_advisories[:3]


def format_markdown(advisories):
    if not advisories:
        return ""
    lines = [
        "### 💡 DICAS DO OLIMPO — ACONSELHAMENTO PROATIVO (LABS & ESTUDOS)",
        "> *Conhecimento acumulado transformado em orientação prática, boas práticas e disciplina de engenharia.*",
        "",
        "| # | Categoria | Nível | Dica do Olimpo | Origem Factual | Ação Recomendada |",
        "| :-: | :--- | :---: | :--- | :--- | :--- |",
    ]
    for idx, adv in enumerate(advisories, 1):
        lines.append(
            f"| **{idx}** | {adv['category_badge']} | {adv['priority_badge']} | "
            f"**{adv['title']}**<br/>{adv['advice']} | `{adv['origin']}` | {adv['suggested_action']} |"
        )
    lines.append("")
    lines.append(
        "> 💬 **Feedback em tempo real:** Responda naturalmente no chat "
        "(ex: *\"Zeus, dica 1 resolvida\"*, *\"Zeus, adiar dica 2\"*, *\"Zeus, dica 1 foi útil\"*) "
        "para retroalimentar o loop de aprendizado contínuo."
    )
    return "\n".join(lines)


def format_advisory_markdown(advisories):
    return format_markdown(advisories)


def run_advisory():
    ctx = analyze_context()
    advisories = generate_advisories(ctx)
    return {
        "date": ctx["current_date"],
        "advisories": advisories,
        "markdown": format_markdown(advisories),
    }


def main():
    parser = argparse.ArgumentParser(description="Motor de Aconselhamento Proativo do Antigravity OS")
    parser.add_argument("--json", action="store_true", help="Saída estruturada em JSON")
    args = parser.parse_args()

    ctx = analyze_context()
    advisories = generate_advisories(ctx)

    if args.json:
        print(json.dumps({
            "date": ctx["current_date"],
            "advisories": advisories,
            "markdown": format_markdown(advisories),
        }, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(advisories))


if __name__ == "__main__":
    main()
