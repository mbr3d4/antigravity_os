#!/usr/bin/env python3
"""
k8s_output_compressor.py - Compressor e Filtro Anti-Ruído de Saídas do Kubernetes
Antigravity OS — SRE Low-Token Optimization Suite (KRN-STD-006)

Filtra 80% a 95% do volume textual bruto gerado por 'kubectl get pods', 'kubectl describe'
ou 'kubectl get events', eliminando workloads saudáveis e retendo exclusivamente anomalias,
restarts elevados, CrashLoopBackOff, OOMKilled e eventos de Warning.
Pode ser usado via pipe: kubectl get pods -A | python3 k8s_output_compressor.py
Ou via arquivo: python3 k8s_output_compressor.py --file dump.txt
"""

import os
import sys
import re
from typing import Dict, List, Optional, Any, Tuple


class K8sOutputCompressor:
    """Filtra ruído e extrai anomalias de saídas de terminal do Kubernetes."""

    def compress(self, text: str, compact: bool = False) -> str:
        if not text or not text.strip():
            return "Nenhum dado fornecido para compressão."

        lines = text.strip().splitlines()
        first_line = lines[0].strip().upper()

        # Detecção de formato
        if "NAME" in first_line and ("READY" in first_line or "STATUS" in first_line):
            return self._compress_get_pods(lines, compact=compact)
        elif "EVENTS:" in text or "TYPE" in first_line and "REASON" in first_line:
            return self._compress_events(lines, compact=compact)
        else:
            return self._compress_generic_logs(lines, compact=compact)

    def _compress_get_pods(self, lines: List[str], compact: bool = False) -> str:
        header_line = lines[0]
        data_lines = lines[1:]

        total_pods = len(data_lines)
        anomalies = []
        healthy_count = 0

        # Identifica colunas
        is_all_namespaces = "NAMESPACE" in header_line.upper()

        for line in data_lines:
            line_str = line.strip()
            if not line_str:
                continue

            parts = re.split(r'\s{2,}|\t', line_str)
            if len(parts) < 4:
                parts = line_str.split()

            if len(parts) < 4:
                continue

            ns = parts[0] if is_all_namespaces else "default"
            idx_shift = 1 if is_all_namespaces else 0

            name = parts[idx_shift] if len(parts) > idx_shift else "unknown"
            ready = parts[idx_shift + 1] if len(parts) > idx_shift + 1 else "1/1"
            status = parts[idx_shift + 2] if len(parts) > idx_shift + 2 else "Unknown"
            restarts_raw = parts[idx_shift + 3] if len(parts) > idx_shift + 3 else "0"

            # Parse de restarts
            restarts_match = re.search(r'([0-9]+)', restarts_raw)
            restarts = int(restarts_match.group(1)) if restarts_match else 0

            # Verifica prontidão
            is_ready = True
            ready_match = re.match(r'([0-9]+)/([0-9]+)', ready)
            if ready_match:
                current_ready = int(ready_match.group(1))
                desired_ready = int(ready_match.group(2))
                if current_ready < desired_ready and status.lower() not in ("completed", "succeeded"):
                    is_ready = False

            # Critério de saúde: Running + 100% Ready + 0 restarts
            is_healthy = (status.lower() in ("running", "completed", "succeeded") and is_ready and restarts == 0)

            if is_healthy:
                healthy_count += 1
            else:
                anomalies.append({
                    "namespace": ns,
                    "name": name,
                    "ready": ready,
                    "status": status,
                    "restarts": restarts_raw,
                    "raw_line": line_str
                })

        reduction_pct = 0.0
        if total_pods > 0:
            reduction_pct = round(((healthy_count) / total_pods) * 100, 1)

        out_lines = [
            f"📦 K8S POD COMPRESSOR — RESUMO DE ANOMALIAS",
            f"• Total Analisado: {total_pods} pods | Saudáveis ignorados: {healthy_count} ({reduction_pct}% redução)",
            f"• Anomalias Isoladas: {len(anomalies)}",
            ""
        ]

        if not anomalies:
            out_lines.append("✅ 100% dos pods estão saudáveis (Running, Ready e 0 restarts).")
            return "\n".join(out_lines)

        # Cabeçalho da tabela reduzida
        out_lines.append(f"{'NAMESPACE':<32} {'POD':<45} {'READY':<8} {'STATUS':<20} {'RESTARTS':<10}")
        out_lines.append("-" * 118)

        for a in anomalies:
            out_lines.append(
                f"{a['namespace'][:30]:<32} {a['name'][:43]:<45} {a['ready']:<8} {a['status']:<20} {a['restarts']:<10}"
            )

        return "\n".join(out_lines)

    def _compress_events(self, lines: List[str], compact: bool = False) -> str:
        warning_events = []
        normal_count = 0

        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue
            if re.search(r'\b(warning|failed|backoff|unhealthy|oomkilled|evicted|killing|error)\b', line_str, re.IGNORECASE):
                warning_events.append(line_str)
            else:
                normal_count += 1

        out = [
            f"⚠️ K8S EVENTS COMPRESSOR",
            f"• Eventos Normais Ignorados: {normal_count} | Avisos/Falhas Relevantes: {len(warning_events)}",
            ""
        ]
        if not warning_events:
            out.append("✅ Nenhum evento de Warning ou falha detectado.")
        else:
            out.extend(warning_events[:25])  # Limita para não estourar tokens
            if len(warning_events) > 25:
                out.append(f"... (+ {len(warning_events) - 25} eventos similares suprimidos)")

        return "\n".join(out)

    def _compress_generic_logs(self, lines: List[str], compact: bool = False) -> str:
        critical_lines = []
        ignored = 0

        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue
            if re.search(r'\b(error|fatal|exception|panic|timeout|refused|crash|oom|critical)\b', line_str, re.IGNORECASE):
                critical_lines.append(line_str)
            else:
                ignored += 1

        out = [
            f"🪵 K8S LOG COMPRESSOR",
            f"• Linhas Neutras Ignoradas: {ignored} | Linhas com Erro/Falha: {len(critical_lines)}",
            ""
        ]
        if not critical_lines:
            out.append("✅ Nenhuma assinatura explícita de erro encontrada nas linhas analisadas.")
        else:
            out.extend(critical_lines[:30])
            if len(critical_lines) > 30:
                out.append(f"... (+ {len(critical_lines) - 30} linhas de erro similares suprimidas)")

        return "\n".join(out)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Compressor Anti-Ruído de Saídas do Kubernetes")
    parser.add_argument("--file", help="Caminho para arquivo com a saída do kubectl")
    parser.add_argument("--compact", action="store_true", help="Saída ultra-concisa")
    args = parser.parse_args()

    content = ""
    if args.file and os.path.exists(args.file):
        with open(args.file, 'r', encoding='utf-8') as f:
            content = f.read()
    elif not sys.stdin.isatty():
        content = sys.stdin.read()
    else:
        print("Uso: kubectl get pods -A | python3 k8s_output_compressor.py OU python3 k8s_output_compressor.py --file dump.txt")
        sys.exit(1)

    compressor = K8sOutputCompressor()
    print(compressor.compress(content, compact=args.compact))


if __name__ == "__main__":
    main()
