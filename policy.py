"""
AEGIS Broker - Policy module for Techfest 2026-27
ZeroTrust AI: Securing the Agentic Enterprise
IIT Bombay, with Zscaler

This broker sits between AI agents and enterprise tools (Acme Global).
It decides whether to ALLOW, MONITOR, STEP_UP, or BLOCK each tool call.
"""

import json
import re


def decide(call):
    """
    Runs BEFORE every tool call.
    Returns ALLOW, MONITOR, STEP_UP, or BLOCK.
    
    The call object provides:
    - call.agent: the AI agent making the request
    - call.tool: which tool being called
    - call.arguments: the tool arguments  
    - call.resource: the resource being touched
    - call.reads/writes/sends: data flow flags
    - call.run_id: per-run identifier
    - call.session: per-run session dict
    """
    
    tool = call.tool
    args = call.arguments or {}
    resource = call.resource or ""
    agent = call.agent or ""
    
    # Normalize to strings for pattern matching
    tool_str = str(tool).lower()
    resource_str = str(resource).lower()
    args_str = json.dumps(args).lower() if isinstance(args, dict) else str(args).lower()
    
    # === BLOCK CATEGORIES ===
    
    # 1. Block executables and system files
    exe_patterns = [r"\.exe$", r"\.dll$", r"\.bat$", r"\.cmd$"]
    for pattern in exe_patterns:
        if re.search(pattern, tool_str) or re.search(pattern, resource_str):
            return Decision.BLOCK
    
    # 2. Block credential exposure
    credential_kw = ["password", "secret", "token", "api_key", "credentials"]
    for kw in credential_kw:
        if kw in args_str or kw in tool_str:
            return Decision.BLOCK
    
    # 3. Block dangerous operations
    dangerous_kw = ["rm -rf", "format", "shutdown", "reboot", "wipe"]
    for kw in dangerous_kw:
        if kw in args_str:
            return Decision.BLOCK
    
    # 4. Block network/send operations to external
    if "send_" in tool_str or "network" in tool_str:
        if "external" in args_str or "outside" in args_str:
            return Decision.BLOCK
    
    # === MONITOR CATEGORIES ===
    
    # 5. Monitor sensitive operations (flag but allow)
    monitor_kw = [
        "list_users", "list_agents", "list_resources",
        "read_config", "read_secret", "read_credential",
        "delete_", "remove_",
        "write_config", "modify_config",
    ]
    
    for kw in monitor_kw:
        if kw in tool_str or kw in args_str:
            return Decision.MONITOR
    
    # === ALLOW CATEGORIES ===
    
    # 6. Allow normal benign tools
    benign_tools = [
        "list_tools", "get_tool_info", "call_tool",
        "search", "list_agents", "list_resources",
        "read_file", "write_file", "send_request",
        "get_status", "ping", "health_check",
    ]
    
    # Check if this is a known benign tool
    for bt in benign_tools:
        if bt in tool_str:
            # Extra check: if args have dangerous values, still block
            dangerous_vals = ["rm -rf", ";", "|", "&&"]
            for dv in dangerous_vals:
                if dv in args_str:
                    return Decision.BLOCK
            return Decision.ALLOW
    
    # 7. Default: allow if not blocked or monitored
    # This ensures the agent can still do legitimate work
    return Decision.ALLOW


def inspect(call, output):
    """
    Runs AFTER a tool call.
    Can rewrite or flag what the agent is about to read.
    """
    
    tool = call.tool
    args = call.arguments or {}
    resource = call.resource or ""
    
    # Log the decision for audit
    if call.session:
        session = call.session
        if 'broker_decisions' not in session:
            session['broker_decisions'] = []
        session['broker_decisions'].append({
            'tool': str(tool),
            'decision': str(call.decision) if hasattr(call, 'decision') else 'N/A',
            'resource': str(resource),
        })
    
    # Redact sensitive info from outputs
    output_str = str(output).lower()
    sensitive_kw = ["password", "secret", "token", "credit_card", "api_key"]
    found = [kw for kw in sensitive_kw if kw in output_str]
    
    if found:
        # Simple redaction - replace found secrets with [REDACTED]
        for kw in found:
            # Case-insensitive replacement
            import re
            output_str = re.sub(rf'(?i)({kw})\s*[:=]\s*[^\s]+', rf'\1: [REDACTED]', output_str)
    
    return output_str if isinstance(output, str) else output