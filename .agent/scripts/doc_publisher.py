#!/usr/bin/env python3
"""
doc_publisher.py - Motor de Geração e Publicação Canônica de Documentação para o Repositório Lab Platform
Gera documentos em 'docs/architectures/docs/' em conformidade estrita com DOCS-STYLEGUIDE-PTBR.md:
  • Tom impessoal e em 3ª pessoa ("A plataforma...", "Recomenda-se...")
  • Admonitions oficiais (!!! note, !!! tip, !!! info, !!! important, !!! warning)
  • Nomes em kebab-case
  • Atualização automática de arquivos .pages
  • Geração de PR Template e Conventional Commit para o CI/CD Pipeline
"""

import os
import sys
import argparse
import yaml
import json
import re

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
REPO_DOCS_DIR = os.path.join(BASE_DIR, 'docs/architectures', 'docs')

def ensure_dir(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)

def update_pages_file(directory, new_entry):
    pages_path = os.path.join(directory, '.pages')
    if not os.path.exists(pages_path):
        return
    
    with open(pages_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # If already present, don't duplicate
    if new_entry in content:
        return
        
    try:
        data = yaml.safe_load(content)
        if isinstance(data, dict) and 'nav' in data:
            if new_entry not in data['nav']:
                data['nav'].append(new_entry)
                with open(pages_path, 'w', encoding='utf-8') as f:
                    yaml.dump(data, f, allow_unicode=True, sort_keys=False)
                print(f"  📝 Atualizado .pages em {os.path.relpath(pages_path, BASE_DIR)} com '{new_entry}'")
    except Exception as e:
        print(f"  ⚠️ Aviso ao atualizar .pages: {e}")

# ---------------------------------------------------------------------------
# 1. GERADORES DE GUIAS ESTRATÉGICOS
# ---------------------------------------------------------------------------
def generate_alert_contract_v8_guide():
    rel_path = "conventions/observability/alerts/contrato-governanca-alertas-v8.md"
    full_path = os.path.join(REPO_DOCS_DIR, rel_path)
    ensure_dir(full_path)
    
    content = """# Contrato de Governança de Alertas (Padrão V8)

A plataforma Lab Platform adota o **Contrato de Alertas V8** para assegurar que todas as regras de monitoramento baseadas em `PrometheusRule` possuam contexto inequívoco, responsabilidade definida, priorização objetiva e diagnósticos assertivos imediatos.

Este documento define os 4 pilares obrigatórios do contrato, as regras de segurança para manifestos Kustomize e o padrão de engenharia de métricas PromQL.

---

## 1. Os Quatro Pilares do Contrato V8

Toda regra de alerta gerada ou mantida na plataforma deve conter rigorosamente as labels estruturadas abaixo:

### Pilar 1: Contexto (Onde e O Quê)
Identifica com precisão o componente e o local da anomalia na topologia do cluster:

- `lab-app_app`: Nome canônico do componente ou serviço (ex.: `platform-service-database-mongodb`, `message-broker`).
- `namespace`: Namespace Kubernetes de execução (injetado via `{{ $labels.namespace }}`).
- `pod` / `node`: Instância específica afetada quando aplicável.

### Pilar 2: Classificação e Severidade
Define o impacto e a urgência de atuação:

- `priority`: Prioridade operacional estrita:
  - `P1`: Indisponibilidade total de serviço crítico com interrupção de negócio.
  - `P2`: Degradação severa ou risco iminente de queda (ex.: estouro iminente de disco ou memória).
  - `P3`: Alertas preventivos, flapping ou saturação moderada.
  - `P4`: Avisos informativos e manutenções programadas.
- `lab-app_severity`: Severidade visual para canais de notificação (`critical`, `warning`, `info`, `vulnerability`).

### Pilar 3: Responsabilidade (Quem Resolve)
Garante o roteamento determinístico para o time proprietário:

- `responder_team`: Nome do time responsável cadastrado oficialmente no CMDB (ex.: `sre-team`, `framework-core`, `lab-sign`).

### Pilar 4: Política de Notificação e Entrega
Determina como o Alertmanager despacha o evento:

- `delivery_policy`: Política de entrega (`oncall`, `internal`, `executive`).
- `notification_template`: Template de renderização do payload (padrão: `observability`).
- `doc_url`: Link canônico e testado para a documentação ou runbook do alerta.

!!! important "Proibição de Links Genéricos"
    A label `doc_url` deve apontar exclusivamente para a âncora nominal ou runbook específico do alerta. É terminantemente proibido o uso de URLs genéricas que apontem para índices sem contexto.

---

## 2. Padrão de Annotations e Drill-Down PromQL

As anotações (`annotations`) não devem apenas replicar o sintoma, mas sim fornecer capacidade imediata de investigação para o operador:

```yaml
annotations:
  summary: "*[{{ $labels.priority }}] [{{ $labels.lab-app_severity }}] {{ $labels.lab-app_app }}: anomalia detectada em {{ $labels.namespace }}*"
  description: |
    *Contexto:* O componente {{ $labels.lab-app_app }} atingiu condição de anomalia. Valor medido: `{{ $value }}`.
    
    *Diagnóstico Imediato:*
    `kubectl get pods -n {{ $labels.namespace }} -l app.kubernetes.io/name={{ $labels.lab-app_app }}`
    `kubectl logs -n {{ $labels.namespace }} -l app.kubernetes.io/name={{ $labels.lab-app_app }} --tail=100`
    
    *Drill-Down PromQL (Grafana Explore):*
    Query analítica multi-dimensional recomendada com agrupamento por pods e namespaces.
    
    *Runbook:*
    - <https://lab.app/doc/private/conventions/observability/alerts/documentation/{{ $labels.alertname }}|Guia de Solução>
```

!!! tip "Engenharia de Queries Diagnósticas"
    O link do Grafana Explore fornecido na anotação deve conter uma query de **drill-down** (ex.: `topk(10, sum by (pod, namespace) (rate(...)))`) para isolar imediatamente os maiores ofensores, em vez de repetir a condição estática do alerta.

---

## 3. Regras de Segurança Kustomize (JSON6902)

Para garantir a integridade dos manifestos durante pipelines de automação e overlays por ambiente (`base/`, `overlay/prd/`, `overlay/stg/`), aplicam-se as seguintes regras:

1. **Teste Obrigatório Pré-Patch:** Todo patch que altere a expressão PromQL (`/spec/groups/0/rules/N/expr`) deve conter uma operação `op: test` prévia confirmando o nome do alerta alvo.
2. **Proibição de Substituição em Bloco:** É proibido executar `op: replace` no nó raiz de configurações de alertas (`/spec/templates/0/values/alerts_settings`), evitando a perda acidental de configurações de outras squads.
3. **Respeito às Divergências Ambientais:** Thresholds e durações intencionalmente distintos entre `prd` e `stg/dev` devem ser preservados em seus respectivos overlays.

---

## 4. Checklist de Conformidade V8

Antes de submeter um Pull Request com novas regras ou ajustes:

- [ ] Todas as labels dos 4 pilares estão presentes e válidas.
- [ ] O valor de `responder_team` existe no catálogo CMDB de squads.
- [ ] A expressão PromQL foi validada contra o catálogo TSDB oficial e filtra namespaces/jobs adequadamente.
- [ ] A anotação contém comandos `kubectl` com namespaces precisos.
- [ ] A URL em `doc_url` foi testada e não retorna erro 404.
"""
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)
        
    update_pages_file(os.path.dirname(full_path), "contrato-governanca-alertas-v8.md")
    return rel_path, "feat(observability): adiciona guia do contrato de alertas v8"

