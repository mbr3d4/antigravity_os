# Padrões Premium de Engenharia JSON (Grafana v10+)

Este documento define os padrões técnicos obrigatórios para a geração de JSON de dashboards de alta qualidade. Foram extraídos e consolidados a partir de implementações reais em produção.

## 1. Variável de Datasource (Portabilidade Obrigatória)

Todo dashboard DEVE possuir uma variável do tipo `datasource` com `hide: 2` (invisível para o usuário). Isso garante portabilidade entre ambientes sem erros de importação.

```json
{
  "current": {
    "selected": true,
    "text": "default",
    "value": "default"
  },
  "hide": 2,
  "includeAll": false,
  "multi": false,
  "name": "datasource",
  "options": [],
  "query": "prometheus",
  "queryValue": "",
  "refresh": 1,
  "regex": "",
  "skipUrlSync": false,
  "type": "datasource"
}
```

**Regra Crítica:** Todos os painéis e variáveis subsequentes DEVEM referenciar `"uid": "${datasource}"` em vez de UIDs fixos como `"uid": "prometheus"`. UIDs fixos causam o erro `Datasource not found` ao importar em outro ambiente.

## 2. Variável de Namespace (Query Builder Format)

Para compatibilidade com Grafana v9.5+ (Query Builder UI), a variável de namespace deve usar o formato de objeto estruturado no campo `query`:

```json
{
  "datasource": {
    "type": "prometheus",
    "uid": "${datasource}"
  },
  "definition": "label_values(kube_pod_info, namespace)",
  "hide": 0,
  "includeAll": true,
  "label": "Namespace",
  "multi": true,
  "name": "namespace",
  "options": [],
  "query": {
    "qryType": 1,
    "query": "label_values(kube_pod_info, namespace)",
    "refId": "PrometheusVariableQueryEditor-VariableQuery"
  },
  "refresh": 2,
  "sort": 1,
  "type": "query"
}
```

**Alerta de Compatibilidade:** O formato legacy `"query": "label_values(kube_pod_info, namespace)"` (string simples) causa o erro `Failed to upgrade legacy queries` em versões recentes do Grafana. Sempre use o formato de objeto mostrado acima.

## 3. Tabela Rica (Padrão Enterprise)

Tabelas analíticas devem possuir obrigatoriamente:

### 3.1. Colunas Renomeadas (PT-BR)
```json
{
  "matcher": { "id": "byName", "options": "namespace" },
  "properties": [
    { "id": "displayName", "value": "Namespace" },
    { "id": "custom.width", "value": 180 }
  ]
}
```

### 3.2. Colunas Técnicas Ocultas
Colunas como `Value`, `Time`, `__name__` devem ser escondidas:
```json
{
  "matcher": { "id": "byName", "options": "Value" },
  "properties": [{ "id": "custom.hidden", "value": true }]
}
```

### 3.3. Cores Condicionais por Célula (Value Mappings)
Para colunas categóricas (ex: tipo de máquina, status, severity), usar `color-background` com `mappings`:
```json
{
  "matcher": { "id": "byName", "options": "tipo_maquina" },
  "properties": [
    {
      "id": "custom.cellOptions",
      "value": { "mode": "basic", "type": "color-background" }
    },
    {
      "id": "mappings",
      "value": [
        {
          "options": {
            "spot": { "color": "orange", "index": 0, "text": "Spot" },
            "dedicada": { "color": "blue", "index": 1, "text": "Dedicada" }
          },
          "type": "value"
        }
      ]
    }
  ]
}
```

### 3.4. Links Dinâmicos em Células
Cada coluna relevante deve possuir links contextuais usando `${__data.fields.<campo>}`:
```json
{
  "id": "links",
  "value": [
    {
      "targetBlank": true,
      "title": "Ver logs do pod ${__data.fields.pod}",
      "url": "/explore?orgId=1&left=..."
    }
  ]
}
```

### 3.5. Footer com Contagem
```json
"footer": {
  "countRows": true,
  "fields": "",
  "reducer": ["count"],
  "show": true
}
```

### 3.6. Colunas Filtráveis
```json
"custom": { "filterable": true }
```

## 4. Painéis Stat (Cards de KPI)

Painéis Stat devem usar `colorMode: "background_solid"` para impacto visual máximo. Cores devem ser fixas e semânticas:
- **Laranja:** Spot / Warning / Atenção
- **Azul:** Dedicada / Estável / Informacional
- **Verde:** Saudável / OK
- **Texto Neutro:** Totalizadores sem julgamento de valor

