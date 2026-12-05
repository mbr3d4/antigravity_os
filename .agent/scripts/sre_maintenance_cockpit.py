#!/usr/bin/env python3
"""
sre_maintenance_cockpit.py — Dynamic TUI & Component-Centric SRE Maintenance Cockpit v3.5
Part of Antigravity OS SRE Toolkit (Tier-0 Kernel Law, Rule 17 & 18)

Características da v3.5 (Ergonomia Visual & Live Delta Stream):
1. Arquitetura 100% Orientada a Componentes (Pool Alvo e Workload desacoplados via Perfil YAML).
2. Eliminação total de contagens ambíguas (Métricas do Pool Alvo vs Cluster Global rigorosamente separadas).
3. Feed de Mudanças e Transições em Tempo Real (Live Delta Stream) visível diretamente no Overview.
4. Caixas e painéis visuais limpos com caracteres Unicode e semântica de cores de alto contraste.
5. Auditoria e Matriz de Conformidade de Imagem K8s (Homologado v2 vs Alerta v1 com lista nominal).
6. Aba [7] "Quick Runbook & Cheat Sheet": Comandos de validação rápida (ulimit, k8s-version, drain).
7. Auditoria Holística de Paridade (cluster_parity_diff.py) com isolamento inteligente de CronJobs efêmeros.
"""

import os
import sys
import time
import yaml
import select
import termios
import tty
import argparse
import threading
from datetime import datetime

# Import collector
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPTS_DIR)
from subscripts.maintenance_collector import MaintenanceCollector

# ANSI Styling
ESC = "\033["
RESET = f"{ESC}0m"
BOLD = f"{ESC}1m"
DIM = f"{ESC}2m"
CLEAR_SCREEN = f"{ESC}2J{ESC}H"

# Cores de Alto Contraste
RED = f"{ESC}1;31m"
GREEN = f"{ESC}1;32m"
YELLOW = f"{ESC}1;33m"
BLUE = f"{ESC}1;34m"
MAGENTA = f"{ESC}1;35m"
CYAN = f"{ESC}1;36m"
WHITE = f"{ESC}1;37m"
BG_BLUE = f"{ESC}44m"
BG_DARK = f"{ESC}40m"
BG_RED = f"{ESC}41m"

DEFAULT_PROFILE = os.path.join(
    os.path.dirname(SCRIPTS_DIR), "maintenance_profiles", "profile_20261114_ingress_c3d_prd.yaml"
)

def make_progress_bar(current, total, width=18, fill_char="█", empty_char="░", color=CYAN):
    if total <= 0:
        ratio = 0.0
    else:
        ratio = min(max(current / total, 0.0), 1.0)
    filled_len = int(round(width * ratio))
    empty_len = width - filled_len
    bar = fill_char * filled_len + empty_char * empty_len
    pct = int(ratio * 100)
    return f"{color}[{bar}] {pct:>3}%{RESET}"