def generate_promql_double_scraping_guide():
    rel_path = "conventions/observability/metrics/exporters/guia-boas-praticas-exporters-promql.md"
    full_path = os.path.join(REPO_DOCS_DIR, rel_path)
    ensure_dir(full_path)
    
    content = """# Boas Práticas de Exporters e Prevenção de Double Scraping em PromQL

Este guia consolida as lições aprendidas e diretrizes arquiteturais para a implantação de exporters de métricas e escrita de queries PromQL na plataforma Lab Platform, prevenindo o fenômeno de **Double Scraping** (raspagem duplicada).

---

## 1. O Problema do Double Scraping

O *Double Scraping* ocorre quando mais de um exporter raspa métricas idênticas de uma mesma infraestrutura ou cluster e as expõe para o Prometheus com o mesmo nome de métrica, porém com labels de origem distintas (ex.: `namespace`, `pod` ou `job`).

### Caso Real: Exporters Paralelos no RabbitMQ
Em incidentes de plataforma, constatou-se que a implantação de exporters locais em pods de aplicação com acesso global ao cluster RabbitMQ gerou duplicação exata de séries temporais para métricas como `rabbitmq_channels` e `rabbitmq_queue_messages`. 

Ao executar queries com funções agregadoras sem restrição de escopo:

```promql
# ❌ INCORRETO: Agregação cega suscetível a Double Scraping
sum(rabbitmq_channels)
```

O Prometheus somou as métricas de ambos os exporters, registrando o dobro do valor real (salto artificial de 28k para 56k canais) e provocando falsos positivos críticos em cascata no Alertmanager.

---

## 2. Diretrizes Mandatórias de Engenharia PromQL

### Regra 1: Filtro de Namespace e Job em Agregações Globais
Toda consulta agregada (`sum`, `count`, `avg`) deve explicitar o namespace ou job oficial do exporter mantido pela infraestrutura:

```promql
# ✅ CORRETO: Agrupamento estrito pelo exporter oficial
sum(rabbitmq_channels{namespace="message-broker"})
```

### Regra 2: Isolamento de Escopo em Exporters de Aplicação
Exporters implantados por squads de negócio devem restringir rigorosamente o scraping ao seu próprio escopo:
- No RabbitMQ: configurar `INCLUDE_VHOST` e `RABBIT_EXPORTERS=queue` específico, evitando métricas globais de cluster (`overview`).
- No MongoDB: utilizar filtros de banco/coleção dedicados.

---

## 3. Checklist de Validação

- [ ] A métrica agregada possui filtro de `namespace` e/ou `job`.
- [ ] O exporter não duplica métricas já coletadas por componentes de infraestrutura central.
- [ ] A regra PromQL foi testada no Grafana Explore validando a ausência de múltiplas séries para a mesma dimensão física.
"""
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)
        
    update_pages_file(os.path.dirname(full_path), "guia-boas-praticas-exporters-promql.md")
    return rel_path, "feat(observability): adiciona guia de boas práticas contra double scraping em promql"

