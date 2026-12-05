#!/usr/bin/env python3
"""
record_feedback.py - Motor Unificado de Captura de Feedback em Tempo Real
Antigravity OS - Closed-Loop Learning System

Permite registrar feedback imediato para:
- Dicas do Olimpo (olympus_advisory)
- Modo Zeus Curioso (hipóteses e matéria escura)
- Alertas e Recomendações Gerais

Ações Suportadas:
- util: Recompensa positiva (+1.0), reforça prioridade da categoria/padrão.
- resolvido: O operador já executou a ação. Suprime a exibição permanentemente.
- adiar: O operador deseja ver depois. Aplica cooldown temporal de 24h.
- irrelevante: Não se aplica ao contexto. Suprime e penaliza o peso do padrão.
- desatualizado: Informação obsoleta. Suprime e despacha para revisão no Modo Curioso.

Pode ser acionado via CLI, API REST do Portal ou Linguagem Natural no Chat.
"""

import os
import sys
import json
import re
import argparse
from datetime import datetime, timedelta

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.abspath(os.path.join(SCRIPT_DIR, '..', '..'))
LEARNING_DIR = os.path.join(WORKSPACE, '.agent', 'data', 'learning')
FEEDBACK_FILE = os.path.join(LEARNING_DIR, 'feedback_ledger.jsonl')

ACTION_MAP = {
    'util': {'name': 'Útil', 'reward': 1.0, 'state': 'ACTIVE', 'badge': '👍 Útil'},
    'like': {'name': 'Útil', 'reward': 1.0, 'state': 'ACTIVE', 'badge': '👍 Útil'},
    'resolvido': {'name': 'Já Resolvido', 'reward': 1.0, 'state': 'RESOLVED', 'badge': '✅ Já Resolvido'},
    'done': {'name': 'Já Resolvido', 'reward': 1.0, 'state': 'RESOLVED', 'badge': '✅ Já Resolvido'},
    'ok': {'name': 'Já Resolvido', 'reward': 1.0, 'state': 'RESOLVED', 'badge': '✅ Já Resolvido'},
    'adiar': {'name': 'Adiar (24h)', 'reward': 0.0, 'state': 'SNOOZED', 'badge': '⏳ Adiar'},
    'snooze': {'name': 'Adiar (24h)', 'reward': 0.0, 'state': 'SNOOZED', 'badge': '⏳ Adiar'},
    'irrelevante': {'name': 'Não Relevante', 'reward': -1.0, 'state': 'DISMISSED', 'badge': '❌ Não Relevante'},
    'dismiss': {'name': 'Não Relevante', 'reward': -1.0, 'state': 'DISMISSED', 'badge': '❌ Não Relevante'},
    'desatualizado': {'name': 'Informação Desatualizada', 'reward': -0.5, 'state': 'STALE', 'badge': '🔄 Desatualizado'},
    'stale': {'name': 'Informação Desatualizada', 'reward': -0.5, 'state': 'STALE', 'badge': '🔄 Desatualizado'}
}

def ensure_storage():
    os.makedirs(LEARNING_DIR, exist_ok=True)
    if not os.path.exists(FEEDBACK_FILE):
        with open(FEEDBACK_FILE, 'w', encoding='utf-8') as f:
            pass

def resolve_target_id_by_index(target_type: str, index: int):
    """Converte índice ordinal (ex: dica 1, dica 2) no ID canônico correspondente."""
    if target_type == 'advisory':
        try:
            import olympus_advisory
            res = olympus_advisory.run_advisory()
            advisories = res.get('advisories', [])
            if 1 <= index <= len(advisories):
                return advisories[index - 1]['id']
        except Exception:
            pass
    return f"{target_type.upper()}-IDX-{index}"

