"""
Basic Usage Example
Simple example showing how to use the Receptionist Agent.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from receptionist_agents import ReceptionistAgent
from core import BUSINESS_NAME


def main():
    """Basic usage example"""
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY environment variable not set")
        print("Please set it with: export OPENAI_API_KEY='your-key-here'")
        return
    
    print("=" * 70)
    print(f"Welcome to {BUSINESS_NAME}")
    print("AI Receptionist: Lumi")
    print("=" * 70)
    print("\nInitializing agent...")
    
    # Initialize agent
    try:
        agent = ReceptionistAgent()
        print("✓ Agent initialized\n")
    except Exception as e:
        print(f"Error: {e}")
        return
    
    # Example queries
    examples = [
        "I need to book a Swedish massage with Sarah",
        "My back is killing me, I need Mike",
        "I want to cancel my appointment",
        "What services do you offer?",
    ]
    
    print("Example Interactions:\n")
    
    for i, query in enumerate(examples, 1):
        print(f"{'='*70}")
        print(f"Example {i}: {query}")
        print('='*70)
        
        response = agent.process(query)
        print(f"\nLumi: {response['response']}\n")
    
    print("=" * 70)
    print("Examples Complete!")
    print("=" * 70)
    print("\nTo run interactively:")
    print("  python run_receptionist_agent.py --interactive")


if __name__ == "__main__":
    main()

