#!/usr/bin/env python3
"""
build_ml_dataset.py - Compilador Unificado de Datasets SRE para Machine Learning (SFT & DPO)
Antigravity OS - SRE Cognitive Learning Engine

Compila dados de:
1. Padrões arquiteturais e casos em YAML (.agent/knowledge/)
2. Incidentes e decisões operacionais (.agent/data/learning/experiences.jsonl)
3. Notas de aprendizado cognitivo (.agent/data/learning/interaction_learnings.jsonl)

Gera:
- ml_training_dataset.csv (Auditoria e visualização humana)
- ml_training_dataset.jsonl (Supervised Fine-Tuning - SFT no padrão chat completion)
- dpo_preference_dataset.jsonl (Direct Preference Optimization - DPO no padrão prompt, chosen, rejected)
- sre_alignment_pairs.jsonl (Armazenamento perene em .agent/data/learning/datasets/)
"""

import os
import sys
import yaml
import csv
import json

# Setup de diretórios dinâmicos
WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
KNOWLEDGE_DIR = os.path.join(WORKSPACE, ".agent", "knowledge")
DATASET_DIR = os.path.join(KNOWLEDGE_DIR, "dataset")
LEARNING_DIR = os.path.join(WORKSPACE, ".agent", "data", "learning")
LEARNING_FILE = os.path.join(LEARNING_DIR, "interaction_learnings.jsonl")
EXPERIENCES_FILE = os.path.join(LEARNING_DIR, "experiences.jsonl")
STORE_DATASETS_DIR = os.path.join(LEARNING_DIR, "datasets")
ALIGNMENT_FILE = os.path.join(STORE_DATASETS_DIR, "sre_alignment_pairs.jsonl")

OUTPUT_CSV = os.path.join(DATASET_DIR, "ml_training_dataset.csv")
OUTPUT_JSONL = os.path.join(DATASET_DIR, "ml_training_dataset.jsonl")
OUTPUT_DPO_JSONL = os.path.join(DATASET_DIR, "dpo_preference_dataset.jsonl")

# Import do gerador de DPO do módulo irmão
sys.path.insert(0, os.path.dirname(__file__))
try:
    from record_interaction_learning import generate_dpo_pair
except ImportError:
    def generate_dpo_pair(topic, what_i_learned, human_corrections, hypotheses_vs_facts, persistence_done):
        return {
            "timestamp": "",
            "topic": topic,
            "system": "Você é um Engenheiro SRE Especialista do Antigravity OS.",
            "prompt": f"Contexto SRE: {topic}. Cenário: {hypotheses_vs_facts}. Feedback: {human_corrections}",
            "instruction": f"Diagnosticar e resolver: {topic}",
            "human_feedback": human_corrections,
            "chosen": f"{what_i_learned} | Evidência: {hypotheses_vs_facts}",
            "rejected": f"Hipótese preliminar descartada sem telemetria",
            "grounding": persistence_done,
            "format": "dpo_preference_pair"
        }

def extract_text(value):
    if not value:
        return ""
    if isinstance(value, str):
        return value.replace('\n', ' ').strip()
    if isinstance(value, list):
        return " | ".join(str(v).replace('\n', ' ').strip() for v in value)
    if isinstance(value, dict):
        return " | ".join(f"{k}: {v}".replace('\n', ' ').strip() for k, v in value.items() if v)
    return str(value)

def process_yaml_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
            
        if not data or not isinstance(data, dict):
            return None
            
        root = data
        doc_type = "unknown"
        
        if 'pattern' in data:
            root = data['pattern']
            doc_type = "pattern"
        elif 'case' in data:
            root = data['case']
            doc_type = "case"
            
        symptoms = extract_text(root.get('symptoms') or root.get('symptom'))
        mitigation = extract_text(root.get('mitigation') or root.get('mitigations'))
        trigger = extract_text(root.get('trigger'))
        root_cause = extract_text(root.get('root_cause'))
        
        if not symptoms and not mitigation:
            return None
            
        return {
            'file': os.path.basename(filepath),
            'type': doc_type,
            'trigger': trigger,
            'symptoms': symptoms,
            'root_cause': root_cause,
            'mitigation': mitigation
        }
    except Exception as e:
        print(f"Erro ao processar {filepath}: {e}")
        return None

