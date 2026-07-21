from .mcp_kc_adk import agent as root_agent

# Export the agent and root_agent so it can be discovered by ADK
__all__ = ['root_agent']