Sempre incluir `noValue: "0"` e um mapping para `null` para evitar painéis vazios:
```json
"mappings": [
  {
    "options": { "match": "null", "result": { "text": "0" } },
    "type": "special"
  }
]
```

## 5. Gráficos de Série Temporal (Tendência)

Para gráficos de evolução temporal, usar:
- `lineInterpolation: "smooth"` para curvas suaves
- `fillOpacity: 25` com `gradientMode: "opacity"` para efeito visual premium
- `lineWidth: 2` para legibilidade
- Legenda em modo `table` com calcs `["min", "max", "mean", "lastNotNull"]`
- Tooltip em modo `multi` com sort `desc`

## 6. Gauge (Indicadores de Risco)

Para métricas percentuais ou de risco, usar o painel Gauge com thresholds semânticos:
```json
"thresholds": {
  "mode": "absolute",
  "steps": [
    { "color": "green", "value": null },
    { "color": "yellow", "value": 50 },
    { "color": "orange", "value": 70 },
    { "color": "red", "value": 90 }
  ]
}
```

## 7. Rows (Organização Visual)

Todo dashboard com mais de 4 painéis DEVE usar Rows para organizar seções. Padrão de nomenclatura:
- `📊 Visão Geral` — KPIs e resumos
- `📈 Tendência Temporal` — Gráficos de evolução
- `📋 Detalhamento` — Tabelas analíticas
- `⚙️ Configuração` — Painéis técnicos/debug

## 8. Pie Charts (Donut)

Para gráficos de proporção, usar `pieType: "donut"` com:
- `displayLabels: ["percent", "name", "value"]`
- Legenda em modo `table` com placement `right`
- Cores fixas via overrides (nunca depender de palette-classic para categorias conhecidas)

## 9. Padrão de Cores Fixas (Override por Nome)

Para séries com nomes conhecidos e estáveis, SEMPRE usar overrides de cor fixa em vez de `palette-classic`:
```json
{
  "matcher": { "id": "byName", "options": "Spot" },
  "properties": [
    { "id": "color", "value": { "fixedColor": "orange", "mode": "fixed" } }
  ]
}
```
Isso garante que a cor não mude se a ordem das séries mudar.

## 10. Dashboard Links (Navegação Cruzada)

Todo dashboard deve possuir pelo menos um link do tipo `dashboards` filtrado por tag de domínio:
```json
{
  "asDropdown": true,
  "icon": "external link",
  "includeVars": true,
  "keepTime": true,
  "tags": ["domain:04-workloads-namespaces"],
  "targetBlank": true,
  "title": "Dashboards Relacionados",
  "type": "dashboards"
}
```
Os flags `includeVars: true` e `keepTime: true` garantem que o contexto (namespace, time range) seja preservado na navegação.

## 11. Data Links Interativos (Filtros Dinâmicos, Drill-down e Explore)

Para construir Dashboards dinâmicos e guiados, os painéis visuais (como Pie Charts, Bar Gauges, Stat e **Tabelas**) DEVEM possuir Data Links configurados em suas `fieldConfig`. Isso permite que o usuário interaja clicando nos gráficos ou nas linhas.

Existem três cenários principais de Data Links que devem ser adotados:

### 11.1. Atualização de Variáveis na Mesma Página (Filtros Dinâmicos)
Ao clicar em um segmento de um Pie Chart, numa barra de um Bar Gauge, ou em uma célula de Tabela, o dashboard recarrega aplicando filtros. Aponte a URL para o próprio dashboard usando variáveis internas (`${__dashboard.uid}`) e force os valores nas query strings (ex: `var-subject=${__series.name}` ou `var-subject=${__data.fields.subject}`).

```json
"links": [
  {
    "targetBlank": false,
    "title": "Filtrar por: ${__series.name}",
    "url": "/d/${__dashboard.uid}/${__dashboard.slug}?orgId=${__org.id}&var-privateChannel=${privateChannel}&var-priority=${__series.name}&var-category=All&var-subject=All"
  }
]
```
**Regras Críticas para Auto-Filtro:** 
- Preserve as variáveis de contexto global (ex: `var-privateChannel=${privateChannel}`).
- Atualize a variável alvo com o valor clicado (`var-priority=${__series.name}` ou `${__data.fields.coluna}`).
- Resete os filtros inferiores na hierarquia para `'All'`, garantindo a visão limpa.

