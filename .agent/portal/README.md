# ⚡ Olympus SRE Web Cockpit — Antigravity OS

Interface gráfica complementar em modo **Dual-Interface** para o Antigravity OS.
Desenvolvida sob o padrão visual dos **Design Tokens do Lab PO-UI / Animalia DS**, com arquitetura **100% nativa em Python Standard Library (Custo R$ 0,00, Zero dependências pip)** e governança estrita **Tier-0 Air-Gapped**.

---

## 🏛️ Filosofia Arquitetural: Dual-Interface

1. **A IDE Permanece a Interface Primária:** O console do chat na IDE continua sendo a central mestra de raciocínio, comandos e planejamento.
2. **O Web Cockpit Desacopla a Ergonomia:** Elimina a poluição da tripa vertical única de texto, fatiando a experiência em:
   - **Palco Central:** Resposta técnica nobre, tabelas formatadas e diagramas sem repetição de rodapés.
   - **Gaveta Lateral de Governança:** Eficiência de Tokens, I/O Lineage, Git Version Card, Radar Dark Matter e Aprendizado Persistido.
   - **Console Inferior Air-Gapped:** Estágio de comandos com trava física Tier-0 (operações mutantes ou destrutivas são terminantemente bloqueadas de auto-execução).
   - **Abas Operacionais:** Acesso direto a K8s/Thanos, Incidentes em `runs/`, Git diff visual, CMDB (180+ contatos) e Diários Obsidian / @chat (88 sessões).

---

## 🚀 Como Controlar (Liga / Desliga)

Através do script unificado `.agent/scripts/portal_ctl.py`:

```bash
# Iniciar o Cockpit na porta :8765
python3 .agent/scripts/portal_ctl.py start

# Verificar status e PID
python3 .agent/scripts/portal_ctl.py status

# Abrir automaticamente no navegador (http://localhost:8765)
python3 .agent/scripts/portal_ctl.py open

# Ver logs de execução
python3 .agent/scripts/portal_ctl.py logs

# Parar o Cockpit
python3 .agent/scripts/portal_ctl.py stop
```

---

## 🛡️ Barreira de Segurança Tier-0 (Air-Gapped Command Gate)

- **Classificação Determinística:** Todo comando é submetido a regex estrita de segurança antes de ser oferecido.
- **Comandos Destrutivos (`TIER_0`):** `kubectl apply`, `delete`, `scale`, `patch`, `rm -rf`, `helm uninstall`, `git push --force` recebem o badge `[ 🔴 TIER-0 / BLOQUEIO ATIVO ]`. O botão de execução direta é desativado permanentemente, permitindo apenas a cópia manual para execução pelo operador humano no seu terminal air-gapped autenticado.
- **Comandos Read-Only (`TIER_2`):** `kubectl get`, `describe`, `logs`, `git status`, `diff` podem ser executados com segurança para diagnóstico em tempo real no console do cockpit.