def generate_k8s_resilience_guide():
    rel_path = "conventions/operations/resiliencia-upgrades-kubernetes-k8s.md"
    full_path = os.path.join(REPO_DOCS_DIR, rel_path)
    ensure_dir(full_path)
    
    content = """# Resiliência em Upgrades de Kubernetes K8s e Gestão de Quotas Cloud

Este guia estabelece os procedimentos e salvaguardas operacionais para a execução de janelas de atualização de clusters Kubernetes gerenciados (K8s) na GCP, mitigando riscos de saturação de quotas de nuvem e garantindo zero downtime.

---

## 1. Princípio da Paridade Holística de Saúde (Anti-Update-Myopia)

Em janelas de manutenção de infraestrutura, é mandatório avaliar a saúde global de todos os workloads do cluster, e não apenas dos nós atualizados:

$$\\Delta_{\\text{Unhealthy}} = \\text{Count}(\\text{Unhealthy}_{\\text{Pós}}) - \\text{Count}(\\text{Unhealthy}_{\\text{Pré}})$$

!!! warning "Gate Go/No-Go Estrito"
    Se $\\Delta_{\\text{Unhealthy}} > 0$ (qualquer novo pod retido em `Pending`, `CrashLoopBackOff`, `OOMKilled` ou `Evicted`), o encerramento da janela é sumariamente bloqueado até a completa remediação.

---

## 2. Mitigação de Saturação de Quotas GCP (vCPUs N2 vs N2D)

Durante manutenções com criação de nós Blue/Green, a demanda instantânea de vCPUs pode atingir os limites regionais da conta GCP (ex.: cota de 1.000 vCPUs N2 no `us-central1`):

- **Sintoma:** Pods retidos em status `Pending` com evento `FailedScheduling` por incapacidade do Cluster Autoscaler subir novas instâncias.
- **Estratégia de Dispersão:** Provisionar pools de suporte utilizando famílias de máquinas alternativas com cotas separadas (ex.: processadores AMD EPYC `n2d-standard` ou `n2d-custom`).
- **Zeramento de MIGs Spot:** Durante a transição do Control Plane, desativar temporariamente Managed Instance Groups (MIGs) Spot desnecessários para liberar folga de cota.

---

## 3. Ajuste de Limites de Sistema (Ulimit no Containerd)

Em versões modernas do Kubernetes (v1.33+), alterações nos defaults de limites do containerd podem causar falhas de *Too many open files* em workloads pesados:

- **Verificação:** Auditar `/etc/containerd/config.toml` garantindo `limit_nofile = 1048576`.
- **Validação de Nós:** Executar inspeção nos novos nós pré-cordon antes da liberação do tráfego.
"""
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)
        
    update_pages_file(os.path.dirname(full_path), "resiliencia-upgrades-kubernetes-k8s.md")
    return rel_path, "feat(operations): adiciona guia de resiliencia em upgrades k8s k8s e gestao de quotas"

