# 🌩️ Antigravity OS — Personal Lab & Study Edition

Sistema operacional cognitivo multi-agente (orquestrado por **Zeus** e seu Conselho de Especialistas) configurado em modo **Clean-Room** para **estudos técnicos profundos, criação de laboratórios práticos (Kubernetes, Cloud, Observabilidade, Segurança, Bancos de Dados, Engenharia de Software) e gestão de conhecimento em Obsidian**.

---

## 🧠 O que está incluído

- **Orquestrador Supremo (`Zeus`) + 33 Especialistas:** `Atena` (Segurança/Zero-Trust), `Aletheia` (Auditoria IVP & RCA), `Argos` (Dashboards Grafana), `Cassandra` (PromQL & Alertas), `Héstia` (Conhecimento & Catalogação), `Thoth` (Diário Obsidian & Documentação), `Upgrade-Copilot`, `Network`, `DB-Architect`, `RabbitMQ`, `Debugger`, `Backend`, `Frontend`, entre outros.
- **55+ Skills Especializadas:** Kubernetes, Observabilidade, PromQL, Grafana modular, Cilium/Security, Python, Node.js, React, Next.js, Clean Code, TDD, Systematic Debugging, Arquitetura, etc.
- **Motor Epistêmico & Memória Limpa:** Modo Zeus Curioso (`dark_matter_graph.json`), Dicas do Olimpo (`olympus_advisory.py`), Diário Obsidian (`docs/journal/`) e `labs/` prontos para uso do zero.
- **Olympus Web Cockpit (`.agent/portal/`):** Interface web local para acompanhar sessões, dicas, telemetria e estudos.
- **Stack Local de Observabilidade dos Agentes (`.agent/observability/`):** Prometheus + Grafana + OTel isolados sob demanda.

---

## 🚀 Instalação na Máquina Pessoal

### Pré-requisitos
- Linux ou macOS (ou WSL2 no Windows)
- `python3` (3.9+)
- `git`
- Opcional para labs: `docker`, `kubectl`, `kind` / `k3s`, `helm`, `terraform`

### Passo a passo

```bash
# 1. Clone o repositório na sua máquina pessoal
git clone https://github.com/mbr3d4/antigravity_os.git antigravity-os-lab
cd antigravity-os-lab

# 2. Execute o instalador automático
chmod +x install.sh
./install.sh

# 3. Teste o bootloader do Zeus no terminal
python3 .agent/scripts/boot.py
```

### Como ativar na sua IDE / Agente (Antigravity, Cursor, Kiro, VS Code)
1. Abra a pasta `antigravity-os-lab` como workspace na IDE.
2. Os arquivos `GEMINI.md`, `.agent/AGENTS.md`, `.cursorrules` e `.kirorules` são detectados automaticamente.
3. No chat, basta digitar **"Olá Zeus"** — o bootloader será inicializado automaticamente.

---

## 📂 Estrutura do Repositório

```text
antigravity-os-lab/
├── GEMINI.md                  # Bootloader principal do Antigravity OS
├── install.sh                 # Instalador automático (permissões, links, VS Code tasks, smoke test)
├── package.json               # Atalhos npm opcionais (boot, portal, telemetry)
├── .agent/
│   ├── AGENTS.md              # Protocolo de orquestração e governança
│   ├── kernel/                # Leis Tier-0, padrões e gates de verificação
│   ├── agents/                # Personas dos 33 especialistas
│   ├── skills/                # Biblioteca de skills técnicas
│   ├── workflows/             # Workflows (/incident, /alert-engineering, /journal, etc.)
│   ├── scripts/               # Bootloader, advisory, dark matter, redactor, etc.
│   ├── portal/                # Olympus Web Cockpit
│   ├── observability/         # Stack de telemetria local dos agentes
│   ├── data/                  # Base de dados limpa (pronta para novos aprendizados)
│   └── knowledge/             # Base de conhecimento limpa (pronta para seus estudos)
├── labs/                      # Seus laboratórios práticos (Kubernetes, Terraform, Apps, etc.)
├── runs/                      # Evidências de experimentos e investigações de troubleshooting
└── docs/
    ├── journal/               # Diário de estudos e labs (compatível com Obsidian)
    ├── architectures/         # Blueprints e ADRs dos seus labs
    └── studies/               # Notas estruturadas de estudo
```

