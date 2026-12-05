"""
brain_dissector.py - Antigravity OS Live Brain Dissector
Parser em tempo real de sessões do Antigravity OS.
Lê o transcript.jsonl ao vivo e separa cirurgicamente a resposta técnica limpa
dos relatórios de governança (Tokens, I/O Lineage, Git Version, Dark Matter e Diário).
"""

import os
import re
import json
import glob
from typing import Dict, Any, List, Optional
from .command_guard import CommandGuard

class BrainDissector:
    @staticmethod
    def get_latest_conversation() -> Optional[Dict[str, Any]]:
        """
        Descobre a conversa mais recente ativa nos diretórios brain.
        """
        paths = [
            os.path.expanduser("~/.gemini/antigravity/brain/*"),
            os.path.expanduser("~/.gemini/antigravity-ide/brain/*")
        ]
        
        candidates = []
        for pattern in paths:
            for cdir in glob.glob(pattern):
                tpath = os.path.join(cdir, ".system_generated", "logs", "transcript.jsonl")
                if os.path.exists(tpath):
                    try:
                        mtime = os.path.getmtime(tpath)
                        candidates.append((mtime, cdir, tpath, os.path.basename(cdir)))
                    except Exception:
                        pass

        if not candidates:
            return None

        candidates.sort(key=lambda x: x[0], reverse=True)
        latest = candidates[0]
        return {
            "conversation_id": latest[3],
            "dir": latest[1],
            "transcript_path": latest[2],
            "last_modified": latest[0]
        }

    @staticmethod
    def dissect_message(text: str) -> Dict[str, Any]:
        """
        Fatia uma resposta do Zeus em núcleo limpo e blocos especializados de governança.
        """
        if not text:
            return {
                "clean_content": "",
                "governance": {},
                "commands": []
            }

        clean_text = text
        governance = {
            "token_audit": None,
            "curious_block": None,
            "version_card": None,
            "io_trace": [],
            "learning_note": None
        }

        # 1. Extração do Token Audit (> [!TIP] ... Context Efficiency & Token Audit)
        token_match = re.search(
            r">\s*\[!TIP\]\s*\n>\s*\*\*Context Efficiency & Token Audit\*\*.*?(?=(\n\n|$|\n#))",
            clean_text,
            re.DOTALL | re.IGNORECASE
        )
        if token_match:
            raw_token = token_match.group(0)
            clean_text = clean_text.replace(raw_token, "")
            
            # Parse dos atributos
            audit_data = {}
            for line in raw_token.split("\n"):
                if "Contexto Bruto Elegível:" in line:
                    audit_data["raw_context"] = line.split(":", 1)[1].strip()
                elif "Contexto Recuperado:" in line:
                    audit_data["retrieved_context"] = line.split(":", 1)[1].strip()
                elif "Redução de Contexto" in line:
                    audit_data["reduction"] = line.split(":", 1)[1].strip()
                elif "LLM Input Tokens:" in line:
                    audit_data["input_tokens"] = line.split(":", 1)[1].strip()
                elif "LLM Output Tokens:" in line:
                    audit_data["output_tokens"] = line.split(":", 1)[1].strip()
                elif "Modelo Ativo:" in line:
                    audit_data["active_model"] = line.split(":", 1)[1].strip()
                elif "Quality Invariant:" in line:
                    audit_data["quality"] = line.split(":", 1)[1].strip()
                elif "Token Accounting Status:" in line:
                    audit_data["status"] = line.split(":", 1)[1].strip()
            
            governance["token_audit"] = audit_data

        # 2. Extração do Modo Zeus Curioso (### 🧐 MODO ZEUS CURIOSO)
        curious_match = re.search(
            r"(###\s*🧐\s*MODO ZEUS CURIOSO[^\n]*\n)(.*?)((?=\n###|\n> \[!TIP\]|$))",
            clean_text,
            re.DOTALL | re.IGNORECASE
        )
        if curious_match:
            raw_curious = curious_match.group(0)
            clean_text = clean_text.replace(raw_curious, "")
            
            # Tenta extrair linhas da tabela
            rows = []
            table_lines = [l.strip() for l in raw_curious.split("\n") if l.strip().startswith("|") and not l.strip().startswith("| #") and not ":-" in l]
            for tl in table_lines:
                cols = [c.strip() for c in tl.split("|")[1:-1]]
                if len(cols) >= 4:
                    rows.append({
                        "id": cols[0],
                        "vector": cols[1],
                        "query": cols[2],
                        "gap": cols[3],
                        "discovery_action": cols[4] if len(cols) > 4 else ""
                    })
            governance["curious_block"] = {
                "raw": raw_curious.strip(),
                "rows": rows
            }

        # 3. Extração da Trilha de I/O (### 📂 TRILHA DE I/O DA INTERAÇÃO)
        io_match = re.search(
            r"(###\s*📂\s*TRILHA DE I/O[^\n]*\n)(.*?)((?=\n###|\n> \[!TIP\]|$))",
            clean_text,
            re.DOTALL | re.IGNORECASE
        )
        if io_match:
            raw_io = io_match.group(0)
            clean_text = clean_text.replace(raw_io, "")
            
            io_rows = []
            table_lines = [l.strip() for l in raw_io.split("\n") if l.strip().startswith("|") and not l.strip().startswith("| Operação") and not ":-" in l]
            for tl in table_lines:
                cols = [c.strip() for c in tl.split("|")[1:-1]]
                if len(cols) >= 5:
                    io_rows.append({
                        "operation": cols[0],
                        "resource": cols[1],
                        "agent": cols[2],
                        "requester": cols[3],
                        "finding": cols[4]
                    })
            governance["io_trace"] = io_rows

        # 4. Extração da Nota de Aprendizado (### 🧠 NOTA DE APRENDIZADO DA INTERAÇÃO)
        learning_match = re.search(
            r"(###\s*🧠\s*NOTA DE APRENDIZADO[^\n]*\n)(.*?)((?=\n###|\n> \[!TIP\]|$))",
            clean_text,
            re.DOTALL | re.IGNORECASE
        )
        if learning_match:
            raw_learning = learning_match.group(0)
            clean_text = clean_text.replace(raw_learning, "")
            governance["learning_note"] = raw_learning.strip()

        # 5. Extração do System Version Card (### 🏷️ SYSTEM VERSION CARD)
        version_match = re.search(
            r"(###\s*(🏷️|🔄)\s*SYSTEM VERSION CARD[^\n]*\n)(.*?)((?=\n###|\n> \[!TIP\]|$))",
            clean_text,
            re.DOTALL | re.IGNORECASE
        )
        if version_match:
            raw_ver = version_match.group(0)
            clean_text = clean_text.replace(raw_ver, "")
            governance["version_card"] = raw_ver.strip()

        # 6. Extração de Comandos para o Console Air-Gapped
        commands = []
        code_blocks = re.findall(r"```(bash|sh|zsh|kubectl)?\n(.*?)```", text, re.DOTALL)
        for lang, code in code_blocks:
            lines = [l.strip() for l in code.strip().split("\n") if l.strip() and not l.strip().startswith("#")]
            for l in lines:
                if any(k in l for k in ["kubectl", "kubectl", "kubectl", "kubectl", "git", "python", "curl", "grep", "docker"]):
                    classification = CommandGuard.classify(l)
                    commands.append({
                        "command": l,
                        "classification": classification
                    })

        return {
            "clean_content": clean_text.strip(),
            "governance": governance,
            "commands": commands
        }

    @staticmethod
    def get_conversation_stream(conv_id: Optional[str] = None, limit: int = 50) -> Dict[str, Any]:
        """
        Retorna a lista estruturada de mensagens da conversa informada (ou da mais recente).
        """
        info = None
        if conv_id:
            for base in ["~/.gemini/antigravity/brain", "~/.gemini/antigravity-ide/brain"]:
                cdir = os.path.expanduser(os.path.join(base, conv_id))
                tpath = os.path.join(cdir, ".system_generated", "logs", "transcript.jsonl")
                if os.path.exists(tpath):
                    info = {
                        "conversation_id": conv_id,
                        "dir": cdir,
                        "transcript_path": tpath,
                        "last_modified": os.path.getmtime(tpath)
                    }
                    break
        
        if not info:
            info = BrainDissector.get_latest_conversation()

        if not info or not os.path.exists(info["transcript_path"]):
            return {
                "active": False,
                "conversation_id": None,
                "messages": []
            }

        messages = []
        try:
            with open(info["transcript_path"], "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    if not line.strip():
                        continue
                    try:
                        step = json.loads(line)
                        src = step.get("source", "")
                        stype = step.get("type", "")
                        content = step.get("content", "")

                        if src == "USER_EXPLICIT" or stype == "USER_INPUT":
                            # Ignora eventos puramente internos de compactação de contexto
                            if "<CONTEXT_SUMMARY>" in str(content) and "<USER_REQUEST>" not in str(content):
                                continue
                            # Limpa tags de metadata
                            user_text = re.sub(r"<CONTEXT_SUMMARY>.*?</CONTEXT_SUMMARY>", "", str(content), flags=re.DOTALL)
                            user_text = re.sub(r"<USER_REQUEST>(.*?)</USER_REQUEST>", r"\1", user_text, flags=re.DOTALL)
                            user_text = re.sub(r"<ADDITIONAL_METADATA>.*?</ADDITIONAL_METADATA>", "", user_text, flags=re.DOTALL)
                            user_text = re.sub(r"<USER_SETTINGS_CHANGE>.*?</USER_SETTINGS_CHANGE>", "", user_text, flags=re.DOTALL)
                            cleaned_user = user_text.strip()
                            if not cleaned_user:
                                continue
                            messages.append({
                                "role": "user",
                                "author": "👤 Marcelo Breda (via IDE)",
                                "origin": "IDE",
                                "raw_step": step.get("step_index"),
                                "timestamp": step.get("created_at"),
                                "content": cleaned_user
                            })
                        elif src == "MODEL" and stype == "PLANNER_RESPONSE":
                            if not str(content).strip():
                                continue
                            dissected = BrainDissector.dissect_message(str(content))
                            if not dissected["clean_content"].strip():
                                continue
                            messages.append({
                                "role": "assistant",
                                "author": "⚡ Zeus (via IDE)",
                                "origin": "IDE",
                                "raw_step": step.get("step_index"),
                                "timestamp": step.get("created_at"),
                                "clean_content": dissected["clean_content"],
                                "governance": dissected["governance"],
                                "commands": dissected["commands"],
                                "full_content": str(content)
                            })
                    except Exception:
                        continue
        except Exception as e:
            return {
                "active": False,
                "error": str(e),
                "conversation_id": info["conversation_id"],
                "messages": []
            }

        # 2. Carrega mensagens originadas diretamente no portal (se existirem)
        portal_history_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "portal_chat_history.jsonl"))
        if os.path.exists(portal_history_file):
            try:
                with open(portal_history_file, "r", encoding="utf-8", errors="ignore") as pf:
                    for pline in pf:
                        if pline.strip():
                            pmsg = json.loads(pline)
                            if "origin" not in pmsg:
                                pmsg["origin"] = "PORTAL"
                            messages.append(pmsg)
            except Exception:
                pass

        # Pega as últimas mensagens válidas
        messages = messages[-limit:]

        return {
            "active": True,
            "conversation_id": info["conversation_id"],
            "total_messages": len(messages),
            "messages": messages,
            "last_modified": info["last_modified"]
        }