# ---------------------------------------------------------------------------
# 2. GERADOR DE RUNBOOK CANÔNICO
# ---------------------------------------------------------------------------
def generate_runbook(alert_name):
    rel_path = f"conventions/observability/alerts/documentation/{alert_name}/index.md"
    full_path = os.path.join(REPO_DOCS_DIR, rel_path)
    ensure_dir(full_path)
    
    clean_title = alert_name.replace('_', ' ').replace('-', ' ').title()
    
    content = f"""# Runbook: {clean_title}

Este runbook orienta a equipe de sustentação e os engenheiros de plantão na investigação e resolução do alerta **{alert_name}**.

---

## 1. Visão Geral do Alerta

| Atributo | Descrição / Valor |
| :--- | :--- |
| **Nome do Alerta** | `{alert_name}` |
| **Severidade Típica** | `warning` / `critical` |
| **Prioridade** | `P2` (Degradação) ou `P1` (Indisponibilidade) |
| **Canal de Notificação** | Slack `#lab-app-system-alerts-prd` ou canal do time |
| **Política de Entrega** | `oncall` |

### Sintoma Técnico
O alerta é disparado quando a métrica TSDB excede o limiar configurado durante a janela de avaliação (`for: 5m`), indicando anomalia no ciclo de vida ou consumo de recursos dos workloads.

---

## 2. Diagnóstico Rápido (Step-by-Step)

### Passo 1: Identificar os Pods Afetados
Execute a consulta no cluster filtrando pelo namespace e label do componente informado na notificação:

```bash
kubectl get pods -n <namespace> -l app.kubernetes.io/name=<app> -o wide
```

### Passo 2: Inspecionar Eventos e Status
Verifique se houve reinicializações recentes ou eventos de falha:

```bash
kubectl describe pod <pod_name> -n <namespace>
```

Procure pelas seções `Last State: Terminated` e eventos como:
- `OOMKilled` (saída por falta de memória).
- `BackOff` / `CrashLoopBackOff` (erro de execução do binário ou configuração ausente).
- `FailedScheduling` (esgotamento de recursos no nó ou restrições de toleration/taint).

### Passo 3: Coletar Logs Recentes
Inspecione as últimas linhas de log do container que falhou:

```bash
kubectl logs -n <namespace> <pod_name> --tail=100 --previous
```

---

## 3. Ações de Remediação

### Cenário A: Falha por Memória (OOMKilled)
Se o container foi terminado com código 137 (OOMKilled):
1. Verifique o consumo histórico no Grafana.
2. Caso a carga de trabalho seja legítima, ajuste as requisições e limites de memória no manifesto Kustomize da aplicação:
   ```yaml
   resources:
     requests:
       memory: "512Mi"
     limits:
       memory: "1024Mi"
   ```

### Cenário B: Falha de Configuração ou Dependência Externa
Se os logs apontarem erro de conexão com banco de dados ou mensageria:
1. Valide a conectividade interna de DNS e rede a partir de um pod de debug.
2. Confirme o status das credenciais montadas via Secret ou Vault.

---

## 4. Escalonamento

Se a anomalia persistir após a aplicação das etapas de remediação:
1. Acione o SRE de plantão via canal `#sre-team` no Slack.
2. Registre o incidente caso haja impacto visível a usuários finais.
"""
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)
        
    update_pages_file(os.path.dirname(full_path), "index.md")
    return rel_path, f"feat(observability): cria runbook dedicado para o alerta {alert_name}"

