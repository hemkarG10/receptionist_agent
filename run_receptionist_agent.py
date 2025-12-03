"""
Main Entry Point for Receptionist Agent
Similar to run_consulting_agent.py in consulting-agent repo.
"""

import os
import sys
import argparse
from receptionist_agents import ReceptionistAgent
from core import BUSINESS_NAME


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Lumi AI Receptionist Agent")
    parser.add_argument(
        "--question",
        type=str,
        help="Customer query to process"
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run in interactive mode"
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=300,
        help="Timeout in seconds (default: 300)"
    )
    
    args = parser.parse_args()
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY environment variable not set")
        print("Please set it with: export OPENAI_API_KEY='your-key-here'")
        sys.exit(1)
    
    # Initialize agent
    print("=" * 70)
    print(f"Welcome to {BUSINESS_NAME}")
    print("AI Receptionist: Lumi")
    print("=" * 70)
    print("\nInitializing agent...")
    
    try:
        agent = ReceptionistAgent()
        print("✓ Agent initialized\n")
    except Exception as e:
        print(f"Error initializing agent: {e}")
        sys.exit(1)
    
    # Interactive mode
    if args.interactive or not args.question:
        print("Interactive mode. Type 'quit' or 'exit' to end.\n")
        
        while True:
            try:
                user_input = input("Customer: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\nLumi: Thank you for calling! Have a wonderful day!")
                    break
                
                # Process request
                response = agent.process(user_input)
                print(f"\nLumi: {response['response']}\n")
                
            except KeyboardInterrupt:
                print("\n\nLumi: Thank you for calling! Have a wonderful day!")
                break
            except Exception as e:
                print(f"\nError: {e}\n")
    
    # Single question mode
    else:
        print(f"\nProcessing: {args.question}\n")
        response = agent.process(args.question)
        print(f"Lumi: {response['response']}\n")
        
        if response.get('status') == 'error':
            sys.exit(1)


if __name__ == "__main__":
    main()

