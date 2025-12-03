"""
Evaluation Script for AI Receptionist Agent
Measures performance on test dataset.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Any

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Note: Evaluator uses old agent structure - may need updating
try:
    from agent import LumiAgent
    from llm_prompt_agent import LLMPromptAgent
except ImportError:
    # Fallback if old files removed
    print("Warning: Old agent files not found. Evaluator may not work.")
    LumiAgent = None
    LLMPromptAgent = None


def evaluate_intent_classification(agent, test_data: List[Dict]) -> Dict[str, float]:
    """Evaluate intent classification accuracy"""
    correct = 0
    total = 0
    intent_confusion = {}
    
    for sample in test_data:
        true_intent = sample.get("intent")
        utterance = sample.get("utterance")
        
        if not true_intent or not utterance:
            continue
        
        result = agent.process_utterance(utterance)
        predicted_intent = result.get("intent", "unknown")
        
        total += 1
        if predicted_intent == true_intent:
            correct += 1
        
        # Track confusion
        key = f"{true_intent} -> {predicted_intent}"
        intent_confusion[key] = intent_confusion.get(key, 0) + 1
    
    accuracy = correct / total if total > 0 else 0.0
    
    return {
        "accuracy": accuracy,
        "correct": correct,
        "total": total,
        "confusion": intent_confusion
    }


def evaluate_entity_extraction(agent, test_data: List[Dict]) -> Dict[str, Any]:
    """Evaluate entity extraction (service, staff, etc.)"""
    service_correct = 0
    staff_correct = 0
    total = 0
    
    for sample in test_data:
        slots = sample.get("slots", {})
        utterance = sample.get("utterance")
        
        if not utterance:
            continue
        
        result = agent.process_utterance(utterance)
        entities = result.get("entities", {})
        
        total += 1
        
        # Check service
        true_service = slots.get("service")
        pred_service = entities.get("service")
        if true_service and pred_service == true_service:
            service_correct += 1
        
        # Check staff
        true_staff = slots.get("staff")
        pred_staff = entities.get("staff")
        if true_staff and pred_staff == true_staff:
            staff_correct += 1
    
    return {
        "service_accuracy": service_correct / total if total > 0 else 0.0,
        "staff_accuracy": staff_correct / total if total > 0 else 0.0,
        "total": total
    }


def evaluate_sentiment(agent, test_data: List[Dict]) -> Dict[str, float]:
    """Evaluate sentiment detection accuracy"""
    correct = 0
    total = 0
    
    for sample in test_data:
        true_sentiment = sample.get("sentiment")
        utterance = sample.get("utterance")
        
        if not true_sentiment or not utterance:
            continue
        
        result = agent.process_utterance(utterance)
        predicted_sentiment = result.get("sentiment", "Neutral")
        
        total += 1
        if predicted_sentiment == true_sentiment:
            correct += 1
    
    return {
        "accuracy": correct / total if total > 0 else 0.0,
        "correct": correct,
        "total": total
    }


def evaluate_agent(agent, test_file: str) -> Dict[str, Any]:
    """
    Comprehensive evaluation of agent performance.
    
    Args:
        agent: Agent instance to evaluate
        test_file: Path to test dataset JSON file
    
    Returns:
        Dictionary with evaluation metrics
    """
    # Load test data
    with open(test_file, 'r') as f:
        test_data = json.load(f)
    
    print(f"Evaluating agent on {len(test_data)} test samples...")
    
    # Run evaluations
    intent_results = evaluate_intent_classification(agent, test_data)
    entity_results = evaluate_entity_extraction(agent, test_data)
    sentiment_results = evaluate_sentiment(agent, test_data)
    
    # Compile results
    results = {
        "intent_classification": intent_results,
        "entity_extraction": entity_results,
        "sentiment_detection": sentiment_results,
        "overall": {
            "intent_accuracy": intent_results["accuracy"],
            "entity_accuracy": (entity_results["service_accuracy"] + entity_results["staff_accuracy"]) / 2,
            "sentiment_accuracy": sentiment_results["accuracy"]
        }
    }
    
    return results


def print_evaluation_report(results: Dict[str, Any]):
    """Print formatted evaluation report"""
    print("\n" + "=" * 70)
    print("EVALUATION REPORT")
    print("=" * 70)
    
    print("\nIntent Classification:")
    intent = results["intent_classification"]
    print(f"  Accuracy: {intent['accuracy']:.2%} ({intent['correct']}/{intent['total']})")
    
    print("\nEntity Extraction:")
    entity = results["entity_extraction"]
    print(f"  Service Accuracy: {entity['service_accuracy']:.2%}")
    print(f"  Staff Accuracy: {entity['staff_accuracy']:.2%}")
    print(f"  Average: {results['overall']['entity_accuracy']:.2%}")
    
    print("\nSentiment Detection:")
    sentiment = results["sentiment_detection"]
    print(f"  Accuracy: {sentiment['accuracy']:.2%} ({sentiment['correct']}/{sentiment['total']})")
    
    print("\nOverall Performance:")
    overall = results["overall"]
    avg_accuracy = (
        overall["intent_accuracy"] + 
        overall["entity_accuracy"] + 
        overall["sentiment_accuracy"]
    ) / 3
    print(f"  Average Accuracy: {avg_accuracy:.2%}")
    
    print("\n" + "=" * 70)


def compare_agents(test_file: str):
    """Compare rule-based vs LLM agents"""
    print("=" * 70)
    print("COMPARING AGENTS")
    print("=" * 70)
    
    # Rule-based agent
    print("\n[1] Evaluating Rule-Based Agent...")
    rule_agent = LumiAgent(use_llm=False)
    rule_results = evaluate_agent(rule_agent, test_file)
    print_evaluation_report(rule_results)
    
    # LLM-prompt agent (if available)
    try:
        print("\n[2] Evaluating LLM-Prompt Agent...")
        llm_agent = LLMPromptAgent()
        llm_results = evaluate_agent(llm_agent, test_file)
        print_evaluation_report(llm_results)
        
        # Comparison
        print("\n" + "=" * 70)
        print("COMPARISON")
        print("=" * 70)
        print(f"\nIntent Accuracy:")
        print(f"  Rule-Based: {rule_results['overall']['intent_accuracy']:.2%}")
        print(f"  LLM-Prompt: {llm_results['overall']['intent_accuracy']:.2%}")
        print(f"\nEntity Accuracy:")
        print(f"  Rule-Based: {rule_results['overall']['entity_accuracy']:.2%}")
        print(f"  LLM-Prompt: {llm_results['overall']['entity_accuracy']:.2%}")
        
    except Exception as e:
        print(f"⚠ Could not evaluate LLM agent: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python evaluator.py <test_file> [compare]")
        print("\nExample:")
        print("  python evaluator.py test_data.json")
        print("  python evaluator.py test_data.json compare")
        sys.exit(1)
    
    test_file = sys.argv[1]
    compare_mode = len(sys.argv) > 2 and sys.argv[2] == "compare"
    
    if compare_mode:
        compare_agents(test_file)
    else:
        # Evaluate single agent
        agent = LumiAgent(use_llm=False)
        results = evaluate_agent(agent, test_file)
        print_evaluation_report(results)

