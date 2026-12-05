#!/usr/bin/env python3
"""
continuous_learning_hook.py - Antigravity OS Continuous Learning Hook
Middleware do Ciclo de Vida Cognitivo (POST_RESPONSE & INTERACTION LEARNING)

Função:
1. Intercepta blocos de "NOTA DE APRENDIZADO DA INTERAÇÃO" emitidos pelo Orquestrador Zeus ou especialistas.
2. Faz o parsing determinístico de aprendizado, feedback humano, hipóteses vs fatos e persistência.
3. Alimenta a base de conhecimento operacional (.agent/data/learning/interaction_learnings.jsonl).
4. Dispara a síntese automática dos datasets de Machine Learning (SFT e DPO) via build_ml_dataset.py.
5. Permite execução standalone (--sync, --record, --status, --parse-file).
"""

import os
import sys
import json
import argparse
import subprocess

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SCRIPTS_DIR = os.path.join(WORKSPACE, '.agent', 'scripts')
LEARNING_FILE = os.path.join(WORKSPACE, '.agent', 'data', 'learning', 'interaction_learnings.jsonl')
ALIGNMENT_FILE = os.path.join(WORKSPACE, '.agent', 'data', 'learning', 'datasets', 'sre_alignment_pairs.jsonl')
DPO_DATASET_FILE = os.path.join(WORKSPACE, '.agent', 'knowledge', 'dataset', 'dpo_preference_dataset.jsonl')
SFT_DATASET_FILE = os.path.join(WORKSPACE, '.agent', 'knowledge', 'dataset', 'ml_training_dataset.jsonl')

sys.path.insert(0, SCRIPTS_DIR)
try:
    from record_interaction_learning import record_learning, parse_markdown_note
except ImportError:
    record_learning = None
    parse_markdown_note = None

def run_ml_build():
    """Executa a compilação unificada do dataset de Machine Learning."""
    build_script = os.path.join(SCRIPTS_DIR, 'build_ml_dataset.py')
    if os.path.isfile(build_script):
        res = subprocess.run([sys.executable, build_script], capture_output=True, text=True)
        return res.returncode == 0, res.stdout, res.stderr
    return False, "", "build_ml_dataset.py não encontrado"

def hook_process_learning(what_i_learned, human_corrections, hypotheses_vs_facts, persistence_done, topic=None):
    """
    Ponto de entrada programático do Hook para registrar aprendizado
    e sincronizar automaticamente os datasets de treino.
    """
    if not record_learning:
        return {"status": "error", "message": "record_interaction_learning indisponível"}
        
    entry, dpo_pair = record_learning(
        what_i_learned=what_i_learned,
        human_corrections=human_corrections,
        hypotheses_vs_facts=hypotheses_vs_facts,
        persistence_done=persistence_done,
        topic=topic
    )
    
    success, stdout, stderr = run_ml_build()
    return {
        "status": "success" if success else "partial_success",
        "entry": entry,
        "dpo_pair": dpo_pair,
        "build_stdout": stdout,
        "build_stderr": stderr
    }

def hook_process_markdown_text(markdown_text):
    """Extrai campos da nota de aprendizado no markdown e processa o ciclo de aprendizado contínuo."""
    if not parse_markdown_note:
        return {"status": "error", "message": "parse_markdown_note indisponível"}
        
    parsed = parse_markdown_note(markdown_text)
    if not parsed.get('what_i_learned') and not parsed.get('hypotheses_vs_facts'):
        return {"status": "skipped", "message": "Nenhum bloco válido de Nota de Aprendizado encontrado"}
        
    return hook_process_learning(
        what_i_learned=parsed.get('what_i_learned', 'Não especificado'),
        human_corrections=parsed.get('human_corrections', 'Nenhuma intervenção necessária'),
        hypotheses_vs_facts=parsed.get('hypotheses_vs_facts', 'Auditado por telemetria'),
        persistence_done=parsed.get('persistence_done', 'Persistência padrão em disco'),
        topic=parsed.get('topic', 'Operação SRE Geral')
    )