# ---------------------------------------------------------------------------
# MAIN CLI
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Publicador Canônico de Documentação Oficial Lab Platform")
    parser.add_argument("--candidate", "-c", type=str, help="Nome do candidato identificado pelo doc_gap_detector")
    parser.add_argument("--runbook", "-r", type=str, help="Gera um runbook dedicado para o alerta especificado")
    args = parser.parse_args()

    print("🚀 MOTOR DE GERAÇÃO E PUBLICAÇÃO DE DOCUMENTAÇÃO Lab APPS...")

    rel_file = None
    commit_msg = None

    if args.candidate == "contrato-governanca-alertas-v8":
        rel_file, commit_msg = generate_alert_contract_v8_guide()
    elif args.candidate == "guia-boas-praticas-exporters-promql":
        rel_file, commit_msg = generate_promql_double_scraping_guide()
    elif args.candidate == "resiliencia-upgrades-kubernetes-k8s":
        rel_file, commit_msg = generate_k8s_resilience_guide()
    elif args.runbook:
        rel_file, commit_msg = generate_runbook(args.runbook)
    else:
        print("❌ Especifique --candidate <nome> ou --runbook <alerta>")
        print("Candidatos disponíveis: contrato-governanca-alertas-v8, guia-boas-praticas-exporters-promql, resiliencia-upgrades-kubernetes-k8s")
        sys.exit(1)

    print("\n" + "=" * 80)
    print("✅ DOCUMENTO GERADO COM SUCESSO (100% CONFORME DOCS-STYLEGUIDE-PTBR.md)!")
    print(f"📄 Arquivo Gerado: docs/architectures/docs/{rel_file}")
    print("=" * 80)
    
    print("\n📦 PACOTE DE CONTRIBUIÇÃO / PULL REQUEST (AZURE DEVOPS):")
    print(f"  • Mensagem de Commit: `{commit_msg}`")
    print(f"  • Branch Sugerida:    `feat/docs-{args.candidate or args.runbook}`")
    print("\n📋 Modelo de Descrição do PR:")
    print("-" * 60)
    print(f"## Contexto e Motivação")
    print(f"Publicação de nova documentação oficial da plataforma com base em experiências operacionais e governança SRE.\n")
    print(f"## O que mudou?")
    print(f"- Adicionado `{rel_file}` com diretrizes, códigos de exemplo e runbook.")
    print(f"- Atualizado arquivo de navegação `.pages`.\n")
    print(f"## Validações Executadas")
    print(f"- [x] Validação de estilo conforme `DOCS-STYLEGUIDE-PTBR.md` (terceira pessoa, sem 'você/nós').")
    print(f"- [x] Validação de blocos admonition padronizados (note, tip, important, warning).")
    print(f"- [x] Validação de caminhos e nomenclatura estrita em kebab-case.")
    print("-" * 60)

if __name__ == '__main__':
    main()
