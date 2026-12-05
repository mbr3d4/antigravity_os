#!/usr/bin/env python3
"""
record_interaction_learning.py - Gravador Automático de Notas de Aprendizado & ML Dataset Generator
Antigravity OS - SRE Cognitive Learning Engine

Persiste fisicamente no disco (.agent/data/learning/interaction_learnings.jsonl)
cada Nota de Aprendizado emitida pelo Orquestrador Zeus ou especialistas SRE,
e gera automaticamente pares alinhados para Machine Learning (DPO / SFT) em:
.agent/data/learning/datasets/sre_alignment_pairs.jsonl
"""
import os
import sys
import json
from datetime import datetime

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LEARNING_FILE = os.path.join(WORKSPACE, '.agent', 'data', 'learning', 'interaction_learnings.jsonl')
DATASET_DIR = os.path.join(WORKSPACE, '.agent', 'data', 'learning', 'datasets')
ALIGNMENT_FILE = os.path.join(DATASET_DIR, 'sre_alignment_pairs.jsonl')

import re

def extract_hypotheses_and_facts(text):
    if not text:
        return "Hipótese preliminar não confirmada", "Fato auditado por telemetria"
        
    pattern = re.compile(
        r'(?:hip[oó]tese(?:s|\s+inicial)?[:\s]+)(.*?)(?:fato(?:s|\s+provado|\s+comprovado)?[:\s]+)(.*)', 
        re.IGNORECASE | re.DOTALL
    )
    match = pattern.search(text)
    if match:
        rejected = match.group(1).strip()
        rejected = re.sub(r'[\.\;\s]+$', '', rejected)
        fact = match.group(2).strip()
        return rejected, fact
    
    # Verifica padrão explícito com \bvs\b
    vs_parts = re.split(r'\s+vs\.?\s+', text, flags=re.IGNORECASE, maxsplit=1)
    if len(vs_parts) == 2:
        rejected = re.sub(r'^(?:hip[oó]tese(?:s|\s+inicial)?[:\s]*)', '', vs_parts[0], flags=re.IGNORECASE).strip()
        fact = re.sub(r'^(?:fato(?:s|\s+provado|\s+comprovado)?[:\s]*)', '', vs_parts[1], flags=re.IGNORECASE).strip()
        return rejected or "Suposição preliminar não confirmada", fact or text
        
    return "Suposição preliminar ou viés de túnel pré-telemetria", text

def generate_dpo_pair(topic, what_i_learned, human_corrections, hypotheses_vs_facts, persistence_done):
    rejected_hyp, confirmed_fact = extract_hypotheses_and_facts(hypotheses_vs_facts)
    
    prompt = (
        f"Contexto Operacional SRE: {topic or 'Operação SRE Geral'}.\n"
        f"Cenário / Hipóteses em discussão: {hypotheses_vs_facts}\n"
        f"Diretrizes e correções do operador humano: {human_corrections}"
    )
    
    chosen = (
        f"Diagnóstico e Resolução Técnica Validada:\n"
        f"- Aprendizado Factual: {what_i_learned}\n"
        f"- Fato Comprovado: {confirmed_fact}\n"
        f"- Rastreabilidade e Persistência: {persistence_done}"
    )
    
    rejected = (
        f"Diagnóstico Incorreto ou Prematuro:\n"
        f"- Suposição Inválida: {rejected_hyp}\n"
        f"- Falha: Conclusão sem evidência física de telemetria ou contrária à correção humana ({human_corrections})."
    )

    return {
        "timestamp": datetime.now().isoformat(),
        "topic": topic or "Operação SRE Geral",
        "system": "Você é um Engenheiro SRE Especialista do Antigravity OS. Responda com base estrita em telemetria empírica e adote comunicação colaborativa com stakeholders.",
        "prompt": prompt,
        "instruction": f"Diagnosticar e propor resolução técnica fundamentada para: {topic or 'Operação SRE Geral'}.",
        "human_feedback": human_corrections,
        "chosen": chosen,
        "rejected": rejected,
        "grounding": persistence_done,
        "format": "dpo_preference_pair"
    }

