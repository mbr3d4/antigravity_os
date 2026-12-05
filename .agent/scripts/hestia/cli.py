import sys
import json
import argparse
from pathlib import Path
from hestia.auditor import run_audit, run_locate, WORKSPACE_ROOT
from hestia.catalog import AssetCatalog
from hestia.semantic import SemanticEngine
from hestia.graph import OperationalGraph
from hestia.curator import KnowledgeCurator
from hestia.overview import generate_overview

def setup_parsers():
    parser = argparse.ArgumentParser(description="Héstia v2 - Operational Knowledge Platform")
    subparsers = parser.add_subparsers(dest="command", help="Comandos disponíveis")

    # Comandos Legados (Workspace Auditor v1)
    subparsers.add_parser("audit", help="Audita a higiene da árvore de diretórios (v1)")
    locate_parser = subparsers.add_parser("locate", help="Encontra o diretório correto para um arquivo (v1)")
    locate_parser.add_argument("keyword", help="Palavra-chave (ex: roadmap, runbook, script)")

    # Novos Comandos (OKP v2)
    ingest_parser = subparsers.add_parser("ingest", help="Ingere um artefato manual no CMDB (Sandbox)")
    ingest_parser.add_argument("--id", required=True, help="ID único do artefato")
    ingest_parser.add_argument("--type", required=True, choices=["KI", "Dashboard", "Alert", "Runbook", "Document"], help="Tipo de artefato")
    ingest_parser.add_argument("--title", required=True, help="Título descritivo")
    ingest_parser.add_argument("--path", required=True, help="Caminho relativo para o arquivo")
    ingest_parser.add_argument("--summary", default="", help="Resumo do conteúdo para indexação semântica")

    mass_ingest_parser = subparsers.add_parser("mass-ingest", help="Varre pastas e ingere documentos com curadoria heurística")
    mass_ingest_parser.add_argument("--dir", default=".", help="Diretório alvo (relativo à raiz do workspace). Padrão: '.' (todas as pastas válidas)")

    overview_parser = subparsers.add_parser("overview", help="Painel Executivo: Conhecimento estruturado sobre um componente")
    overview_parser.add_argument("component", help="Nome do componente (ex: RabbitMQ)")

    search_parser = subparsers.add_parser("search", help="Busca semântica no conhecimento operacional")
    search_parser.add_argument("query", help="Texto natural para busca")
    
    impact_parser = subparsers.add_parser("impact", help="Calcula o raio de explosão (Blast Radius) de um componente")
    impact_parser.add_argument("node", help="ID do componente no grafo (ex: message-broker)")

    lineage_parser = subparsers.add_parser("lineage", help="Verifica as dependências de um componente")
    lineage_parser.add_argument("node", help="ID do componente no grafo")
    
    correlate_parser = subparsers.add_parser("correlate", help="Adiciona relação manual ao grafo")
    correlate_parser.add_argument("--source", required=True)
    correlate_parser.add_argument("--target", required=True)
    correlate_parser.add_argument("--relation", required=True)

    return parser

def main():
    parser = setup_parsers()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Inicialização preguiçosa dos módulos pesados da v2
    if args.command in ["ingest", "mass-ingest", "search", "impact", "lineage", "correlate", "overview"]:
        catalog = AssetCatalog(WORKSPACE_ROOT)
        semantic = SemanticEngine(WORKSPACE_ROOT)
        graph = OperationalGraph(WORKSPACE_ROOT)
        if args.command == "mass-ingest":
            curator = KnowledgeCurator(WORKSPACE_ROOT)

    # Roteamento de Comandos
    if args.command == "audit":
        run_audit()
        
    elif args.command == "locate":
        run_locate(args.keyword)
        
    elif args.command == "ingest":
        print(f"📦 Iniciando ingestão do artefato: {args.title}")
        catalog.ingest_asset(args.id, args.type, args.title, args.path, args.summary)
        
        # O texto para indexação semântica combina título e sumário
        text_content = f"{args.title}. {args.summary}"
        semantic.ingest_document(args.id, text_content, {"type": args.type, "title": args.title, "path": args.path})
        
        # Como Sandbox de Grafo, adicionamos apenas ele mesmo por ora
        graph.add_relation(args.id, args.type, "ecosystem", "Domain", "belongs_to")
        print("✅ Artefato ingerido com sucesso na Héstia OKP!")

    elif args.command == "mass-ingest":
        target = WORKSPACE_ROOT / args.dir
        print(f"📦 Iniciando Mass Ingest com Curadoria no diretório: {target}")
        files = curator.scan_directory(target)
        print(f"🔍 Encontrados {len(files)} arquivos elegíveis.")
        
        ingested_count = 0
        for file in files:
            metadata = curator.process_file(file)
            if not metadata:
                continue
                
            catalog.ingest_asset(metadata["id"], metadata["type"], metadata["title"], metadata["path"], metadata["summary"])
            
            text_content = f"{metadata['title']}. {metadata['summary']}"
            semantic.ingest_document(metadata["id"], text_content, {
                "type": metadata["type"], 
                "title": metadata["title"], 
                "path": metadata["path"],
                "truncated": metadata["is_truncated"]
            })
            
            graph.add_relation(metadata["id"], metadata["type"], "ecosystem", "Domain", "belongs_to")
            if metadata["is_truncated"]:
                graph.add_relation(metadata["id"], metadata["type"], "TruncatedContext", "Constraint", "has_constraint")
                
            for entity in metadata["entities"]:
                graph.add_relation(metadata["id"], metadata["type"], entity, "Component", "references")
                
            ingested_count += 1
            
        print(f"✅ Mass Ingest concluído! {ingested_count} artefatos ingeridos no CMDB.")

    elif args.command == "search":
        print(f"🔍 Busca Semântica: '{args.query}'")
        results = semantic.search(args.query)
        print(json.dumps(results, indent=2))
        
    elif args.command == "overview":
        generate_overview(args.component, catalog, semantic, graph)
        
    elif args.command == "impact":
        print(f"💥 Calculando Blast Radius para: {args.node}")
        res = graph.get_impact(args.node)
        print(json.dumps(res, indent=2))
        
    elif args.command == "lineage":
        print(f"🔗 Verificando dependências para: {args.node}")
        res = graph.get_lineage(args.node)
        print(json.dumps(res, indent=2))

    elif args.command == "correlate":
        graph.add_relation(args.source, "Unknown", args.target, "Unknown", args.relation)
        print(f"✅ Relação adicionada: {args.source} -[{args.relation}]-> {args.target}")

if __name__ == "__main__":
    main()