### 11.2. Navegação Contextual Profunda (Drill-down para Outros Dashboards)
Ao clicar num painel de "Overview", leve o usuário para o "Detailed Dashboard" mantendo o contexto de escopo e tempo. Essa prática é **agnóstica** e deve ser aplicada a qualquer recurso (dentro ou fora do cluster: Pods, Nodes, Webhooks, Bancos de Dados, Filas, APIs Externas, etc.).

Exemplo genérico (ex: Do Overview Geral para o Detalhamento de um Recurso Específico):
```json
"links": [
  {
    "targetBlank": false,
    "title": "Analisar Detalhes: ${__data.fields.resource_name}",
    "url": "/d/resource-detail-id/resource-detail-dashboard?orgId=${__org.id}&var-resource=${__data.fields.resource_name}&${__url_time_range}"
  }
]
```
**Regras Críticas para Drill-down:**
- Utilize `${__data.fields.nome_do_campo}` em tabelas ou `${__series.name}` em séries temporais/bar gauges para capturar o valor alvo (seja ele um `webhook_id`, `pod_name`, `queue_name`, etc.).
- **SEMPRE** utilize a macro `${__url_time_range}` no final da URL para preservar a janela temporal selecionada na análise original para o dashboard destino.

### 11.3. Aprofundamento no Grafana Explore (Raw Queries)
Quando NÃO houver um dashboard detalhado para realizar o drill-down, leve o usuário diretamente para o modo **Explore** do Grafana, já montando a query PromQL para análise investigativa e passando os parâmetros de data.

```json
"links": [
  {
    "targetBlank": true,
    "title": "Investigar no Explorer",
    "url": "/explore?orgId=${__org.id}&left={\"datasource\":\"${datasource}\",\"queries\":[{\"expr\":\"sum(rate(minha_metrica{namespace=\\\"${__data.fields.namespace}\\\"}[5m]))\",\"refId\":\"A\"}],\"range\":{\"from\":\"${__from}\",\"to\":\"${__to}\"}}"
  }
]
```
**Regras Críticas para Explorer Links:**
- A URL deve apontar para `/explore`.
- Construa o estado da aba Explore encapsulado num payload JSON formatado na URL (parâmetro `left=`), injetando o UID dinâmico (`${datasource}`) e as macros temporais absolutas (`${__from}` e `${__to}`).
- O clique deve SEMPRE abrir numa nova aba (`"targetBlank": true`) para que o operador SRE não perca o dashboard de origem durante a investigação livre.

## 12. Padrão de Engenharia Modular e Montagem Desacoplada (Master Assembler)

Para mitigar limitações de tokens, sobrecarga cognitiva e riscos de travamento em dashboards extensos (>8-10 painéis), Argos DEVE estruturar o desenvolvimento em um ecossistema modular:

### 12.1. Estrutura Canônica de Diretórios
```text
<dashboard-name>-v2/
├── modules/
│   ├── base.py                 # Metadados globais, tags, links e variáveis com Query Builder
│   ├── row_overview.py         # Visão Executiva & Golden Signals (Stat cards e BarGauges)
│   ├── row_compute.py          # Recursos computacionais, tabelas analíticas e alocações
│   └── row_<secao>.py          # Submódulos adicionais dedicados por domínio/row
└── build_v2_dashboard.py       # Orquestrador com cálculo determinístico de gridPos e validação
```

### 12.2. Algoritmo Determinístico de gridPos (Zero Overlap)
No `build_v2_dashboard.py`, cada seção define coordenadas `y` relativas a zero. O master assembler calcula a translação vertical absoluta:
```python
current_y = 0
panel_id = 1
for section_name, panels in sections:
    section_start_y = current_y
    max_y_in_section = current_y
    for p in panels:
        p["id"] = panel_id
        panel_id += 1
        abs_y = section_start_y + p["gridPos"].get("y", 0)
        p["gridPos"]["y"] = abs_y
        bottom_y = abs_y + p["gridPos"]["h"]
        if bottom_y > max_y_in_section:
            max_y_in_section = bottom_y
        assembled_panels.append(p)
    current_y = max_y_in_section
```

### 12.3. Validação Automatizada de Schema & Portabilidade
Antes de persistir, o script DEVE validar:
1. Unicidade estrita de `id` em todos os painéis (`len(ids) == len(set(ids))`).
2. Ausência total de colisões no grid 2D (`x`, `y`, `w`, `h`).
3. Portabilidade absoluta (`"uid": "${datasource}"` em 100% dos painéis/targets Prometheus).
4. Geração paralela do ConfigMap Kubernetes (`.yaml`) com as anotações do sidecar.

