---
name: web-reverse-engineering
description: Metodologia e protocolos de Engenharia Reversa Web, dissecação de tráfego HAR, extração de contratos OpenAPI, Design Tokens e arquitetura Clean-Room.
tools: Read, Grep, Glob, web_recon_engine.py
---

# 🌐 Skill: Web Reverse Engineering & Clean-Room System Reconstruction

Esta skill define os protocolos cognitivos e operacionais de **Engenharia Reversa Web e Reconstrução de Sala Limpa (Clean-Room)** no ecossistema Antigravity OS.
Aplica-se primordialmente ao Agente **Daedalus** e atua em sincronia com o orquestrador **Zeus**.

---

## 🚫 The Red Lines (Limites Estritos & Compliance Legal)
1. **Regra de Ouro Clean-Room:** É TERMINANTEMENTE PROIBIDO copiar, colar ou distribuir código proprietário, minificado ou decompilado de terceiros. A engenharia reversa deve extrair exclusivamente:
   - Contratos funcionais (schemas JSON de entrada/saída).
   - Máquinas de estado e transições de tela.
   - Padrões ergonômicos e design tokens (paleta de cores, tipografia, grid).
2. **Zero Injeção / Zero Ataque:** As ferramentas atuam em modo puramente passivo de análise de tráfego (HAR/XHR) ou análise estática de bundles e documentações públicas.
3. **Isolamento de Credenciais:** Nenhum token, cookie de sessão, senha ou dado sensível capturado em dumps de rede pode ser commitado ou persistido no repositório.

---

## 🔬 Os 4 Pilares da Engenharia Reversa Web

### 1. Ingestão de Telemetria e Contratos (HAR / XHR Reverse Engineering)
- Ingestão de arquivos `.har` gerados pela aba Network dos navegadores.
- Mapeamento determinístico de endpoints: método HTTP (`GET`, `POST`, `PUT`, `DELETE`), path parametrizado, query params.
- Inferência de schema de dados (Payloads enviados e Respostas JSON) para geração de especificações **OpenAPI 3.0 / Swagger**.
- Detecção de fluxos de autenticação (OAuth2, Bearer JWT, Cookie-based, CSRF tokens).

### 2. Extração Forense de Design System & UI
- Extração de tokens de design a partir do DOM renderizado e stylesheets:
  - Paleta cromática (Background, Surface, Primary, Success, Warning, Danger).
  - Tipografia (família de fontes, scale hierárquico, line-height, font-weights).
  - Espaçamentos e grid (padding, margins, gap, container widths).
  - Formas (border-radius, box-shadows, borders).
- Decomposição hierárquica em componentes atômicos (Button, Input, Table, Modal, Badge, Stepper, Card).

### 3. Desconstrução de Lógica e Rotas (Bundle & AST Recon)
- Análise de bundles JavaScript (Webpack, Vite, Rollup, Turbopack).
- Detecção e download automatizado de Source Maps públicos (`.js.map`) quando expostos no ambiente.
- Mapeamento da árvore de roteamento (`/dashboard`, `/settings`, `/incidents/:id`).
- Identificação de bibliotecas de validação (Zod, Yup) e gerenciamento de estado (Redux, Zustand, NgRx).

### 4. Mapeamento de User Journeys & Máquinas de Estado
- Identificação do ciclo de vida das entidades centrais.
- Mapeamento dos 4 estados de tela obrigatórios:
  - *Empty State:* Como a tela se comporta sem dados.
  - *Loading State:* Skeletons ou spinners utilizados.
  - *Error State:* Feedback de falha ou validação.
  - *Success State:* Toast notifications ou redirecionamentos.

---

## 🛠️ Tooling & Scripts Associados
- `python3 .agent/scripts/web_recon_engine.py --har <arquivo.har> --output <openapi.yaml>`
- `python3 .agent/scripts/web_recon_engine.py --tokens <url_ou_css> --output <tokens.json>`
- `python3 .agent/scripts/web_recon_engine.py --scaffold-angular --spec <spec.json>`
