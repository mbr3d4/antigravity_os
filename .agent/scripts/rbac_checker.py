import sys
import yaml
import os

def check_access(actor_codename, script_name):
    rules_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rules', 'tools.yaml')
    
    if not os.path.exists(rules_path):
        print(f"❌ [CRITICAL] Registry de ferramentas não encontrado em {rules_path}")
        sys.exit(1)
        
    with open(rules_path, 'r', encoding='utf-8') as f:
        registry = yaml.safe_load(f)
        
    tools = registry.get('tools', {})
    
    # Extract filename if full path provided
    script_basename = os.path.basename(script_name)
    
    if script_basename not in tools:
        print(f"⚠️ [WARNING] Ferramenta {script_basename} não está catalogada no Registry. Execução não governada.")
        return True # Default allow for uncatalogued, but warn
        
    tool_spec = tools[script_basename]
    allowed_roles = tool_spec.get('allowed_roles', [])
    
    if "*" in allowed_roles:
        print(f"✅ [RBAC] Acesso global permitido para {script_basename}")
        return True
        
    # Mocking a codename to technical role mapping for simplicity in this script
    # Em um sistema real, o JWT do agente teria a claim do role.
    role_map = {
        "Apolo": "frontend-specialist",
        "Dédalo": "backend-specialist",
        "Janus": "platform-maintainer",
        "Hefesto": "platform-engineer",
        "Zeus": "orchestrator",
        "Argus": "observability-stack"
    }
    
    actor_role = role_map.get(actor_codename, actor_codename)
    
    if actor_role in allowed_roles:
        print(f"✅ [RBAC] Acesso concedido para {actor_codename} executar {script_basename}")
        return True
    else:
        print(f"🚫 [DENIED] Princípio do Menor Privilégio: O agente '{actor_codename}' ({actor_role}) NÃO tem permissão para executar '{script_basename}'.")
        print(f"   Roles permitidas: {allowed_roles}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python rbac_checker.py <Actor_Codename> <Script_Name>")
        sys.exit(1)
        
    actor = sys.argv[1]
    script = sys.argv[2]
    
    has_access = check_access(actor, script)
    if not has_access:
        sys.exit(1)
