import os
from pathlib import Path

# Entidades chave para extração heurística (Grafo Operacional)
KNOWN_ENTITIES = [
    "RabbitMQ", "Ingress", "Kubernetes", "Grafana", "Prometheus", 
    "Alertmanager", "K8s", "Datadog", "Azure", "Nginx", "Harness",
    "PostgreSQL", "Redis", "Helm", "Kustomize", "Pipeline",
    "ETCD", "Cert-Manager"
]

# Diretórios que devem ser ignorados para evitar poluição (Ruído Epistemológico)
EXCLUDED_DIRS = {
    ".git", ".agent", "runs", "node_modules", "venv", "__pycache__", 
    "infra/devops/templates", "assets", "images"
}

# Extensões permitidas
ALLOWED_EXTENSIONS = {".md", ".txt"}

# Limite rígido para evitar estouro de tokens
MAX_CONTENT_LENGTH = 2000

class KnowledgeCurator:
    def __init__(self, workspace_root: Path):
        self.workspace_root = workspace_root

    def scan_directory(self, target_dir: Path):
        """Varre o diretório em busca de arquivos elegíveis para ingestão"""
        valid_files = []
        
        for root, dirs, files in os.walk(target_dir):
            # Filtra subdiretórios ignorados (modifica a lista in-place para o os.walk)
            dirs[:] = [d for d in dirs if d not in EXCLUDED_DIRS and not d.startswith('.')]
            
            for file in files:
                path = Path(root) / file
                if path.suffix.lower() in ALLOWED_EXTENSIONS:
                    valid_files.append(path)
                    
        return valid_files

    def process_file(self, file_path: Path):
        """Lê e extrai metadados heurísticos de um arquivo"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception:
            return None # Ignora arquivos binários mal formatados ou sem permissão

        if not content.strip():
            return None

        # Truncamento de segurança (Chunking)
        is_truncated = len(content) > MAX_CONTENT_LENGTH
        summary_content = content[:MAX_CONTENT_LENGTH].strip()

        # Heurística para o Título (primeira linha não vazia, ou nome do arquivo)
        lines = summary_content.split('\n')
        first_line = next((line.strip() for line in lines if line.strip()), file_path.stem)
        
        # Remove markdown chars do título
        title = first_line.lstrip('#').strip()
        if not title:
            title = file_path.stem

        # Extração de Entidades (Keyword matching simple case-insensitive)
        entities_found = set()
        content_lower = content.lower() # Busca no conteúdo total (ou no resumo)
        for entity in KNOWN_ENTITIES:
            if entity.lower() in content_lower:
                entities_found.add(entity)

        return {
            "id": f"DOC_{file_path.stem.replace(' ', '_')}_{hash(str(file_path)) % 10000}",
            "type": "Document",
            "title": title,
            "path": str(file_path.relative_to(self.workspace_root)),
            "summary": summary_content,
            "is_truncated": is_truncated,
            "entities": list(entities_found)
        }
