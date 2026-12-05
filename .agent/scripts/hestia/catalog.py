import sqlite3
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class AssetCatalog:
    def __init__(self, workspace_root: Path):
        self.workspace_root = workspace_root
        self.db_path = self.workspace_root / ".agent" / "data" / "hestia_catalog.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(str(self.db_path))

    def _init_db(self):
        """Inicializa o schema do banco de dados SQLite"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS assets (
                    id TEXT PRIMARY KEY,
                    type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    path TEXT NOT NULL,
                    summary TEXT,
                    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            
    def ingest_asset(self, asset_id: str, asset_type: str, title: str, path: str, summary: str = ""):
        """Adiciona ou atualiza um ativo no catálogo"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO assets (id, type, title, path, summary)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    type=excluded.type,
                    title=excluded.title,
                    path=excluded.path,
                    summary=excluded.summary,
                    ingested_at=CURRENT_TIMESTAMP
            ''', (asset_id, asset_type, title, path, summary))
            conn.commit()
            logging.info(f"Asset ingested to Catalog: [{asset_type}] {title}")

    def list_assets(self, asset_type: str = None):
        """Lista os ativos catalogados"""
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            if asset_type:
                cursor.execute('SELECT * FROM assets WHERE type = ?', (asset_type,))
            else:
                cursor.execute('SELECT * FROM assets')
            return [dict(row) for row in cursor.fetchall()]

    def search_assets(self, keyword: str):
        """Busca básica no SQLite por keyword no titulo ou resumo"""
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            query = f"%{keyword}%"
            cursor.execute('SELECT * FROM assets WHERE title LIKE ? OR summary LIKE ?', (query, query))
            return [dict(row) for row in cursor.fetchall()]
