# SRE Native Validator (Zero Dependencias Externas)

ALLOWED_STEP_TYPES = {
    "check_policy",
    "instatus_gate",
    "await_state",
    "sanitize_payload",
    "consult_memory",
    "plan_evidence_collection",
    "run_agent_analysis",
    "analyze_trends",
    "user_confirmation_gate",
    "distill_knowledge",
    "generate_docs",
    "prompt_user",
    "update_inventory"
}

REQUIRED_WORKFLOW_FIELDS = ["id", "version", "steps"]

def validate_workflow(workflow):
    # 1. Structural Validation
    for field in REQUIRED_WORKFLOW_FIELDS:
        if field not in workflow:
            raise Exception(f"[SRE Validator] Workflow malformado. Falta campo T0: '{field}'")
            
    # 2. Type Checking
    if not isinstance(workflow["steps"], list):
        raise Exception("[SRE Validator] 'steps' deve ser estritamente list/array.")
        
    # 3. Kernel Handler Validation
    for index, step in enumerate(workflow["steps"]):
        if "type" not in step:
            raise Exception(f"[SRE Validator] Step na posicao {index} nulo de 'type'.")
            
        if step["type"] not in ALLOWED_STEP_TYPES:
            raise Exception(f"[SRE Validator] BLOCK TIER 0: Handler Ilegal -> '{step['type']}'.")
            
    return True