def process_experiences():
    rows = []
    if not os.path.isfile(EXPERIENCES_FILE):
        return rows
        
    try:
        with open(EXPERIENCES_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    rows.append({
                        'file': 'experiences.jsonl',
                        'type': 'incident_experience',
                        'trigger': data.get('incident_id', 'Incidente Operacional'),
                        'symptoms': data.get('pattern_discovered', ''),
                        'root_cause': data.get('reasoning', ''),
                        'mitigation': data.get('decision', '')
                    })
                except json.JSONDecodeError:
                    continue
    except Exception as e:
        print(f"Erro ao ler {EXPERIENCES_FILE}: {e}")
    return rows

def process_interaction_learnings():
    csv_rows = []
    sft_rows = []
    dpo_rows = []
    
    if not os.path.isfile(LEARNING_FILE):
        return csv_rows, sft_rows, dpo_rows
        
    try:
        with open(LEARNING_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                except json.JSONDecodeError:
                    continue
                    
                topic = data.get('topic', 'Operação SRE Geral')
                what_learned = data.get('what_i_learned', '')
                corrections = data.get('human_corrections', 'Nenhuma intervenção necessária')
                hypotheses_facts = data.get('hypotheses_vs_facts', '')
                persistence = data.get('persistence_done', '')
                
                # 1. Linha CSV
                csv_rows.append({
                    'file': 'interaction_learnings.jsonl',
                    'type': 'interaction_learning',
                    'trigger': topic,
                    'symptoms': hypotheses_facts,
                    'root_cause': corrections,
                    'mitigation': what_learned
                })
                
                # 2. Amostra SFT (Chat Completion)
                user_msg = (
                    f"Cenário Operacional: {topic}\n"
                    f"Hipóteses & Telemetria em Investigação: {hypotheses_facts}\n"
                    f"Diretriz / Feedback do SRE Humano: {corrections}"
                )
                assistant_msg = (
                    f"Diagnóstico SRE & Resolução Factual:\n"
                    f"{what_learned}\n\n"
                    f"Persistência & Runbook: {persistence}"
                )
                sft_rows.append({
                    "messages": [
                        {
                            "role": "system", 
                            "content": "Você é um Engenheiro SRE Especialista do Antigravity OS. Conduza diagnósticos baseados estritamente em telemetria empírica e adote comunicação colaborativa com stakeholders."
                        },
                        {"role": "user", "content": user_msg},
                        {"role": "assistant", "content": assistant_msg}
                    ]
                })
                
                # 3. Par DPO (Direct Preference Optimization)
                dpo_pair = generate_dpo_pair(
                    topic=topic,
                    what_i_learned=what_learned,
                    human_corrections=corrections,
                    hypotheses_vs_facts=hypotheses_facts,
                    persistence_done=persistence
                )
                dpo_rows.append(dpo_pair)
                
    except Exception as e:
        print(f"Erro ao processar {LEARNING_FILE}: {e}")
        
    return csv_rows, sft_rows, dpo_rows

def main():
    os.makedirs(DATASET_DIR, exist_ok=True)
    os.makedirs(STORE_DATASETS_DIR, exist_ok=True)
    
    dataset = []
    
    # 1. Ingestão de padrões YAML
    yaml_count = 0
    for root, dirs, files in os.walk(KNOWLEDGE_DIR):
        if "dataset" in root:
            continue
        for file in files:
            if file.endswith(('.yaml', '.yml')):
                filepath = os.path.join(root, file)
                row = process_yaml_file(filepath)
                if row:
                    dataset.append(row)
                    yaml_count += 1
                    
    # 2. Ingestão de incidentes (experiences.jsonl)
    exp_rows = process_experiences()
    dataset.extend(exp_rows)
    exp_count = len(exp_rows)
    
    # 3. Ingestão das Notas de Aprendizado (interaction_learnings.jsonl)
    learn_csv, learn_sft, learn_dpo = process_interaction_learnings()
    dataset.extend(learn_csv)
    learn_count = len(learn_csv)
    
    print(f"📊 Amostras consolidadas para dataset:")
    print(f"   - Padrões YAML de Conhecimento: {yaml_count}")
    print(f"   - Experiências de Incidentes: {exp_count}")
    print(f"   - Notas de Aprendizado Interativo: {learn_count}")
    print(f"   - Total Tabular (CSV): {len(dataset)}")
    print(f"   - Total Pares DPO Alinhados: {len(learn_dpo)}")

    # 4. Salvar CSV
    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['file', 'type', 'trigger', 'symptoms', 'root_cause', 'mitigation']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in dataset:
            writer.writerow(row)
            
    # 5. Salvar JSONL (SFT: Padrões + Experiências + Aprendizados)
    sft_total = 0
    with open(OUTPUT_JSONL, 'w', encoding='utf-8') as jsonlfile:
        # A partir do dataset tabular (YAML + Experiences)
        for row in dataset:
            if row['type'] == 'interaction_learning':
                continue # Inseridos com formatação rica via learn_sft
            prompt = f"TRIGGER: {row['trigger']} \nSYMPTOMS: {row['symptoms']} \nROOT CAUSE: {row['root_cause']}"
            completion = f"MITIGATION: {row['mitigation']}"
            
            jsonl_row = {
                "messages": [
                    {"role": "system", "content": "You are a senior SRE AI assistant. Diagnose the problem and provide a mitigation based on the symptoms."},
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": completion}
                ]
            }
            jsonlfile.write(json.dumps(jsonl_row, ensure_ascii=False) + '\n')
            sft_total += 1
            
        # Adicionar os SFT ricos de interações
        for sft_row in learn_sft:
            jsonlfile.write(json.dumps(sft_row, ensure_ascii=False) + '\n')
            sft_total += 1

    # 6. Salvar DPO (dpo_preference_dataset.jsonl e sre_alignment_pairs.jsonl)
    with open(OUTPUT_DPO_JSONL, 'w', encoding='utf-8') as dpofile:
        for dpo_row in learn_dpo:
            dpofile.write(json.dumps(dpo_row, ensure_ascii=False) + '\n')
            
    # Sincronização perene do store de alinhamento
    with open(ALIGNMENT_FILE, 'w', encoding='utf-8') as alignfile:
        for dpo_row in learn_dpo:
            alignfile.write(json.dumps(dpo_row, ensure_ascii=False) + '\n')

    print(f"✅ Dataset CSV gerado: {os.path.relpath(OUTPUT_CSV, WORKSPACE)} ({len(dataset)} registros)")
    print(f"✅ Dataset SFT JSONL gerado: {os.path.relpath(OUTPUT_JSONL, WORKSPACE)} ({sft_total} conversas)")
    print(f"🤖 Dataset DPO JSONL gerado: {os.path.relpath(OUTPUT_DPO_JSONL, WORKSPACE)} ({len(learn_dpo)} pares de preferência)")
    print(f"💾 Alignment Store sincronizado: {os.path.relpath(ALIGNMENT_FILE, WORKSPACE)}")

if __name__ == "__main__":
    main()
