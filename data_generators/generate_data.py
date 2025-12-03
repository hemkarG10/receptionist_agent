"""
Main script for generating training data
"""

import json
import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from data_generators.data_generator import CustomerSimulator


def main():
    """Main entry point for data generation"""
    parser = argparse.ArgumentParser(description="Generate synthetic training data")
    parser.add_argument(
        "num_samples",
        type=int,
        help="Number of samples to generate"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default="training_data.json",
        help="Output file path (default: training_data.json)"
    )
    
    args = parser.parse_args()
    
    print(f"Generating {args.num_samples} training samples...")
    simulator = CustomerSimulator()
    dataset = simulator.generate_dataset(args.num_samples, args.output)
    
    print(f"✓ Generated {len(dataset)} samples")
    print(f"✓ Saved to {args.output}")
    
    # Show statistics
    intents = {}
    sentiments = {}
    contexts = {}
    
    for sample in dataset:
        intents[sample['intent']] = intents.get(sample['intent'], 0) + 1
        sentiments[sample['sentiment']] = sentiments.get(sample['sentiment'], 0) + 1
        contexts[sample['context_tag']] = contexts.get(sample['context_tag'], 0) + 1
    
    print("\nDataset Statistics:")
    print(f"  Intents: {intents}")
    print(f"  Sentiments: {sentiments}")
    print(f"  Contexts: {contexts}")


if __name__ == "__main__":
    main()

