"""Central Knowledge Governance Engine.

Provides versioned knowledge packs, mandatory agent contracts, traceable receipts,
and structural compliance gates. Receipts prove delivery/acknowledgement of rules,
not semantic obedience by a generative model; semantic QC remains separate.
"""
from importlib import import_module

SCHEMA_VERSION = "1.0"
POLICY_VERSION = "1.0"

DOMAIN_LOADERS = {
    "visual_style": ("visual_intelligence", "get_style_knowledge"),
    "camera": ("camera_language", "get_camera_knowledge"),
    "action_motion": ("action_motion", "get_action_knowledge"),
    "character_performance": ("character_performance", "get_character_performance_knowledge"),
    "audio": ("audio_intelligence", "get_audio_knowledge"),
}

AGENT_CONTRACTS = {
    "visual-art-director": {
        "required": ["visual_style", "camera", "action_motion", "character_performance"],
        "critical": ["visual_style", "character_performance"],
    },
    "visual-storyboard": {
        "required": ["camera", "action_motion", "character_performance"],
        "critical": ["camera", "character_performance"],
    },
    "visual-prompt-builder": {
        "required": ["visual_style", "camera", "action_motion", "character_performance"],
        "critical": ["visual_style", "camera", "action_motion", "character_performance"],
    },
    "audio-director": {
        "required": ["audio"],
        "critical": ["audio"],
    },
}

GLOBAL_RULES = [
    "Load the assigned knowledge pack before planning or generation.",
    "Treat canonical brand, continuity, safety and project profile rules as constraints, not optional suggestions.",
    "Do not silently override knowledge rules; record a conflict or missing capability as an exception.",
    "When two rules conflict, apply precedence: safety and legal constraints > user-approved brief > project canon > specialist knowledge > creative preference.",
    "Return a knowledge receipt listing domains, versions and applied rule groups.",
    "Do not claim a rule was followed when the output has not been checked.",
]

PRECEDENCE = [
    "safety_and_legal_constraints",
    "user_approved_brief",
    "project_canon",
    "specialist_knowledge",
    "creative_preference",
]

def _load(domain, project):
    module_name, function_name = DOMAIN_LOADERS[domain]
    loader = getattr(import_module(module_name), function_name)
    if domain == "audio":
        return loader(project)
    return loader()

def get_agent_contract(agent):
    if agent not in AGENT_CONTRACTS:
        raise KeyError("No knowledge contract registered for agent: " + str(agent))
    contract = AGENT_CONTRACTS[agent]
    return {
        "policy_version": POLICY_VERSION,
        "agent": agent,
        "required_domains": list(contract["required"]),
        "critical_domains": list(contract["critical"]),
        "global_rules": list(GLOBAL_RULES),
        "precedence": list(PRECEDENCE),
    }

def build_knowledge_pack(agent, project="generic"):
    contract = get_agent_contract(agent)
    domains = {}
    versions = {}
    for domain in contract["required_domains"]:
        payload = _load(domain, project)
        if not isinstance(payload, dict) or not payload:
            raise ValueError("Knowledge domain is empty or invalid: " + domain)
        domains[domain] = payload
        versions[domain] = str(payload.get("schema_version", "unversioned"))
    return {
        "schema_version": SCHEMA_VERSION,
        "policy_version": POLICY_VERSION,
        "agent": agent,
        "project": str(project or "generic"),
        "contract": contract,
        "domains": domains,
        "domain_versions": versions,
        "must_acknowledge_before_execution": True,
    }

def create_knowledge_receipt(agent, pack, applied_rules=None, exceptions=None):
    """Create a machine-checkable receipt from the pack actually supplied to an agent."""
    contract = get_agent_contract(agent)
    supplied = list((pack or {}).get("domains", {}).keys())
    missing = [d for d in contract["required_domains"] if d not in supplied]
    return {
        "agent": agent,
        "policy_version": POLICY_VERSION,
        "supplied_domains": supplied,
        "domain_versions": dict((pack or {}).get("domain_versions", {})),
        "applied_rule_groups": list(applied_rules or []),
        "exceptions": list(exceptions or []),
        "missing_required_domains": missing,
        "status": "blocked" if missing else "acknowledged",
    }

def validate_knowledge_receipt(agent, receipt):
    contract = get_agent_contract(agent)
    if not isinstance(receipt, dict):
        return {"passed": False, "errors": ["knowledge receipt missing"]}
    errors = []
    supplied = set(receipt.get("supplied_domains", []))
    for domain in contract["required_domains"]:
        if domain not in supplied:
            errors.append("required knowledge domain missing: " + domain)
    versions = receipt.get("domain_versions", {})
    for domain in contract["required_domains"]:
        if not versions.get(domain):
            errors.append("knowledge version missing: " + domain)
    if receipt.get("status") != "acknowledged":
        errors.append("knowledge receipt not acknowledged")
    if receipt.get("missing_required_domains"):
        errors.append("receipt reports missing required domains")
    return {"passed": not errors, "errors": errors}

def audit_agent_output(agent, output):
    receipt = output.get("knowledge_receipt") if isinstance(output, dict) else None
    return {
        "agent": agent,
        "gate": "knowledge_contract",
        **validate_knowledge_receipt(agent, receipt),
    }

def audit_pipeline(outputs):
    audits = []
    for output in outputs or []:
        if not isinstance(output, dict):
            audits.append({"agent": "unknown", "gate": "knowledge_contract", "passed": False,
                           "errors": ["invalid agent output"]})
            continue
        agent = output.get("agent", "")
        if agent not in AGENT_CONTRACTS:
            continue
        audits.append(audit_agent_output(agent, output))
    return {
        "policy_version": POLICY_VERSION,
        "status": "passed" if all(x["passed"] for x in audits) else "blocked",
        "passed": all(x["passed"] for x in audits),
        "agent_audits": audits,
    }

def attach_knowledge_receipt(agent, output, pack, applied_rules=None, exceptions=None):
    result = dict(output)
    result["knowledge_receipt"] = create_knowledge_receipt(
        agent, pack, applied_rules=applied_rules, exceptions=exceptions
    )
    gate = validate_knowledge_receipt(agent, result["knowledge_receipt"])
    result["knowledge_gate"] = gate
    result["requires_human_review"] = True
    if not gate["passed"]:
        result["status"] = "blocked"
    return result
