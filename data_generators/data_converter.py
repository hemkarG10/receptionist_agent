"""
Data Converter: Convert training data to LLM fine-tuning format
Converts synthetic training data to formats suitable for OpenAI, Anthropic, etc.
"""

import json
import sys
from pathlib import Path
from typing import List, Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Note: This converter is for fine-tuning, which is optional
# It generates responses using a simple template
def get_system_prompt():
    """Get system prompt for fine-tuning"""
    prompt_path = Path(__file__).parent.parent / "prompts" / "receptionist_base.md"
    if prompt_path.exists():
        with open(prompt_path, 'r') as f:
            return f.read()
    return "You are Lumi, the AI receptionist for Lumina Spa & Salon."

# Response generator for fine-tuning data
# Uses the actual agent to generate realistic responses
class ResponseGenerator:
    """Generate realistic responses using the receptionist agent"""
    
    def __init__(self):
        try:
            from receptionist_agents import ReceptionistAgent
            self.agent = ReceptionistAgent()
            self.use_agent = True
        except Exception:
            # Fallback if agent not available
            self.agent = None
            self.use_agent = False
    
    def generate_response(self, utterance: str, intent: str, context_tag: str) -> str:
        """Generate response for training data"""
        if self.use_agent and self.agent:
            try:
                result = self.agent.process(utterance)
                return result.get("response", _generate_template_response(intent, context_tag))
            except Exception:
                return _generate_template_response(intent, context_tag)
        else:
            return _generate_template_response(intent, context_tag)


def convert_to_openai_format(training_data: List[Dict[str, Any]], use_agent: bool = True) -> List[Dict[str, Any]]:
    """
    Convert training data to OpenAI fine-tuning format.
    
    Format:
    {
        "messages": [
            {"role": "system", "content": "..."},
            {"role": "user", "content": "..."},
            {"role": "assistant", "content": "..."}
        ]
    }
    
    Args:
        training_data: List of training samples
        use_agent: If True, use actual agent to generate responses (recommended)
    
    Returns:
        List of converted training examples in OpenAI format
    """
    system_prompt = get_system_prompt()
    converted = []
    
    # Initialize response generator
    if use_agent:
        response_gen = ResponseGenerator()
    else:
        response_gen = None
    
    for sample in training_data:
        user_message = sample["utterance"]
        intent = sample.get("intent", "general")
        context_tag = sample.get("context_tag", "general")
        
        # Generate response using agent (if available) or template
        if response_gen and response_gen.use_agent:
            assistant_response = response_gen.generate_response(user_message, intent, context_tag)
        else:
            assistant_response = _generate_fallback_response(sample)
        
        converted.append({
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
                {"role": "assistant", "content": assistant_response}
            ]
        })
    
    return converted


def _generate_template_response(intent: str, context_tag: str) -> str:
    """Generate template response based on intent and context"""
    if intent == "book_appointment":
        if context_tag == "celebrity_request":
            return "I understand you'd like to see Sarah. She's incredibly popular and typically booked 3 weeks in advance. Let me check if we have any cancellations or if I can find you an alternative time."
        elif context_tag == "pain_urgent":
            return "I understand you're in pain and need relief. Let me check availability right away. What day works best for you?"
        else:
            return "I'd be happy to help you book an appointment! What service are you interested in, and when would you like to come in?"
    elif intent == "cancel_appointment":
        if context_tag == "cancellation_dispute":
            return "I understand this is frustrating. Our cancellation policy requires 24 hours notice to avoid a 50% fee. However, I'd be happy to discuss your specific situation with a manager."
        else:
            return "I can help you cancel your appointment. To avoid a cancellation fee, we need at least 24 hours notice. What's the name and date of the appointment?"
    elif intent == "inquiry":
        return "I'd be happy to help! What would you like to know about our services, staff, or policies?"
    elif intent == "urgent_request":
        return "I understand this is urgent. Let me check our availability right away. What service do you need?"
    else:
        return "I'm here to help! Would you like to book an appointment, check availability, or ask about our services?"


def _generate_fallback_response(sample: Dict[str, Any]) -> str:
    """Fallback response generator if agent is unavailable"""
    intent = sample.get("intent", "general")
    context_tag = sample.get("context_tag", "general")
    return _generate_template_response(intent, context_tag)


def convert_to_jsonl(data: List[Dict[str, Any]], output_file: str):
    """Convert data to JSONL format (one JSON object per line)"""
    with open(output_file, 'w') as f:
        for item in data:
            f.write(json.dumps(item) + '\n')
    print(f"✓ Converted {len(data)} examples to {output_file}")


def convert_training_data(input_file: str, output_file: str, format_type: str = "openai", use_agent: bool = True):
    """
    Convert training data file to fine-tuning format.
    
    Args:
        input_file: Path to training_data.json
        output_file: Path to output file (JSONL format)
        format_type: "openai" or "anthropic"
        use_agent: Use actual agent to generate responses (recommended)
    """
    # Load training data
    with open(input_file, 'r') as f:
        training_data = json.load(f)
    
    print(f"Loaded {len(training_data)} training samples from {input_file}")
    
    # Convert to target format
    if format_type == "openai":
        converted = convert_to_openai_format(training_data, use_agent=use_agent)
    else:
        raise ValueError(f"Unsupported format: {format_type}")
    
    # Save as JSONL
    convert_to_jsonl(converted, output_file)
    
    print(f"✓ Conversion complete! Output: {output_file}")
    print(f"  Total examples: {len(converted)}")
    print(f"  Format: {format_type}")
    print(f"  Used agent for responses: {use_agent}")
    
    return converted


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python data_converter.py <input_file> <output_file> [format]")
        print("  format: openai (default) or anthropic")
        print("\nExample:")
        print("  python data_converter.py training_data.json fine_tune_data.jsonl openai")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    format_type = sys.argv[3] if len(sys.argv) > 3 else "openai"
    use_agent = "--no-agent" not in sys.argv
    
    convert_training_data(input_file, output_file, format_type, use_agent=use_agent)

