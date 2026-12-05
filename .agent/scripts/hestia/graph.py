import json
import logging
from pathlib import Path

try:
    import networkx as nx
    NETWORKX_AVAILABLE = True
except ImportError:
    NETWORKX_AVAILABLE = False

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class OperationalGraph:
    def __init__(self, workspace_root: Path):
        self.workspace_root = workspace_root
        self.graph_file = self.workspace_root / ".agent" / "data" / "hestia_graph.json"
        
        if NETWORKX_AVAILABLE:
            self.G = nx.DiGraph()
            self._load_graph()
        else:
            logging.warning("NetworkX not found. Running in MOCK Mode.")

    def _load_graph(self):
        """Carrega o grafo salvo do disco, se existir"""
        if self.graph_file.exists():
            try:
                with open(self.graph_file, 'r') as f:
                    data = json.load(f)
                    self.G = nx.node_link_graph(data)
            except Exception as e:
                logging.error(f"Failed to load graph: {e}")

    def _save_graph(self):
        """Salva o estado atual do grafo no disco"""
        if NETWORKX_AVAILABLE:
            self.graph_file.parent.mkdir(parents=True, exist_ok=True)
            data = nx.node_link_data(self.G)
            with open(self.graph_file, 'w') as f:
                json.dump(data, f, indent=2)

    def add_relation(self, source: str, source_type: str, target: str, target_type: str, relation: str):
        """Adiciona um nó e aresta ao grafo operacional"""
        if not NETWORKX_AVAILABLE:
            logging.info(f"[MOCK] Added relation: {source} ({source_type}) -[{relation}]-> {target} ({target_type})")
            return
            
        self.G.add_node(source, type=source_type)
        self.G.add_node(target, type=target_type)
        self.G.add_edge(source, target, relation=relation)
        self._save_graph()
        logging.info(f"Graph relation added: {source} -> {target}")

    def get_impact(self, node_id: str):
        """Calcula o 'Blast Radius' (impacto) a partir de um componente"""
        if not NETWORKX_AVAILABLE:
            return {"node": node_id, "impact_radius": ["[MOCK] lab-app-system", "[MOCK] api-gateway"]}
            
        if node_id not in self.G:
            return {"error": f"Node '{node_id}' not found in the graph."}
            
        # Pega todos os nós alcançáveis a partir deste (sucessores)
        descendants = list(nx.descendants(self.G, node_id))
        return {
            "node": node_id,
            "blast_radius": descendants
        }

    def get_lineage(self, node_id: str):
        """Retorna as dependências de um componente"""
        if not NETWORKX_AVAILABLE:
            return {"node": node_id, "dependencies": ["[MOCK] RabbitMQ", "[MOCK] Redis"]}
            
        if node_id not in self.G:
            return {"error": f"Node '{node_id}' not found in the graph."}
            
        # Pega todos os nós que afetam este (predecessores)
        ancestors = list(nx.ancestors(self.G, node_id))
        return {
            "node": node_id,
            "lineage": ancestors
        }
