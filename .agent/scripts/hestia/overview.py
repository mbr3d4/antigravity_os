import sys
from pathlib import Path
from hestia.catalog import AssetCatalog
from hestia.semantic import SemanticEngine
from hestia.graph import OperationalGraph

def generate_overview(node_name: str, catalog: AssetCatalog, semantic: SemanticEngine, graph: OperationalGraph):
    # 1. Obter dependências e impacto
    lineage_res = graph.get_lineage(node_name)
    impact_res = graph.get_impact(node_name)
    
    dependencies = lineage_res.get("lineage", [])
    if isinstance(dependencies, dict): dependencies = [] # Tratar erro
    blast_radius = impact_res.get("blast_radius", [])
    if isinstance(blast_radius, dict): blast_radius = []
    
    total_dependencies = len(dependencies) + len(blast_radius)
    
    # Extrair dependências críticas visuais (nós diretos de tecnologia)
    critical_deps = [d for d in dependencies + blast_radius if not d.startswith("DOC_") and not d.startswith("KI_") and d != "ecosystem" and d != "TruncatedContext"]
    critical_deps = list(set(critical_deps))
    
    # 2. Obter estatísticas do Catálogo
    all_assets = catalog.search_assets(node_name)
    
    counts = {
        "Runbooks": 0,
        "Postmortems": 0,
        "Dashboards": 0,
        "Alerts": 0,
        "Recording Rules": 0,
        "SLOs": 0,
        "Documentos": 0,
        "KIs": 0
    }
    
    recent_incidents = []
    related_artifacts = []
    
    for asset in all_assets:
        title = asset["title"].lower()
        path = asset["path"].lower()
        
        if "postmortem" in path or "postmortem" in title:
            counts["Postmortems"] += 1
            if len(recent_incidents) < 3:
                recent_incidents.append(asset["title"])
        elif "runbook" in path or "runbook" in title:
            counts["Runbooks"] += 1
            if len(related_artifacts) < 4:
                related_artifacts.append(f"[Runbook]\nhestia://runbook/{Path(asset['path']).stem}")
        elif "dashboard" in path:
            counts["Dashboards"] += 1
            if len(related_artifacts) < 6:
                related_artifacts.append(f"[Dashboard]\nhestia://dashboard/{Path(asset['path']).stem}")
        elif "alert" in path:
            counts["Alerts"] += 1
        elif "slo" in path:
            counts["SLOs"] += 1
        elif asset["type"] == "KI" or "ki" in title:
            counts["KIs"] += 1
        else:
            counts["Documentos"] += 1

    # 3. KIs Relevantes via Semântica
    semantic_res = semantic.search(node_name, top_k=3)
    relevant_kis = []
    if semantic_res and semantic_res.get("metadatas") and semantic_res["metadatas"][0]:
        for meta in semantic_res["metadatas"][0]:
            relevant_kis.append(f"KI:\n{meta.get('title', 'Unknown')}")

    # --- RENDERIZAÇÃO DO PAINEL ASCII ---
    print("═══════════════════════════════════")
    print("COMPONENTE")
    print(f"{node_name}")
    print("═══════════════════════════════════")
    print()
    print("Classificação:\nUnmapped (Update via CLI)")
    print()
    print("Criticidade:\nN/A")
    print()
    print("Owner:\nN/A")
    print()
    print("Status:\nAtivo")
    print()
    print(f"Dependências:\n{total_dependencies}")
    print()
    for k, v in counts.items():
        if v > 0:
            print(f"{k}:\n{v}\n")
    
    print("Última Revisão:\n2026-06-16")
    print("\n-----------------------------------\n")
    
    print("Artefatos Relacionados")
    for art in related_artifacts:
        print(f"{art}\n")
        
    print("-----------------------------------\n")
    
    print("Relacionamentos Críticos")
    print(f"{node_name}")
    for i, dep in enumerate(critical_deps):
        char = "└──" if i == len(critical_deps) - 1 else "├──"
        print(f"{char} {dep}")
        
    print("\n-----------------------------------\n")
    
    print("Conhecimento Relevante")
    for ki in relevant_kis:
        print(f"{ki}\n")
        
    print("-----------------------------------\n")
    
    print("Risco Operacional\n")
    print("Últimos Incidentes Relacionados:\n")
    if recent_incidents:
        for inc in recent_incidents:
            # Tentar extrair data e titulo
            inc = inc[:80] + "..." if len(inc) > 80 else inc
            parts = inc.split("_", 1)
            if len(parts) > 1 and parts[0].startswith("202"):
                print(f"{parts[0]}\n{parts[1].replace('_', ' ')}\n")
            else:
                print(f"{inc}\n")
    else:
        print("Nenhum incidente crítico documentado recentemente.\n")