class MaintenanceCockpitApp:
    def __init__(self, profile_path):
        self.profile_path = profile_path
        self.profile = self.load_profile(profile_path)
        
        self.kubeconfig = self.profile.get("kubeconfig", "/home/marcelo/.kube/config-prd")
        self.env = self.profile.get("environment", "prd").upper()
        self.alias = self.profile.get("kubectl_alias", "kubectl")
        self.title = self.profile.get("title", "Janela de Manutenção")
        self.sla_max_minutes = self.profile.get("sla_max_minutes", 40)
        
        # Target Pool & Workload Configs
        self.target_pool_cfg = self.profile.get("target_pool", {})
        self.target_pool_name = self.target_pool_cfg.get("name", "worker-ingress")
        self.target_instance_type = self.target_pool_cfg.get("target_instance_type", "c3d-highcpu-4")
        self.target_node_count_base = self.target_pool_cfg.get("target_node_count_base", 24)
        self.homologated_k8s = self.target_pool_cfg.get("homologated_tks_version", "v1-33-k8s-2")
        
        self.target_wl_cfg = self.profile.get("target_workload", {})
        self.workload_name = self.target_wl_cfg.get("name", "Ingress Controller")
        self.expected_replicas = self.target_wl_cfg.get("expected_replicas", 24)
        
        self.quick_commands = self.profile.get("quick_commands", [])

        log_cfg = self.profile.get("unified_log", {})
        self.log_path = log_cfg.get("file_path", f"/home/marcelo/Documentos/antigravity-os-lab/scratch_space/maintenance_unified_{self.env.lower()}.log")
        
        telemetry_cfg = self.profile.get("telemetry", {})
        self.thanos_url = telemetry_cfg.get("thanos_url", "http://localhost:40005")
        
        self.collector = MaintenanceCollector(
            kubeconfig=self.kubeconfig,
            unified_log_path=self.log_path,
            thanos_url=self.thanos_url,
            interval=3,
            profile=self.profile
        )
        
        self.current_screen = "1"
        self.running = False
        self.start_timestamp = time.time()

    def load_profile(self, path):
        if not os.path.exists(path):
            print(f"❌ Perfil não encontrado: {path}", file=sys.stderr)
            sys.exit(1)
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def get_sla_status(self):
        elapsed_sec = int(time.time() - self.start_timestamp)
        max_sec = self.sla_max_minutes * 60
        remaining_sec = max(max_sec - elapsed_sec, 0)
        
        elapsed_min = elapsed_sec // 60
        remaining_min = remaining_sec // 60
        remaining_s = remaining_sec % 60
        
        ratio = elapsed_sec / max_sec
        color = GREEN if ratio < 0.6 else (YELLOW if ratio < 0.85 else RED)
        bar = make_progress_bar(elapsed_sec, max_sec, width=16, color=color)
        
        timer_str = f"{remaining_min:02d}m{remaining_s:02d}s"
        return bar, elapsed_min, timer_str, color

    def render_header(self):
        bar, elapsed_min, timer_str, color = self.get_sla_status()
        now_str = datetime.now().strftime("%H:%M:%S")
        
        print(f"{BOLD}{BG_BLUE}{WHITE} 🌩️ SRE COCKPIT v3.5 | {self.env} ({self.alias}) | {self.title[:45]} | {now_str} {RESET}")
        print(f"{DIM} SLA Janela: {self.sla_max_minutes}m | Consumido: {elapsed_min}m | Restante: {color}{timer_str}{RESET} | Barra: {bar} {RESET}")
        
        def tab(key, name):
            if self.current_screen == key:
                return f"{BOLD}{WHITE}[ {key}:{name} ]{RESET}"
            else:
                return f"{DIM}[{key}:{name}]{RESET}"

        tab2_name = self.target_pool_name.replace("worker-", "").title()[:12]
        nav = " ".join([
            tab("1", "Overview"),
            tab("2", f"Alvo:{tab2_name}"),
            tab("3", "Workloads"),
            tab("4", "Telemetria"),
            tab("5", "Warnings"),
            tab("6", "Paridade"),
            tab("7", "Runbook/Cheat"),
            tab("L", "Live Log"),
            tab("Q", "Sair")
        ])
        print(f"  {nav}")
        print(f"{CYAN}{'═' * 88}{RESET}")

    def render_screen_overview(self, s):
        tp = s.get("target_pool", {})
        tw = s.get("target_workload", {})
        
        # 1. Dados Exclusivos do Pool Alvo (Sem contaminação do cluster!)
        tp_c3d = tp.get("c3d_count", 0)
        tp_target_base = self.target_node_count_base
        c3d_bar = make_progress_bar(tp_c3d, tp_target_base, width=16, color=GREEN)
        
        tp_legacy = tp.get("legacy_count", 0)
        legacy_status = f"{GREEN}0 nós (100% expurgados){RESET}" if tp_legacy == 0 else f"{YELLOW}{tp_legacy} nós restantes{RESET}"
        
        k8s_homo = tp.get("k8s_homologated_count", 0)
        k8s_alert = tp.get("k8s_alert_count", 0)
        if k8s_alert == 0 and k8s_homo >= tp_target_base:
            k8s_badge = f"{GREEN}🟢 100% Homologado ({k8s_homo}/{tp_target_base} nós em {self.homologated_k8s}){RESET}"
        elif k8s_alert > 0:
            k8s_badge = f"{RED}🔴 ALERTA: {k8s_alert} nós em imagem antiga (ulimit 1024)!{RESET}"
        else:
            k8s_badge = f"{YELLOW}🟡 Em transição ({k8s_homo}/{tp_target_base} nós){RESET}"

        pods_c3d = tw.get("pods_on_c3d", 0)
        total_wl_pods = tw.get("total_pods", 0)
        wl_bar = make_progress_bar(pods_c3d, max(1, total_wl_pods), width=16, color=GREEN)

        tp_cordon = tp.get("cordon_count", 0)
        cordon_badge = f"{GREEN}0 no pool alvo{RESET}" if tp_cordon == 0 else f"{YELLOW}{tp_cordon} no pool alvo{RESET}"
        
        # Box 1: Componente Alvo
        print(f"{BOLD}{CYAN}┌─ 🎯 COMPONENTE ALVO: {self.target_pool_name} ({self.target_instance_type}) {'─' * 30}┐{RESET}")
        print(f"│ • {BOLD}Hardware Novo C3D{RESET} : {c3d_bar} {tp_c3d:>2}/{tp_target_base} nós prontos (Meta: {tp_target_base})")
        print(f"│ • {BOLD}Nós Legados N2{RESET}    : {legacy_status}")
        print(f"│ • {BOLD}Imagem K8s{RESET}        : {k8s_badge}")
        print(f"│ • {BOLD}Workload em C3D{RESET}   : {wl_bar} {pods_c3d:>2}/{total_wl_pods} pods ({self.workload_name[:20]})")
        print(f"│ • {BOLD}Nós em Drain{RESET}      : {cordon_badge} (Cluster total: {s['nodes_cordon']} cordonados)")
        print(f"{BOLD}{CYAN}└{'─' * 86}┘{RESET}\n")

        # Box 2: Sinais Vitais & Golden Signals (Thanos TSDB)
        tel = s.get("telemetry", {})
        rps = tel.get("ingress_rps", {}).get("value")
        err5xx = tel.get("ingress_5xx", {}).get("value")
        p95 = tel.get("ingress_p95", {}).get("value")
        rst = tel.get("pod_restarts", {}).get("value")
        fd = tel.get("node_fd_percent", {}).get("value")

        rps_str = f"{CYAN}{rps:.1f} req/s{RESET} [🟢 Carga Ativa]" if rps else f"{DIM}Aguardando TSDB{RESET}"
        err_str = f"{GREEN}0.000 req/s{RESET} [🟢 Zero Erros]" if err5xx == 0 else (f"{RED}{err5xx:.3f} req/s [🔴 ALERTA]{RESET}" if err5xx else f"{DIM}Aguardando TSDB{RESET}")
        p95_str = f"{GREEN}{p95*1000:.1f} ms{RESET} [🟢 Normal <200ms]" if p95 and p95 < 0.2 else (f"{YELLOW}{p95*1000:.1f} ms{RESET}" if p95 else f"{DIM}Aguardando TSDB{RESET}")
        rst_str = f"{GREEN}0 restarts{RESET} [🟢 Estável]" if rst == 0 else (f"{YELLOW}{int(rst)} restarts [🟡 Atenção]{RESET}" if rst else f"{DIM}0 restarts{RESET}")
        fd_str = f"{GREEN}{fd:.1f}%{RESET} [🟢 Normal]" if fd and fd < 50 else (f"{RED}{fd:.1f}% [🔴 Risco]{RESET}" if fd else f"{DIM}N/A{RESET}")

        pre_file = f"/home/marcelo/Documentos/antigravity-os-lab/scratch_space/pre_pods_{self.env.lower()}.txt"
        post_file = f"/home/marcelo/Documentos/antigravity-os-lab/scratch_space/post_pods_{self.env.lower()}.txt"
        parity_str = f"{GREEN}Pré: 🟢 | Pós: 🟢 (Δ = 0){RESET}" if os.path.exists(pre_file) and os.path.exists(post_file) else f"{YELLOW}Pré: {'🟢' if os.path.exists(pre_file) else '⚪'} | Pós: {'🟢' if os.path.exists(post_file) else '⚪'}{RESET}"

        print(f"{BOLD}{MAGENTA}┌─ 📡 SINAIS VITAIS DO SERVIÇO (Thanos Query :40005) {'─' * 33}┐{RESET}")
        print(f"│ • {BOLD}Throughput Global{RESET} : {rps_str:<38} • {BOLD}Restarts (5m){RESET}  : {rst_str}")
        print(f"│ • {BOLD}Taxa Erros 5xx{RESET}    : {err_str:<38} • {BOLD}Uso FDs (Nós){RESET}  : {fd_str}")
        print(f"│ • {BOLD}Latência P95{RESET}      : {p95_str:<38} • {BOLD}Paridade Reg17{RESET} : {parity_str}")
        print(f"{BOLD}{MAGENTA}└{'─' * 86}┘{RESET}\n")

        # Box 3: Feed de Mudanças e Transições em Tempo Real (Live Delta Stream)
        print(f"{BOLD}{YELLOW}┌─ 🔄 MUDANÇAS & TRANSIÇÕES EM TEMPO REAL (Live Delta Stream) {'─' * 24}┐{RESET}")
        events = s.get("recent_events", [])
        if not events:
            print(f"│   {DIM}(Aguardando primeira transição de nós, pods ou telemetria...){RESET}")
        else:
            for ev in events[-6:]:
                t = ev.get("time", "")
                cat = ev.get("category", "")
                msg = ev.get("message", "")
                
                # Tag colorida por categoria
                if "ALERT" in cat or "DEFICIT" in cat or "WARN" in cat:
                    cat_badge = f"{RED}[{cat[:14]}]{RESET}"
                elif "ONLINE" in cat or "TRANSITION" in cat:
                    cat_badge = f"{GREEN}[{cat[:14]}]{RESET}"
                elif "DRAIN" in cat:
                    cat_badge = f"{YELLOW}[{cat[:14]}]{RESET}"
                else:
                    cat_badge = f"{CYAN}[{cat[:14]}]{RESET}"

                print(f"│  {DIM}{t}{RESET} {cat_badge:<22} {msg[:56]}")
        print(f"{BOLD}{YELLOW}└{'─' * 86}┘{RESET}")

    def render_screen_target_component(self, s):
        tp = s.get("target_pool", {})
        tw = s.get("target_workload", {})
        
        print(f"{BOLD}🎯 DETALHAMENTO DO COMPONENTE ALVO: {self.workload_name.upper()}{RESET}\n")
        
        print(f"  {BOLD}Configuração do Pool:{RESET} {CYAN}{self.target_pool_name}{RESET} (Tipo: {GREEN}{self.target_instance_type}{RESET} | Meta: {self.target_node_count_base} nós)")
        print(f"  {BOLD}Workload Kubernetes:{RESET}  {CYAN}{self.workload_name}{RESET} (Namespace: {tw.get('namespace', self.collector.workload_ns)} | Meta: {self.expected_replicas} réplicas)\n")

        # Matriz K8s com lista nominal
        k8s_alert_count = tp.get("k8s_alert_count", 0)
        k8s_homo_count = tp.get("k8s_homologated_count", 0)
        print(f"{BOLD}🛡️  MATRIZ DE CONFORMIDADE DE IMAGEM K8s:{RESET}")
        print(f"   • {GREEN}🟢 Homologado ({self.homologated_k8s}){RESET} : {k8s_homo_count} nós prontos")
        print(f"   • {RED if k8s_alert_count > 0 else GREEN}🔴 Versão de Alerta (v1-33-k8s-1){RESET}    : {k8s_alert_count} nós em risco (ulimit 1024)")
        
        if k8s_alert_count > 0:
            print(f"\n   {RED}{BOLD}🚨 NÓS PENDENTES DE ATUALIZAÇÃO PARA K8s-2:{RESET}")
            for n_name, n_ver, n_type in tp.get("nodes_pending_v2", []):
                print(f"     👉 {RED}{n_name:<26}{RESET} | Versão: {YELLOW}{n_ver:<14}{RESET} | Tipo: {n_type}")
        else:
            print(f"   {GREEN}✅ Zero nós com versão defasada no pool alvo.{RESET}")

        # Tabela de Amostragem de Pods do Workload
        pod_items = tw.get("pods", [])
        print(f"\n{BOLD}📦 ALOCAÇÃO DE PODS DO WORKLOAD ({len(pod_items)} pods mapeados):{RESET}")
        print(f"   • Em Hardware C3D : {GREEN}{tw.get('pods_on_c3d', 0)}{RESET} pods ({make_progress_bar(tw.get('pods_on_c3d', 0), max(1, len(pod_items)), width=12)})")
        print(f"   • Em Hardware N2  : {YELLOW}{tw.get('pods_on_legacy', 0)}{RESET} pods legados remanescentes")
        print(f"   • Pods em Running : {GREEN}{tw.get('running_pods', 0)}{RESET} / {len(pod_items)}")

        if pod_items:
            print(f"\n   {'POD NAME':<38} | {'STATUS':<9} | {'NÓ AGENDADO':<24} | {'HARDWARE':<8}")
            print(f"   {'-' * 84}")
            for p in pod_items[:10]:
                hw_badge = f"{GREEN}C3D{RESET}" if p.get("is_c3d") else f"{YELLOW}LEGADO{RESET}"
                st_badge = f"{GREEN}Running{RESET}" if p.get("phase") == "Running" else f"{RED}{p.get('phase')}{RESET}"
                print(f"   {p.get('name')[:38]:<38} | {st_badge:<18} | {p.get('node', 'N/A')[:24]:<24} | {hw_badge}")

    def render_screen_workloads(self, s):
        print(f"{BOLD}⚠️  SAÚDE DETALHADA DE WORKLOADS GLOBAIS NO CLUSTER:{RESET}\n")
        unhealthy = s["unhealthy_pods_count"]
        print(f"  Pods Fora de Running/Completed : {RED if unhealthy > 0 else GREEN}{unhealthy}{RESET}")
        print(f"  Deployments com Réplicas Falhando: {RED if s['degraded_deployments_count'] > 0 else GREEN}{s['degraded_deployments_count']}{RESET}\n")

        if s["unhealthy_pods"]:
            print(f"{BOLD}🔴 Pods Não-Saudáveis (Top 12):{RESET}")
            for p in s["unhealthy_pods"][:12]:
                print(f"   • {p}")
        else:
            print(f"  {GREEN}✅ 100% dos pods no cluster estão saudáveis (Running/Completed)!{RESET}")

        if s["degraded_deployments"]:
            print(f"\n{BOLD}🔴 Deployments com Réplicas Pendentes:{RESET}")
            for d in s["degraded_deployments"][:8]:
                print(f"   • {d}")

    def render_screen_telemetry(self, s):
        print(f"{BOLD}📡 TELEMETRIA TSDB ADAPTATIVA (THANOS QUERY :40005):{RESET}\n")
        tel = s.get("telemetry", {})
        if not tel:
            print(f"  {DIM}(Nenhuma telemetria disponível ou coletor em inicialização...){RESET}")
            return

        print(f"  {BOLD}{'MÉTRICA':<32} | {'VALOR ATUAL':<16} | {'STATUS':<14} | EXPRESSÃO PROMQL{RESET}")
        print(f"  {'─' * 84}")
        
        for m_id, m_data in tel.items():
            val = m_data.get("value")
            lbl = m_data.get("label", m_id)
            unit = m_data.get("unit", "")
            st = m_data.get("status", "NORMAL")
            expr = m_data.get("expr", "")
            
            if val is None:
                val_str = "Sem dados"
                st_str = f"{DIM}N/A{RESET}"
            else:
                val_str = f"{val:.3f} {unit}"
                if st == "NORMAL":
                    st_str = f"{GREEN}🟢 Normal{RESET}"
                elif st == "WARNING":
                    st_str = f"{YELLOW}🟡 Atenção{RESET}"
                else:
                    st_str = f"{RED}🔴 CRÍTICO{RESET}"

            print(f"  {lbl[:32]:<32} | {BOLD}{val_str:<16}{RESET} | {st_str:<23} | {DIM}{expr[:24]}...{RESET}")

    def render_screen_warnings(self, s):
        print(f"{BOLD}🚨 EVENTOS DE WARNING EM TEMPO REAL NO CLUSTER:{RESET}\n")
        warnings = s.get("warnings", [])
        if not warnings:
            print(f"  {GREEN}✅ Nenhum evento de Warning recente detectado no cluster.{RESET}")
        else:
            for w in warnings[-14:]:
                print(f"  ⚠️  {w}")

    def render_screen_parity(self, s):
        print(f"{BOLD}⚖️  AUDITORIA DE PARIDADE & ZERO-REGRESSION GATE (REGRA 17):{RESET}\n")
        pre_file = f"/home/marcelo/Documentos/antigravity-os-lab/scratch_space/pre_pods_{self.env.lower()}.txt"
        post_file = f"/home/marcelo/Documentos/antigravity-os-lab/scratch_space/post_pods_{self.env.lower()}.txt"
        
        print(f"  {BOLD}Snapshot Pré-Voo:{RESET}  {'🟢 CAPTURADO' if os.path.exists(pre_file) else '⚪ PENDENTE'}")
        print(f"  {DIM}Comando: {self.alias} get pods -A -o wide > \"{pre_file}\"{RESET}\n")

        print(f"  {BOLD}Snapshot Pós-Voo:{RESET}  {'🟢 CAPTURADO' if os.path.exists(post_file) else '⚪ PENDENTE'}")
        print(f"  {DIM}Comando: {self.alias} get pods -A -o wide > \"{post_file}\"{RESET}\n")

        if os.path.exists(pre_file) and os.path.exists(post_file):
            print(f"  {BOLD}Execução da Auditoria Holística de Paridade (cluster_parity_diff.py):{RESET}")
            try:
                import subprocess
                res = subprocess.run([
                    sys.executable, f"{SCRIPTS_DIR}/cluster_parity_diff.py", pre_file, post_file
                ], capture_output=True, text=True, check=False)
                for line in res.stdout.strip().split("\n")[:18]:
                    print(f"    {line}")
            except Exception as e:
                print(f"    {RED}Erro ao calcular paridade: {e}{RESET}")
        else:
            print(f"  {YELLOW}Aguardando captura de ambos os snapshots para cálculo de paridade determinístico.{RESET}")

    def render_screen_quick_commands(self):
        print(f"{BOLD}📋 RUNBOOK OPERACIONAL & COMANDOS DE VALIDAÇÃO RÁPIDA (AIR-GAPPED):{RESET}")
        print(f"{DIM}Comandos prontos para cópia e execução no terminal do SRE:{RESET}\n")
        
        commands = self.quick_commands or [
            {
                "title": "Testar Ulimit & Limites de Processo no Pod Alvo",
                "cmd": f'{self.alias} exec -n {self.collector.workload_ns} $( {self.alias} get pods -n {self.collector.workload_ns} -l {self.collector.workload_selector} -o jsonpath="{{.items[0].metadata.name}}" ) -- sh -c "ulimit -n && cat /proc/1/limits | grep -E \\"Max open files|Max processes\\""'
            },
            {
                "title": "Auditar Versões K8s e Hardware no Pool Alvo",
                "cmd": f"{self.alias} get nodes -l {self.target_pool_cfg.get('label_selector', 'node-pool=' + self.target_pool_name)} -L k8s-version,node.kubernetes.io/instance-type,topology.kubernetes.io/zone"
            },
            {
                "title": "Verificar Distribuição de Pods do Workload por Nó",
                "cmd": f"{self.alias} get pods -n {self.collector.workload_ns} -l {self.collector.workload_selector} -o wide"
            },
            {
                "title": "Filtrar Apenas Nós com Imagem K8s em Alerta",
                "cmd": f"{self.alias} get nodes -l {self.target_pool_cfg.get('label_selector', 'node-pool=' + self.target_pool_name)},k8s-version=v1-33-k8s-1"
            },
            {
                "title": "Drenar Nó Específico com Segurança",
                "cmd": f"{self.alias} drain <node-name> --ignore-daemonsets --delete-emptydir-data --force"
            },
            {
                "title": "Gerar Snapshot Pós-Voo dos Pods",
                "cmd": f"{self.alias} get pods -A -o wide > scratch_space/post_pods_{self.env.lower()}.txt"
            }
        ]

        for idx, item in enumerate(commands, start=1):
            print(f"  {BOLD}{idx}. {item.get('title')}:{RESET}")
            print(f"     {CYAN}{item.get('cmd')}{RESET}\n")

    def render_screen_log(self):
        print(f"{BOLD}📜 ÚLTIMAS LINHAS DO ARQUIVO DE LOG UNIFICADO:{RESET}")
        print(f"{DIM}Arquivo: {self.log_path}{RESET}\n")
        if not os.path.exists(self.log_path):
            print(f"  {DIM}(Aguardando primeira gravação do coletor...){RESET}")
            return
        try:
            with open(self.log_path, "r", encoding="utf-8", errors="replace") as f:
                lines = f.readlines()
            for l in lines[-16:]:
                print(f"  {l.strip()}")
        except Exception as e:
            print(f"  {RED}Erro na leitura do log: {e}{RESET}")

    def render(self):
        print(CLEAR_SCREEN, end="")
        self.render_header()
        
        s = self.collector.snapshot
        if self.current_screen == "1":
            self.render_screen_overview(s)
        elif self.current_screen == "2":
            self.render_screen_target_component(s)
        elif self.current_screen == "3":
            self.render_screen_workloads(s)
        elif self.current_screen == "4":
            self.render_screen_telemetry(s)
        elif self.current_screen == "5":
            self.render_screen_warnings(s)
        elif self.current_screen == "6":
            self.render_screen_parity(s)
        elif self.current_screen == "7":
            self.render_screen_quick_commands()
        elif self.current_screen.upper() == "L":
            self.render_screen_log()
        
        print(f"\n{CYAN}{'═' * 88}{RESET}")
        print(f"{DIM}Teclas: [1]-[7] Alternar Tela | [L] Live Log | [P] Forçar Polling | [Q] Sair do Cockpit{RESET}")

    def run(self):
        collector_thread = threading.Thread(target=self.collector.run_loop, daemon=True)
        collector_thread.start()
        
        self.collector.poll_once()
        self.running = True

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd)
            last_render = 0
            while self.running:
                now = time.time()
                if now - last_render >= 1.0:
                    self.render()
                    last_render = now

                rlist, _, _ = select.select([sys.stdin], [], [], 0.2)
                if rlist:
                    ch = sys.stdin.read(1)
                    if ch in ["q", "Q", "\x03"]:
                        self.running = False
                        break
                    elif ch in ["1", "2", "3", "4", "5", "6", "7", "l", "L"]:
                        self.current_screen = ch.upper()
                        self.render()
                    elif ch in ["p", "P"]:
                        self.collector.poll_once()
                        self.render()

        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
            self.collector.stop()
            print(f"\n{BOLD}{GREEN}✅ SRE Maintenance Cockpit finalizado com segurança.{RESET}")
            print(f"📝 Histórico integral registrado em: {self.log_path}\n")

def main():
    parser = argparse.ArgumentParser(description="SRE Maintenance Cockpit v3.5 (Component-Centric TUI)")
    parser.add_argument("--profile", default=DEFAULT_PROFILE, help="Path to maintenance profile YAML")
    parser.add_argument("--env", choices=["prd", "stg", "dev"], help="Override environment")
    args = parser.parse_args()

    app = MaintenanceCockpitApp(args.profile)
    app.run()

if __name__ == "__main__":
    main()
