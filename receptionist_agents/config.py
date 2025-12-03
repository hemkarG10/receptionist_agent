"""
Agent Configuration and Builder
Creates agent bundles following consulting-agent pattern.
"""

import os
from pathlib import Path

# Try to import OpenAI Agents SDK, fallback if not available
try:
    from openai import Agent, ModelSettings
    OPENAI_AGENTS_AVAILABLE = True
except ImportError:
    # Fallback for when OpenAI Agents SDK is not installed
    OPENAI_AGENTS_AVAILABLE = False
    Agent = None
    ModelSettings = None
    print("Warning: OpenAI Agents SDK not available. Install with: pip install openai>=1.0.0")

from core import RECEPTIONIST_TOOLS


# Model configuration
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
RECEPTIONIST_MODEL = os.getenv("RECEPTIONIST_MODEL", "gpt-4o-mini")


def get_model_settings(model_name: str = DEFAULT_MODEL) -> ModelSettings:
    """Get model settings based on model name"""
    # Mini models don't support temperature
    if "mini" in model_name.lower():
        return ModelSettings()
    else:
        return ModelSettings(temperature=0.7)


def load_prompt(prompt_file: str) -> str:
    """Load prompt from prompts directory"""
    prompt_path = Path(__file__).parent.parent / "prompts" / prompt_file
    if prompt_path.exists():
        with open(prompt_path, 'r') as f:
            return f.read()
    return ""


def build_receptionist_agent():
    """
    Build the receptionist agent.
    This is the main agent that handles all customer interactions.
    """
    system_prompt = load_prompt("receptionist_base.md")
    
    if not system_prompt:
        # Fallback prompt
        system_prompt = """You are Lumi, the AI receptionist for Lumina Spa & Salon.
You help customers book appointments, cancel bookings, check availability, and answer questions.
Be warm, professional, and empathetic. Always use the available tools to perform actions."""
    
    if not OPENAI_AGENTS_AVAILABLE:
        raise ImportError("OpenAI Agents SDK not available. Install with: pip install openai>=1.0.0")
    
    # Convert tools to format expected by OpenAI SDK
    tools_list = RECEPTIONIST_TOOLS
    
    try:
        agent = Agent(
            name="receptionist",
            model=RECEPTIONIST_MODEL,
            instructions=system_prompt,
            tools=tools_list,
            model_settings=get_model_settings(RECEPTIONIST_MODEL)
        )
    except Exception as e:
        # Fallback: create agent without tools if there's an issue
        print(f"Warning: Could not add tools to agent: {e}")
        agent = Agent(
            name="receptionist",
            model=RECEPTIONIST_MODEL,
            instructions=system_prompt,
            model_settings=get_model_settings(RECEPTIONIST_MODEL)
        )
    
    return agent


class ReceptionistAgent:
    """
    Receptionist Agent - Simplified wrapper for single agent system.
    Directly uses the agent without orchestrator complexity.
    """
    
    def __init__(self, agent=None):
        """
        Initialize receptionist agent.
        
        Args:
            agent: Pre-built agent (optional, will build if not provided)
        """
        try:
            from openai import Runner
            self.Runner = Runner
        except ImportError:
            raise ImportError("OpenAI Agents SDK not available. Install with: pip install openai>=1.0.0")
        
        self.agent = agent or build_receptionist_agent()
        self.runner = None
    
    def process(self, user_query: str) -> dict:
        """
        Process a customer request.
        
        Args:
            user_query: Customer's message
        
        Returns:
            Response dictionary with message and status
        """
        try:
            self.runner = self.Runner(agent=self.agent)
            result = self.runner.run_sync(user_query)
            
            return {
                "response": result.response or "I'm here to help! How can I assist you today?",
                "status": "success"
            }
        
        except Exception as e:
            return {
                "response": f"I apologize, but I'm having trouble processing your request. {str(e)}",
                "status": "error",
                "error": str(e)
            }