def post_response_hook(response_text):
    """
    Middleware de ciclo de vida POST_RESPONSE.
    Inspeciona o texto da resposta procurando por '### 🧠 NOTA DE APRENDIZADO DA INTERAÇÃO'.
    Se presente, grava o aprendizado e atualiza os datasets sem intervenção manual.
    """
    if "NOTA DE APRENDIZADO DA INTERAÇÃO" in response_text:
        return hook_process_markdown_text(response_text)
    return {"status": "noop", "message": "Sem nota de aprendizado na resposta"}

def get_learning_status():
    """Retorna estatísticas operacionais do ecossistema de aprendizado contínuo."""
    def count_lines(path):
        if not os.path.isfile(path):
            return 0
        with open(path, 'r', encoding='utf-8') as f:
            return sum(1 for line in f if line.strip())
            
    learn_count = count_lines(LEARNING_FILE)
    align_count = count_lines(ALIGNMENT_FILE)
    dpo_count = count_lines(DPO_DATASET_FILE)
    sft_count = count_lines(SFT_DATASET_FILE)
    
    return {
        "interaction_learnings": learn_count,
        "alignment_pairs": align_count,
        "dpo_dataset_samples": dpo_count,
        "sft_dataset_samples": sft_count,
        "status": "HEALTHY" if learn_count > 0 and dpo_count > 0 else "INITIALIZING"
    }

def main():
    parser = argparse.ArgumentParser(description="Antigravity OS Continuous Learning Hook")
    parser.add_argument("--sync", action="store_true", help="Sincroniza e regenera todos os datasets de ML")
    parser.add_argument("--status", action="store_true", help="Exibe o status e métricas do ecossistema de aprendizado")
    parser.add_argument("--parse-file", type=str, help="Processa um arquivo markdown contendo nota de aprendizado")
    parser.add_argument("--record", nargs="+", help="Grava aprendizado: <learned> <corrections> <hyp_facts> <persistence> [topic]")
    
    args = parser.parse_args()
    
    if args.status:
        status = get_learning_status()
        print("🧠 ANTIGRAVITY OS - CONTINUOUS LEARNING STATUS")
        print("---------------------------------------------")
        print(f"• Notas de Aprendizado Registradas: {status['interaction_learnings']}")
        print(f"• Pares no Alignment Store:        {status['alignment_pairs']}")
        print(f"• Amostras no Dataset DPO:         {status['dpo_dataset_samples']}")
        print(f"• Amostras no Dataset SFT:         {status['sft_dataset_samples']}")
        print(f"• Estado do Pipeline:              [ 🟢 {status['status']} ]")
        return

    if args.parse_file:
        if not os.path.isfile(args.parse_file):
            print(f"❌ Arquivo não encontrado: {args.parse_file}")
            sys.exit(1)
        with open(args.parse_file, 'r', encoding='utf-8') as f:
            content = f.read()
        res = hook_process_markdown_text(content)
        print(f"Status do Hook: {res.get('status')} - {res.get('message', 'Processado')}")
        return

    if args.record:
        if len(args.record) < 4:
            print("❌ Argumentos insuficientes para --record. Esperado: <learned> <corrections> <hyp_facts> <persistence> [topic]")
            sys.exit(1)
        res = hook_process_learning(
            what_i_learned=args.record[0],
            human_corrections=args.record[1],
            hypotheses_vs_facts=args.record[2],
            persistence_done=args.record[3],
            topic=args.record[4] if len(args.record) > 4 else None
        )
        print(f"Status: {res.get('status')}")
        return

    # Ação padrão: --sync
    print("🔄 Disparando sincronização do Continuous Learning Pipeline...")
    ok, stdout, stderr = run_ml_build()
    if ok:
        print(stdout.strip())
        print("✅ Pipeline de aprendizado contínuo sincronizado com sucesso!")
    else:
        print(f"❌ Falha na execução da sincronização:\n{stderr}")
        sys.exit(1)

if __name__ == '__main__':
    main()
