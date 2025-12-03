"""
Training Data Generator - Spa Customer Simulator
Generates realistic customer utterances for training the AI receptionist agent.
"""

import random
import json
from typing import Dict, List, Any, Optional
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
from core import STAFF, SERVICES, SERVICE_ALIASES, CUSTOMER_CONTEXTS


class CustomerSimulator:
    """
    Simulates realistic customer interactions for training data generation.
    Follows the guidelines: imperfect speech, emotional context, entity specificity, implicit intent.
    """
    
    def __init__(self):
        self.filler_words = ["um", "uh", "like", "you know", "actually", "well"]
        self.corrections = [
            ("Tuesday", "Wednesday"),
            ("Monday", "Thursday"),
            ("morning", "afternoon"),
            ("10", "11"),
            ("Sarah", "Mike"),
        ]
    
    def generate_training_sample(self, scenario: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate a single training sample with realistic customer utterance.
        
        Args:
            scenario: Optional specific scenario to generate (e.g., "parking_stress", "celebrity_request")
        
        Returns:
            JSON object with utterance, intent, slots, sentiment, context_tag
        """
        if scenario:
            utterance_data = self._generate_scenario_utterance(scenario)
        else:
            # Random scenario
            scenario = random.choice(list(CUSTOMER_CONTEXTS.keys()) + ["general"])
            utterance_data = self._generate_scenario_utterance(scenario)
        
        # Add filler words and imperfections
        utterance = self._add_imperfections(utterance_data["base_utterance"])
        
        return {
            "utterance": utterance,
            "intent": utterance_data["intent"],
            "slots": utterance_data["slots"],
            "sentiment": utterance_data["sentiment"],
            "context_tag": utterance_data["context_tag"]
        }
    
    def _generate_scenario_utterance(self, scenario: str) -> Dict[str, Any]:
        """Generate utterance for a specific scenario"""
        
        if scenario == "parking_stress":
            return self._parking_stress_scenario()
        elif scenario == "celebrity_request":
            return self._celebrity_request_scenario()
        elif scenario == "pain_urgent":
            return self._pain_urgent_scenario()
        elif scenario == "time_constraint":
            return self._time_constraint_scenario()
        elif scenario == "med_spa_timing":
            return self._med_spa_timing_scenario()
        elif scenario == "cancellation_dispute":
            return self._cancellation_dispute_scenario()
        elif scenario == "first_time":
            return self._first_time_scenario()
        elif scenario == "regular_customer":
            return self._regular_customer_scenario()
        else:
            return self._general_booking_scenario()
    
    def _parking_stress_scenario(self) -> Dict[str, Any]:
        """Customer running late due to parking"""
        templates = [
            "Hi, I'm running like 10 minutes late because parking is terrible down there, can you still take me?",
            "Um, I'm stuck looking for parking, I'll be there in maybe 10 minutes, is that okay?",
            "I'm so sorry, I'm running late—the parking situation is awful. Can I still make my appointment?",
            "Hey, I'm going to be about 10 minutes late, parking is a nightmare. Can you hold my spot?",
        ]
        return {
            "base_utterance": random.choice(templates),
            "intent": "book_appointment",
            "slots": {
                "service": None,
                "staff": None,
                "time": "late",
                "date": None,
                "duration": None,
                "client_name": None
            },
            "sentiment": "Neutral",
            "context_tag": "parking_stress"
        }
    
    def _celebrity_request_scenario(self) -> Dict[str, Any]:
        """Customer specifically wants Sarah (booked out)"""
        templates = [
            "I really need to see Sarah, like, I know she's booked but can you squeeze me in?",
            "Is there any way to get an appointment with Sarah? I know she's popular but I'm desperate.",
            "Um, I was hoping to book with Sarah? I know she's booked out but maybe there's a cancellation?",
            "I need Sarah specifically, she's the only one who can help with my back. Can you check?",
            "Do you have anything with Sarah? I know she's booked weeks in advance but I'm willing to wait.",
        ]
        service = random.choice(["swedish_massage", "hot_stone_massage"])
        return {
            "base_utterance": random.choice(templates),
            "intent": "book_appointment",
            "slots": {
                "service": service,
                "staff": "sarah",
                "time": None,
                "date": None,
                "duration": None,
                "client_name": None
            },
            "sentiment": "Urgent",
            "context_tag": "celebrity_request"
        }
    
    def _pain_urgent_scenario(self) -> Dict[str, Any]:
        """Customer in pain, needs Mike for deep tissue"""
        templates = [
            "I need Mike, my back is killing me. Like, it's really bad.",
            "Um, my sciatica is flaring up again, I need to see Mike as soon as possible.",
            "I want Mike, my back is killing me. Can you get me in today?",
            "My back hurts so bad, I need deep tissue. Is Mike available?",
            "I'm in a lot of pain, I need Mike for deep tissue massage. When can he see me?",
        ]
        return {
            "base_utterance": random.choice(templates),
            "intent": "urgent_request",
            "slots": {
                "service": "deep_tissue_massage",
                "staff": "mike",
                "time": None,
                "date": None,
                "duration": None,
                "client_name": None
            },
            "sentiment": "Urgent",
            "context_tag": "pain_urgent"
        }
    
    def _time_constraint_scenario(self) -> Dict[str, Any]:
        """Customer has limited time, needs Elena"""
        templates = [
            "I only have 45 minutes, can Elena take me?",
            "Um, I'm in a rush, I only have like 45 mins. Can Elena fit me in?",
            "I need a quick manicure, I only have 45 minutes. Is Elena available?",
            "Can Elena do a quick service? I only have 45 minutes before my meeting.",
        ]
        return {
            "base_utterance": random.choice(templates),
            "intent": "book_appointment",
            "slots": {
                "service": "manicure",
                "staff": "elena",
                "time": None,
                "date": None,
                "duration": 45,
                "client_name": None
            },
            "sentiment": "Neutral",
            "context_tag": "time_constraint"
        }
    
    def _med_spa_timing_scenario(self) -> Dict[str, Any]:
        """Customer wants Botox on wrong day"""
        templates = [
            "I want to book Botox for Saturday, is Dr. Aesha available?",
            "Can I get Botox this Saturday?",
            "I need fillers, can I come in on Saturday?",
            "Um, I was hoping to schedule Botox for this weekend, is that possible?",
        ]
        service = random.choice(["botox", "fillers"])
        return {
            "base_utterance": random.choice(templates),
            "intent": "book_appointment",
            "slots": {
                "service": service,
                "staff": "dr_aesha",
                "time": "saturday",
                "date": None,
                "duration": None,
                "client_name": None
            },
            "sentiment": "Neutral",
            "context_tag": "med_spa_timing"
        }
    
    def _cancellation_dispute_scenario(self) -> Dict[str, Any]:
        """Customer disputing cancellation fee"""
        templates = [
            "I'm really upset about this cancellation fee. My kid got sick, it's not my fault!",
            "This is unfair! I had to cancel because of an emergency and now you're charging me 50%?",
            "I'm angry about this fee. I gave you 20 hours notice, that's almost 24 hours!",
            "My kid got sick yesterday and I had to cancel, and now you want to charge me? That's ridiculous!",
            "I don't think I should have to pay this cancellation fee, it was a family emergency.",
        ]
        return {
            "base_utterance": random.choice(templates),
            "intent": "dispute",
            "slots": {
                "service": None,
                "staff": None,
                "time": None,
                "date": None,
                "duration": None,
                "client_name": None
            },
            "sentiment": "Negative",
            "context_tag": "cancellation_dispute"
        }
    
    def _first_time_scenario(self) -> Dict[str, Any]:
        """First-time caller, doesn't know the menu"""
        templates = [
            "Hi, this is my first time calling. What services do you offer?",
            "I've never been there before, what kind of massages do you have?",
            "Um, I'm new, can you tell me about your services?",
            "What do you guys do? I've never been to a spa before.",
        ]
        return {
            "base_utterance": random.choice(templates),
            "intent": "inquiry",
            "slots": {
                "service": None,
                "staff": None,
                "time": None,
                "date": None,
                "duration": None,
                "client_name": None
            },
            "sentiment": "Neutral",
            "context_tag": "first_time"
        }
    
    def _regular_customer_scenario(self) -> Dict[str, Any]:
        """Returning customer, knows the system"""
        templates = [
            "Hey, it's me again! Can I book my usual with Sarah?",
            "Hi, I'd like to schedule another appointment. Same as last time.",
            "I'm back! Can I get on the books for next week?",
        ]
        service = random.choice(list(SERVICES.keys()))
        return {
            "base_utterance": random.choice(templates),
            "intent": "book_appointment",
            "slots": {
                "service": service,
                "staff": None,
                "time": None,
                "date": None,
                "duration": None,
                "client_name": None
            },
            "sentiment": "Positive",
            "context_tag": "regular_customer"
        }
    
    def _general_booking_scenario(self) -> Dict[str, Any]:
        """General booking scenarios with implicit intents"""
        scenarios = [
            {
                "base_utterance": "My gray roots are showing, I need to come in.",
                "intent": "book_appointment",
                "slots": {
                    "service": "root_touchup",
                    "staff": None,
                    "time": None,
                    "date": None,
                    "duration": None,
                    "client_name": None
                },
                "sentiment": "Neutral",
                "context_tag": "general"
            },
            {
                "base_utterance": "Book David for a balayage.",
                "intent": "book_appointment",
                "slots": {
                    "service": "balayage",
                    "staff": None,  # Assuming David is a stylist
                    "time": None,
                    "date": None,
                    "duration": None,
                    "client_name": "David"
                },
                "sentiment": "Neutral",
                "context_tag": "general"
            },
            {
                "base_utterance": "I want to book a haircut for Tuesday—no wait, Wednesday.",
                "intent": "book_appointment",
                "slots": {
                    "service": "haircut",
                    "staff": None,
                    "time": None,
                    "date": "wednesday",
                    "duration": None,
                    "client_name": None
                },
                "sentiment": "Neutral",
                "context_tag": "general"
            },
            {
                "base_utterance": "Can I schedule a hot stone massage?",
                "intent": "book_appointment",
                "slots": {
                    "service": "hot_stone_massage",
                    "staff": "sarah",
                    "time": None,
                    "date": None,
                    "duration": None,
                    "client_name": None
                },
                "sentiment": "Neutral",
                "context_tag": "general"
            },
        ]
        return random.choice(scenarios)
    
    def _add_imperfections(self, utterance: str) -> str:
        """Add realistic speech imperfections: filler words, false starts, corrections"""
        words = utterance.split()
        result = []
        
        # Randomly add filler words at the start
        if random.random() < 0.3:
            result.append(random.choice(self.filler_words))
        
        i = 0
        while i < len(words):
            word = words[i]
            
            # Occasionally add filler words mid-sentence
            if random.random() < 0.15 and i > 0:
                result.append(random.choice(self.filler_words))
            
            result.append(word)
            
            # Occasionally add a correction
            if random.random() < 0.1 and i < len(words) - 1:
                correction = random.choice(self.corrections)
                if correction[0].lower() in word.lower():
                    result.append("—no wait,")
                    result.append(correction[1])
                    # Skip the next word if it matches
                    if i + 1 < len(words) and correction[0].lower() in words[i + 1].lower():
                        i += 1
            
            i += 1
        
        return " ".join(result)
    
    def generate_dataset(self, num_samples: int, output_file: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Generate a dataset of training samples.
        
        Args:
            num_samples: Number of samples to generate
            output_file: Optional file path to save JSON dataset
        
        Returns:
            List of training samples
        """
        dataset = []
        scenarios = list(CUSTOMER_CONTEXTS.keys()) + ["general"]
        
        # Ensure balanced representation
        samples_per_scenario = num_samples // len(scenarios)
        remainder = num_samples % len(scenarios)
        
        for scenario in scenarios:
            count = samples_per_scenario
            if scenario == scenarios[0]:  # Add remainder to first scenario
                count += remainder
            
            for _ in range(count):
                sample = self.generate_training_sample(scenario)
                dataset.append(sample)
        
        # Shuffle
        random.shuffle(dataset)
        
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(dataset, f, indent=2)
            print(f"Generated {len(dataset)} training samples and saved to {output_file}")
        
        return dataset


# Main entry point moved to generate_data.py