def parse_natural_command(text: str):
    """
    Interpreta comandos expressos em linguagem natural no chat.
    Exemplos:
    - 'dica 1 resolvida'
    - 'dica 2 adiar'
    - 'dica 1 foi util'
    - 'hipotese 1 fato'
    - 'hipotese 2 descartar'
    """
    text_clean = text.lower().strip()
    
    # 1. Reconhecimento de Dicas do Olimpo
    m_dica = re.search(r'(?:dica|conselho|advisory)\s*#?(\d+)\s*(resolvid[ao]|ok|feita|util|útil|adiar|ignorar|irrelevante|desatualizad[ao]|stale)?', text_clean)
    if m_dica:
        idx = int(m_dica.group(1))
        act_raw = (m_dica.group(2) or 'resolvido').replace('útil', 'util').replace('resolvida', 'resolvido').replace('desatualizada', 'desatualizado')
        action = 'resolvido'
        if act_raw in ['util', 'útil']:
            action = 'util'
        elif act_raw in ['adiar']:
            action = 'adiar'
        elif act_raw in ['irrelevante', 'ignorar']:
            action = 'irrelevante'
        elif act_raw in ['desatualizado', 'stale']:
            action = 'desatualizado'
        
        target_id = resolve_target_id_by_index('advisory', idx)
        return {
            'target_type': 'advisory',
            'target_id': target_id,
            'action': action,
            'ordinal': idx,
            'source': 'NATURAL_LANGUAGE'
        }

    # 2. Reconhecimento do Modo Zeus Curioso
    m_cur = re.search(r'(?:hipotese|hipótese|curioso|vetor)\s*#?(\d+)\s*(fato|validada|descartada|util|útil|relevante)?', text_clean)
    if m_cur:
        idx = int(m_cur.group(1))
        act_raw = (m_cur.group(2) or 'util').replace('útil', 'util')
        action = 'util'
        if 'descart' in act_raw:
            action = 'irrelevante'
        elif 'fato' in act_raw or 'valida' in act_raw:
            action = 'resolvido'
        
        return {
            'target_type': 'curioso',
            'target_id': f"CUR-VETOR-{idx}",
            'action': action,
            'ordinal': idx,
            'source': 'NATURAL_LANGUAGE'
        }

    return None

def record_feedback(target_type: str, target_id: str, action: str, note: str = "", user: str = "marcelo", source: str = "CLI"):
    ensure_storage()
    act_key = action.lower().strip()
    action_info = ACTION_MAP.get(act_key, ACTION_MAP['util'])

    now_dt = datetime.now()
    now_iso = now_dt.isoformat()
    snooze_until = (now_dt + timedelta(hours=24)).isoformat() if action_info['state'] == 'SNOOZED' else None

    entry = {
        'id': f"FBK-{int(now_dt.timestamp()*1000)}",
        'timestamp': now_iso,
        'user': user,
        'source': source,
        'target_type': target_type,
        'target_id': target_id,
        'action': act_key,
        'action_name': action_info['name'],
        'state': action_info['state'],
        'reward': action_info['reward'],
        'snooze_until': snooze_until,
        'note': note.strip()
    }

    with open(FEEDBACK_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(entry, ensure_ascii=False) + '\n')

    return entry

def main():
    parser = argparse.ArgumentParser(description="Antigravity OS Universal Feedback Recorder")
    parser.add_argument("--target", choices=["advisory", "curioso", "incident", "alert"], default="advisory")
    parser.add_argument("--id", help="Canonical ID of the target (e.g. ADV-OP-MERGE-06H)")
    parser.add_argument("--action", choices=list(ACTION_MAP.keys()), default="util")
    parser.add_argument("--note", default="", help="Optional context or explanation")
    parser.add_argument("--user", default="marcelo", help="User providing the feedback")
    parser.add_argument("--quick", help="Natural language quick command (e.g. 'dica 1 resolvida')")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")
    args = parser.parse_args()

    if args.quick:
        parsed = parse_natural_command(args.quick)
        if not parsed:
            print(f"❌ Não foi possível interpretar o comando natural: '{args.quick}'")
            sys.exit(1)
        entry = record_feedback(
            target_type=parsed['target_type'],
            target_id=parsed['target_id'],
            action=parsed['action'],
            note=f"Comando natural: '{args.quick}'",
            user=args.user,
            source=parsed['source']
        )
    else:
        if not args.id:
            print("❌ O parâmetro --id é obrigatório quando --quick não for fornecido.")
            sys.exit(1)
        entry = record_feedback(
            target_type=args.target,
            target_id=args.id,
            action=args.action,
            note=args.note,
            user=args.user,
            source="CLI"
        )

    if args.json:
        print(json.dumps(entry, indent=2, ensure_ascii=False))
    else:
        badge = ACTION_MAP.get(entry['action'], {}).get('badge', entry['action'])
        print(f"✅ Feedback registrado com sucesso: {badge} para '{entry['target_id']}' [{entry['target_type']}]")

if __name__ == '__main__':
    main()

