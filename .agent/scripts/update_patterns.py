#!/usr/bin/env python3
import json
import os

PATTERN_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "memory", "pattern-signatures.json"
)

def update_patterns():
    if not os.path.exists(PATTERN_FILE):
        return

    with open(PATTERN_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    for pattern in data.get('patterns', []):
        if 'success_count' not in pattern:
            # Inicializa com histórico existente
            pattern['success_count'] = len(pattern.get('historical_matches', []))
            pattern['failure_count'] = 0
            
            total = pattern['success_count'] + pattern['failure_count']
            if total > 0:
                pattern['accuracy_rate'] = (pattern['success_count'] / total) * 100
            else:
                pattern['accuracy_rate'] = 0.0

    with open(PATTERN_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        
    print("✅ pattern-signatures.json atualizado com métricas de aprendizado.")

if __name__ == "__main__":
    update_patterns()