def record_learning(what_i_learned, human_corrections, hypotheses_vs_facts, persistence_done, topic=None):
    os.makedirs(os.path.dirname(LEARNING_FILE), exist_ok=True)
    os.makedirs(DATASET_DIR, exist_ok=True)
    
    timestamp = datetime.now().isoformat()
    entry = {
        "timestamp": timestamp,
        "topic": topic or "Operação SRE Geral",
        "what_i_learned": what_i_learned,
        "human_corrections": human_corrections,
        "hypotheses_vs_facts": hypotheses_vs_facts,
        "persistence_done": persistence_done
    }
    
    # 1. Persistência na memória operacional humana
    with open(LEARNING_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(entry, ensure_ascii=False) + '\n')

    # 2. Persistência no dataset de Machine Learning (DPO/SFT Alignment)
    dpo_pair = generate_dpo_pair(topic, what_i_learned, human_corrections, hypotheses_vs_facts, persistence_done)
    with open(ALIGNMENT_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(dpo_pair, ensure_ascii=False) + '\n')
        
    return entry, dpo_pair

def parse_markdown_note(text):
    """Extrai os campos estruturados de um bloco markdown de Nota de Aprendizado."""
    patterns = {
        'what_i_learned': r'-\s*\*\*O que Aprendi:\*\*\s*(.+?)(?=\n-\s*\*\*|\n###|\Z)',
        'human_corrections': r'-\s*\*\*Correções Aplicadas pelo Humano:\*\*\s*(.+?)(?=\n-\s*\*\*|\n###|\Z)',
        'hypotheses_vs_facts': r'-\s*\*\*Hipóteses vs Fatos:\*\*\s*(.+?)(?=\n-\s*\*\*|\n###|\Z)',
        'persistence_done': r'-\s*\*\*Persistência Realizada:\*\*\s*(.+?)(?=\n-\s*\*\*|\n###|\Z)',
    }
    result = {}
    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        result[key] = match.group(1).strip() if match else ""
        
    topic_match = re.search(r'#+\s*(?:🧠\s*)?NOTA DE APRENDIZADO DA INTERAÇÃO\s*(?:[-–:]\s*(.+))?', text, re.IGNORECASE)
    result['topic'] = topic_match.group(1).strip() if topic_match and topic_match.group(1) else "Operação SRE Geral"
    return result

def main():
    if len(sys.argv) == 2 and sys.argv[1].startswith("--parse"):
        print("Uso: python record_interaction_learning.py --parse-file <caminho> OU python record_interaction_learning.py <what_i_learned> <human_corrections> <hypotheses_vs_facts> <persistence_done> [topic]")
        sys.exit(1)
        
    if len(sys.argv) >= 3 and sys.argv[1] == "--json":
        payload = json.loads(sys.argv[2])
        entry, dpo = record_learning(
            what_i_learned=payload.get('what_i_learned', 'Não especificado'),
            human_corrections=payload.get('human_corrections', 'Nenhuma'),
            hypotheses_vs_facts=payload.get('hypotheses_vs_facts', 'Não especificado'),
            persistence_done=payload.get('persistence_done', 'Não especificado'),
            topic=payload.get('topic')
        )
        print(f"✅ Aprendizado registrado silenciosamente: [{entry.get('topic')}]")
        return

    if len(sys.argv) >= 3 and sys.argv[1] == "--parse-file":
        filepath = sys.argv[2]
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        parsed = parse_markdown_note(content)
        entry, dpo = record_learning(
            what_i_learned=parsed.get('what_i_learned', 'Não especificado'),
            human_corrections=parsed.get('human_corrections', 'Nenhuma'),
            hypotheses_vs_facts=parsed.get('hypotheses_vs_facts', 'Não especificado'),
            persistence_done=parsed.get('persistence_done', 'Não especificado'),
            topic=parsed.get('topic')
        )
        print(f"✅ Aprendizado extraído e registrado em {os.path.relpath(LEARNING_FILE, WORKSPACE)}")
        print(f"🤖 Par DPO gerado em {os.path.relpath(ALIGNMENT_FILE, WORKSPACE)}")
        return

    if len(sys.argv) < 5:
        print("Uso: python record_interaction_learning.py <what_i_learned> <human_corrections> <hypotheses_vs_facts> <persistence_done> [topic]")
        sys.exit(1)
        
    entry, dpo = record_learning(
        what_i_learned=sys.argv[1],
        human_corrections=sys.argv[2],
        hypotheses_vs_facts=sys.argv[3],
        persistence_done=sys.argv[4],
        topic=sys.argv[5] if len(sys.argv) > 5 else None
    )
    print(f"✅ Aprendizado registrado em {os.path.relpath(LEARNING_FILE, WORKSPACE)}")
    print(f"🤖 Par de treino DPO/SFT gerado em {os.path.relpath(ALIGNMENT_FILE, WORKSPACE)}")

if __name__ == '__main__':
    main()
