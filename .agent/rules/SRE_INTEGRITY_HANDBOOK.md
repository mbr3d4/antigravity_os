# 🛡️ SRE Integrity Handbook: Protocolo de Diagnóstico Seguro

Este documento é a **Âncora de Comportamento** para todos os incidentes tratados neste workspace. Ele define os controles de segurança e a hierarquia de evidências que garantem um diagnóstico preciso e seguro.

---

## 1. Princípios Fundamentais (Os Hard Gates)

### 🔐 Segurança em Primeiro Lugar (Redação)
- **Regra**: Nunca ler ou processar um arquivo `.log`, `.yaml` ou dump de cluster sem antes rodar o `security_redactor.py`.
- **Hard Stop**: Se o script de redação estiver ausente, a operação de ingestão deve ser bloqueada imediatamente.

### 📜 Transparência e Auditoria (Comandos)
- **Regra**: Toda solicitação de informação deve ser acompanhada do comando `kubectl` ou `kubectl` correspondente.
- **Objetivo**: Permitir que o operador humano audite a intenção do agente antes da extração.

### 📁 Organização de Evidências (`runs/`)
- **Regra**: Todas as evidências brutas devem ser persistidas em `runs/INC-2026MMDD-XXX/`.
- **Objetivo**: Garantir uma trilha de auditoria limpa e isolada para cada incidente.

---

## 2. A Pipeline de Diagnóstico Sequencial

O diagnóstico deve seguir rigorosamente estas fases antes de chegar a uma conclusão:

| Fase | Objetivo | Evidência Requerida |
| :--- | :--- | :--- |
| **1. Topologia** | Mapear o "Blast Radius" e localizar componentes. | `kubectl get po,svc,ingress -A` |
| **2. Métricas** | Validar a tendência do erro e isolar o componente falho. | Prometheus Query (via Port-Forward). |
| **3. Logs** | Identificar o "Porquê" (Natureza do erro: 502, 504, Timeout). | `kubectl logs <pod>`. |
| **4. Triangulação** | Cruzar Topologia + Métricas + Logs para a Causa Raiz. | Análise Comparativa. |

---

## 3. Checklist de Autocorreção
Antes de entregar uma resposta, verifique:
1. [ ] Eu forneci o comando `kubectl`?
2. [ ] Eu rodei o `redactor`?
3. [ ] A evidência está na pasta `runs/`?
4. [ ] Eu validei a métrica antes de pedir o log?

---

> [!IMPORTANT]
> **Dúvida = Parada**. Se houver 1% de incerteza na topologia ou no comportamento do sistema, use o **Socratic Gate** e pergunte ao usuário antes de prosseguir.
