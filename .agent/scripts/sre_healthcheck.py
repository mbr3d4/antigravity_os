#!/usr/bin/env python3
import json
import os
import sys

DUMPS_DIR = ".agent/data/dumps"
ALERTS_DUMP = os.path.join(DUMPS_DIR, "am_dev_alerts.json")

def print_header(title):
    print(f"\n{'='*60}\n{title}\n{'='*60}")

def main():
    try:
        import urllib.request
        from urllib.error import URLError
        
        print("📡 Coletando dados do Alertmanager (localhost:9093)...")
        req = urllib.request.Request("http://localhost:9093/api/v2/alerts")
        with urllib.request.urlopen(req, timeout=5) as response:
            if response.status == 200:
                alerts = json.loads(response.read().decode())
                # Salva o dump localmente como evidência (Tier-0 SRE Protocol)
                os.makedirs(os.path.dirname(ALERTS_DUMP), exist_ok=True)
                with open(ALERTS_DUMP, "w") as f:
                    json.dump(alerts, f, indent=2)
            else:
                print(f"❌ Erro HTTP {response.status} ao acessar o Alertmanager.")
                sys.exit(1)
    except URLError as e:
        print(f"\n❌ Conexão Recusada em localhost:9093.")
        print("O script faz a chamada de rede ('curl') automaticamente, mas o túnel precisa estar aberto.")
        print("\nPara abrir o túnel, você (Humano) deve executar este comando em outro terminal:")
        print("   kubectl port-forward -n monitoring pod/alertmanager-alertmanager-0 9093:9093")
        print("\nDeixe o comando rodando e execute este script novamente.")
        print("🚨 IMPORTANTE: Lembre-se de fechar a porta (Ctrl+C) no terminal do port-forward ao concluir sua análise.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Erro inesperado ao obter dump de alertas: {e}")
        sys.exit(1)
    
    print_header("🏥 SRE ENVIRONMENT HEALTHCHECK - ALERTMANAGER (DEV)")

    channels = {}
    critical_count = 0
    warning_count = 0
    total_alerts = len(alerts)

    for a in alerts:
        labels = a.get("labels", {})
        channel = labels.get("alert_channel", "<no value>")
        severity = labels.get("lab-app_severity", "none")
        name = labels.get("alertname", "Unknown")
        
        if channel not in channels:
            channels[channel] = {'critical': 0, 'warning': 0, 'other': 0, 'alerts': []}
            
        if severity == "critical":
            channels[channel]['critical'] += 1
            critical_count += 1
        elif severity == "warning":
            channels[channel]['warning'] += 1
            warning_count += 1
        else:
            channels[channel]['other'] += 1
            
        channels[channel]['alerts'].append(name)

    print(f"📊 Total de Alertas Ativos: {total_alerts}")
    print(f"🔴 Críticos: {critical_count}")
    print(f"🟡 Warnings: {warning_count}")
    
    status = "🟩 SAUDÁVEL"
    if critical_count >= 10:
        status = "🟥 CRÍTICO (Degradação Sistêmica)"
    elif critical_count > 0 or warning_count > 30:
        status = "🟨 DEGRADADO (Atenção Necessária)"

    print(f"\n🩺 Status do Ambiente: {status}\n")

    if total_alerts > 0:
        print("🚨 Top 5 Canais Ofensores (Top Talkers):")
        sorted_channels = sorted(channels.items(), key=lambda x: len(x[1]['alerts']), reverse=True)
        
        for ch, data in sorted_channels[:5]:
            total_ch = len(data['alerts'])
            crit = data['critical']
            warn = data['warning']
            print(f"  - {ch}: {total_ch} alertas (🔴 {crit} Crit | 🟡 {warn} Warn)")

        print("\n🎯 Status dos Canais Prioritários:")
        priority_channels = [
            "lab-app-system-alerts-dev",
            "message-broker-alerts-dev",
            "alerts-critical-dev"
        ]
        for ch in priority_channels:
            if ch in channels:
                data = channels[ch]
                total_ch = len(data['alerts'])
                crit = data['critical']
                warn = data['warning']
                print(f"  - {ch}: {total_ch} alertas (🔴 {crit} Crit | 🟡 {warn} Warn)")
            else:
                print(f"  - {ch}: 0 alertas (🟩 Limpo)")

    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
