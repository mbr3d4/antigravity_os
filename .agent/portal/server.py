"""
server.py - Antigravity OS Olympus Web Cockpit Master Server
Servidor HTTP leve, nativo em Python Standard Library (Zero dependências pip, R$ 0,00).
Expõe APIs REST e serve a interface gráfica baseada nos Design Tokens do PO-UI / Lab Platform.
"""

import os
import sys
import json
import mimetypes
from typing import Any
from urllib.parse import urlparse, parse_qs
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

# Importação dos módulos de backend
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from backend.brain_dissector import BrainDissector
from backend.command_guard import CommandGuard
from backend.workspace_service import WorkspaceService
from backend.cockpit_service import CockpitService
from backend.git_service import GitService
from backend.zeus_responder import ZeusResponder

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend")
PORT = 8765

class OlympusRequestHandler(BaseHTTPRequestHandler):
    def _set_headers(self, status: int = 200, content_type: str = "application/json"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        self.end_headers()

    def do_OPTIONS(self):
        self._set_headers(204)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        # 1. Roteamento de Arquivos Estáticos (Frontend)
        if path == "/" or path == "/index.html":
            self._serve_file(os.path.join(FRONTEND_DIR, "index.html"), "text/html; charset=utf-8")
            return

        if path.startswith("/assets/"):
            rel_path = path[len("/assets/"):]
            file_path = os.path.join(FRONTEND_DIR, "assets", rel_path)
            # Prevenção de Path Traversal
            if not os.path.abspath(file_path).startswith(os.path.abspath(FRONTEND_DIR)):
                self._send_json({"error": "Acesso não autorizado"}, 403)
                return
            
            if os.path.exists(file_path) and not os.path.isdir(file_path):
                mime, _ = mimetypes.guess_type(file_path)
                self._serve_file(file_path, mime or "application/octet-stream")
                return
            else:
                self._send_json({"error": "Arquivo não encontrado"}, 404)
                return

        # 2. APIs REST - Brain & Conversas
        if path == "/api/v1/health":
            self._send_json({
                "status": "ONLINE",
                "system": "Antigravity OS Olympus Web Cockpit",
                "version": "2.0.0",
                "port": PORT
            })
            return

        if path == "/api/v1/overview":
            overview_data = WorkspaceService.get_overview_data()
            self._send_json(overview_data)
            return

        if path == "/api/v1/agents/runtime":
            agents_runtime = WorkspaceService.get_agents_runtime()
            self._send_json(agents_runtime)
            return

        if path == "/api/v1/workflows":
            workflows = WorkspaceService.get_workflows()
            self._send_json(workflows)
            return

        if path == "/api/v1/policies":
            policies = WorkspaceService.get_policies()
            self._send_json(policies)
            return

        if path == "/api/v1/telemetry/providers":
            providers = CockpitService.get_telemetry_providers()
            self._send_json(providers)
            return

        if path == "/api/v1/chat/stream":
            conv_id = query.get("conv_id", [None])[0]
            limit = int(query.get("limit", [50])[0])
            stream_data = BrainDissector.get_conversation_stream(conv_id=conv_id, limit=limit)
            self._send_json(stream_data)
            return

        # 3. APIs REST - Túneis e Cockpit K8s
        if path == "/api/v1/tunnels":
            tunnels = CockpitService.get_tunnels_status()
            self._send_json(tunnels)
            return

        if path == "/api/v1/cockpit/cluster":
            env = query.get("env", ["stg"])[0]
            cluster_data = CockpitService.get_cluster_snapshot(env=env)
            self._send_json(cluster_data)
            return

        # 4. APIs REST - Incidentes & RCA
        if path == "/api/v1/incidents":
            incidents = WorkspaceService.get_active_incidents()
            self._send_json(incidents)
            return

        if path.startswith("/api/v1/incidents/"):
            inc_id = path[len("/api/v1/incidents/"):]
            detail = WorkspaceService.get_incident_detail(inc_id)
            self._send_json(detail)
            return

        # 5. APIs REST - Git & Repositórios
        if path == "/api/v1/git/overview":
            overview = GitService.get_repo_overview()
            self._send_json(overview)
            return

        if path == "/api/v1/git/diff":
            fpath = query.get("path", [""])[0]
            diff_res = GitService.get_file_diff(fpath)
            self._send_json(diff_res)
            return

        # 6. APIs REST - CMDB & Dark Matter
        if path == "/api/v1/cmdb/people":
            q = query.get("q", [""])[0]
            people = WorkspaceService.get_cmdb_people(q)
            self._send_json(people)
            return

        if path == "/api/v1/cmdb/components":
            q = query.get("q", [""])[0]
            comps = WorkspaceService.get_cmdb_components(q)
            self._send_json(comps)
            return

        if path == "/api/v1/cmdb/dark-matter":
            graph = WorkspaceService.get_dark_matter_graph()
            self._send_json(graph)
            return

        # 7. APIs REST - Diário Obsidian & @chat
        if path == "/api/v1/journal/list":
            journals = WorkspaceService.get_journal_list()
            self._send_json(journals)
            return

        if path.startswith("/api/v1/journal/"):
            date_str = path[len("/api/v1/journal/"):]
            jdata = WorkspaceService.get_journal_content(date_str)
            self._send_json(jdata)
            return

        if path == "/api/v1/catalog/chats":
            q = query.get("q", [""])[0]
            chats = WorkspaceService.get_chat_catalog(q)
            self._send_json(chats)
            return

        # 8. APIs REST - Dicas do Olimpo & Aconselhamento Proativo
        if path == "/api/v1/advisories":
            try:
                import olympus_advisory
                adv_data = olympus_advisory.run_advisory()
                self._send_json(adv_data)
            except Exception as e:
                self._send_json({"error": str(e), "advisories": []}, 500)
            return

        if path == "/api/v1/feedback/ledger":
            ledger_file = os.path.join(WORKSPACE_ROOT, ".agent", "data", "learning", "feedback_ledger.jsonl")
            items = []
            if os.path.exists(ledger_file):
                with open(ledger_file, "r", encoding="utf-8") as f:
                    for line in f:
                        if line.strip():
                            try:
                                items.append(json.loads(line))
                            except Exception:
                                pass
            self._send_json({"count": len(items), "feedback": items[-50:]})
            return

        self._send_json({"error": "Endpoint não encontrado"}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
        try:
            body = json.loads(post_data) if post_data else {}
        except Exception:
            body = {}

        # 1. Envio de Mensagem / Prompt pelo Cockpit (Motor Ativo de Resposta + Ponte Reversa IDE)
        if path == "/api/v1/chat/send":
            msg = body.get("message", "")
            specialist = body.get("specialist", "Zeus")
            conv_id = body.get("conversation_id", "")
            now_dt = sys.modules.get("datetime", __import__("datetime")).datetime.now()
            now_iso = now_dt.isoformat()
            clock_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")
            
            data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
            os.makedirs(data_dir, exist_ok=True)

            # A. Salva mensagem do usuário no histórico do portal
            user_entry = {
                "id": f"USR-{int(now_dt.timestamp()*1000)}",
                "role": "user",
                "origin": "PORTAL",
                "author": "👤 Marcelo Breda (via Portal)",
                "content": msg,
                "timestamp": now_iso,
                "conversation_id": conv_id
            }

            # B. Gera resposta inteligente do Zeus / Especialista
            assistant_resp = ZeusResponder.generate_response(msg, specialist)
            assistant_entry = {
                "id": assistant_resp.get("id", f"AST-{int(now_dt.timestamp()*1000)}"),
                "role": "assistant",
                "origin": "PORTAL",
                "author": assistant_resp.get("author", "⚡ Zeus (Orquestrador Supremo — via Portal)"),
                "clean_content": assistant_resp.get("clean_content", ""),
                "governance": assistant_resp.get("governance", {}),
                "commands": assistant_resp.get("commands", []),
                "timestamp": assistant_resp.get("timestamp", now_iso),
                "conversation_id": conv_id
            }

            # C. Persiste ambas no portal_chat_history.jsonl
            history_file = os.path.join(data_dir, "portal_chat_history.jsonl")
            try:
                with open(history_file, "a", encoding="utf-8") as hf:
                    hf.write(json.dumps(user_entry, ensure_ascii=False) + "\n")
                    hf.write(json.dumps(assistant_entry, ensure_ascii=False) + "\n")
            except Exception:
                pass

            # D. Espelha na Ponte Reversa (docs/PORTAL_LIVE_CHAT.md) para visibilidade direta na IDE
            try:
                workspace_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
                bridge_md = os.path.join(workspace_root, "docs", "PORTAL_LIVE_CHAT.md")
                os.makedirs(os.path.dirname(bridge_md), exist_ok=True)
                if not os.path.exists(bridge_md):
                    with open(bridge_md, "w", encoding="utf-8") as bf:
                        bf.write("# 🌉 PONTE REVERSA: OLYMPUS WEB COCKPIT ⇄ ANTIGRAVITY IDE\n")
                        bf.write("> Histórico sincronizado em tempo real das interações originadas no Portal Web (`http://localhost:8765`).\n\n---\n\n")
                with open(bridge_md, "a", encoding="utf-8") as bf:
                    bf.write(f"### 🕒 [{clock_str}] Interação via Portal (`@{specialist}`)\n")
                    bf.write(f"- **👤 Marcelo Breda:** {msg}\n")
                    bf.write(f"- **🤖 {assistant_entry['author']}:** Respondido (`{assistant_entry['id']}`)\n\n---\n\n")
            except Exception:
                pass

            self._send_json({
                "success": True,
                "status": "ANSWERED",
                "user_message": user_entry,
                "assistant_response": assistant_entry
            })
            return

        # 1B. Limpar Histórico Local de Testes do Portal
        if path == "/api/v1/chat/clear-portal":
            data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
            history_file = os.path.join(data_dir, "portal_chat_history.jsonl")
            try:
                with open(history_file, "w", encoding="utf-8") as hf:
                    hf.write("")
            except Exception:
                pass
            self._send_json({"success": True, "cleared": True})
            return

        # 2. Classificação de Segurança de Comando
        if path == "/api/v1/command/classify":
            cmd = body.get("command", "")
            classification = CommandGuard.classify(cmd)
            self._send_json(classification)
            return

        # 2. Execução Segura (Estritamente Read-Only com Bloqueio Tier-0)
        if path == "/api/v1/command/execute-readonly":
            cmd = body.get("command", "")
            classification = CommandGuard.classify(cmd)

            # BARREIRA TIER-0: Bloqueio estrito de operações mutantes
            if not classification["allowed_auto_run"]:
                self._send_json({
                    "success": False,
                    "blocked": True,
                    "badge": "[ 🔴 TIER-0 HARD-BLOCK ]",
                    "error": "OPERAÇÃO MUTANTE/DESTRUTIVA BLOQUEADA PELO KERNEL. O SRE Humano deve executar manualmente no seu terminal air-gapped.",
                    "classification": classification
                }, 403)
                return

            result = CommandGuard.execute_read_only_command(cmd)
            self._send_json(result)
            return

        # 3. Registro Universal de Feedback (Dicas do Olimpo, Modo Curioso, Alertas)
        if path == "/api/v1/feedback":
            try:
                import record_feedback
                target_type = body.get("target_type", "advisory")
                target_id = body.get("target_id", "")
                action = body.get("action", "util")
                note = body.get("note", "Feedback via Olympus Web Cockpit")
                user = body.get("user", "marcelo")
                source = body.get("source", "PORTAL_COCKPIT")
                entry = record_feedback.record_feedback(
                    target_type=target_type,
                    target_id=target_id,
                    action=action,
                    note=note,
                    user=user,
                    source=source
                )
                self._send_json({"success": True, "entry": entry})
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, 500)
            return

        self._send_json({"error": "Endpoint POST não encontrado"}, 404)

    def _send_json(self, data: Any, status: int = 200):
        try:
            self._set_headers(status, "application/json; charset=utf-8")
            self.wfile.write(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"))
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _serve_file(self, filepath: str, content_type: str):
        try:
            with open(filepath, "rb") as f:
                content = f.read()
            self._set_headers(200, content_type)
            self.wfile.write(content)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:
            self._send_json({"error": f"Erro lendo arquivo: {str(e)}"}, 500)

    def log_message(self, format, *args):
        # Desativa logging poluidor no terminal (apenas erros são relevantes)
        pass

def run_server(port: int = PORT):
    server_address = ("127.0.0.1", port)
    httpd = ThreadingHTTPServer(server_address, OlympusRequestHandler)
    print(f"⚡ [Antigravity OS] Olympus Web Cockpit rodando em: http://localhost:{port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Servidor interrompido com sucesso.")
        httpd.server_close()

if __name__ == "__main__":
    p = PORT
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        p = int(sys.argv[1])
    run_server(p)
