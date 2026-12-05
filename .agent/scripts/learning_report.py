#!/usr/bin/env python3
"""
Gera o relatório de aprendizado operacional (Fase 5).
Extrai padrões mais e menos precisos.
"""
import os
import json
from datetime import datetime, timezone

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATTERN_FILE = os.path.join(WORKSPACE, "memory", "pattern-signatures.json")
REPORT_FILE = os.path.join(WORKSPACE, "..", "docs", "sre-analysis", "learning_report.md")

def generate_report():
    if not os.path.exists(PATTERN_FILE):
        print("❌ pattern-signatures.json não encontrado.")
        return

    with open(PATTERN_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    patterns = data.get('patterns', [])
    
    # Sort por acurácia e volume
    patterns.sort(key=lambda x: (x.get('accuracy_rate', 0), x.get('success_count', 0)), reverse=True)
    
    top_best = [p for p in patterns if p.get('accuracy_rate', 0) >= 80][:5]
    top_worst = [p for p in reversed(patterns) if p.get('accuracy_rate', 0) < 50 and (p.get('success_count',0)+p.get('failure_count',0)) > 0][:5]
    
    report = f"""# 🧠 Antigravity Learning Report
**Gerado em:** {datetime.now(timezone.utc).isoformat()}
**Total de Padrões Conhecidos:** {len(patterns)}

## 🏆 Top Padrões Confiáveis (>80% Acurácia)
| Sintomas | Causa Raiz | Sucessos | Falhas | Acurácia |
|---|---|---|---|---|
"""
    for p in top_best:
        symptoms = ", ".join(p.get('signature', []))
        acc = p.get('accuracy_rate', 0)
        succ = p.get('success_count', 0)
        fail = p.get('failure_count', 0)
        report += f"| `{symptoms}` | `{p.get('known_cause')}` | {succ} | {fail} | **{acc:.1f}%** |\n"
        
    report += "\n## ⚠️ Padrões Problemáticos (<50% Acurácia)\n"
    report += "| Sintomas | Causa Raiz | Sucessos | Falhas | Acurácia |\n"
    report += "|---|---|---|---|---|\n"
    for p in top_worst:
        symptoms = ", ".join(p.get('signature', []))
        acc = p.get('accuracy_rate', 0)
        succ = p.get('success_count', 0)
        fail = p.get('failure_count', 0)
        report += f"| `{symptoms}` | `{p.get('known_cause')}` | {succ} | {fail} | **{acc:.1f}%** |\n"
        
    if not top_worst:
        report += "| N/A | N/A | - | - | - |\n"

    report += """
## 🔄 Ciclo de Feedback
> Este relatório é gerado automaticamente baseado nos resultados reais de postmortems. Padrões com alta taxa de falha devem ter suas regras de alerta e assinaturas refatoradas.
"""

    os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)
    with open(REPORT_FILE, 'w', encoding='utf-8') as f:
        f.write(report)
        
    print(f"📊 Relatório de Aprendizado gerado: {REPORT_FILE}")

if __name__ == "__main__":
    generate_report()
