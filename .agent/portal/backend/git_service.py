"""
git_service.py - Antigravity OS Git Repositories & Visual Diff Service
Permite visualização de commits, status e diffs sem mutação de estado.
"""

import os
import subprocess
from typing import Dict, Any, List

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

class GitService:
    @staticmethod
    def _run_git(args: List[str], cwd: str = WORKSPACE) -> str:
        try:
            res = subprocess.run(
                ["git"] + args,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=5
            )
            return res.stdout.strip()
        except Exception:
            return ""

    @staticmethod
    def get_repo_overview() -> Dict[str, Any]:
        """
        Retorna visão geral do repositório mestre: branch, hash atual, status resumido e commits recentes.
        """
        branch = GitService._run_git(["rev-parse", "--abbrev-ref", "HEAD"])
        commit_hash = GitService._run_git(["rev-parse", "--short", "HEAD"])
        last_commit_msg = GitService._run_git(["log", "-1", "--pretty=%s"])
        status_raw = GitService._run_git(["status", "--short"])

        # Commits recentes
        log_raw = GitService._run_git(["log", "-n", "10", "--pretty=format:%h|%an|%ar|%s"])
        commits = []
        for line in log_raw.split("\n"):
            if "|" in line:
                parts = line.split("|", 3)
                commits.append({
                    "hash": parts[0],
                    "author": parts[1],
                    "time": parts[2],
                    "message": parts[3]
                })

        # Changed files
        changed_files = []
        for line in status_raw.split("\n"):
            if line.strip():
                state = line[:2].strip()
                path = line[3:].strip()
                changed_files.append({"state": state, "path": path})

        return {
            "branch": branch or "main",
            "commit_hash": commit_hash,
            "last_commit_msg": last_commit_msg,
            "total_changed": len(changed_files),
            "changed_files": changed_files,
            "recent_commits": commits
        }

    @staticmethod
    def get_file_diff(file_path: str) -> Dict[str, Any]:
        """
        Gera o diff unificado de um arquivo específico.
        """
        clean_path = file_path.strip().replace("..", "")
        diff_raw = GitService._run_git(["diff", clean_path])
        if not diff_raw:
            # Tenta diff staged
            diff_raw = GitService._run_git(["diff", "--staged", clean_path])
        return {
            "path": clean_path,
            "diff": diff_raw or "Nenhuma alteração detectada para este arquivo."
        }

