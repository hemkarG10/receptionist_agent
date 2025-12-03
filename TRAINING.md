# Training Data Generation and Agent Training

## Overview

This document explains how synthetic data generation works and how it's used to train/fine-tune the receptionist agent.

## Synthetic Data Generation

### How It Works

The `data_generators/data_generator.py` module contains a `CustomerSimulator` class that generates realistic customer utterances based on business scenarios.

**Key Features:**
- **Imperfect Speech**: Adds filler words (um, uh, like), false starts, self-corrections
- **Emotional Context**: Varies sentiment (Positive, Neutral, Negative, Urgent)
- **Entity Specificity**: References specific staff and problems
- **Implicit Intent**: Services implied rather than explicitly stated

### Data Format

Each training sample contains:
```json
{
  "utterance": "Customer's raw text with imperfections",
  "intent": "book_appointment | cancel_appointment | inquiry | urgent_request",
  "slots": {
    "service": "Service name",
    "staff": "Staff member",
    "time": "Time preference",
    "date": "Date preference",
    "duration": "Duration constraint",
    "client_name": "Client name if mentioned"
  },
  "sentiment": "Positive | Neutral | Negative | Urgent",
  "context_tag": "parking_stress | celebrity_request | pain_urgent | etc."
}
```

### Scenarios Covered

The generator creates data for these business scenarios:

1. **parking_stress** - Customer running late due to parking
2. **celebrity_request** - Customer wants popular staff (Sarah)
3. **pain_urgent** - Customer in pain, needs urgent help
4. **time_constraint** - Customer has limited time
5. **med_spa_timing** - Customer wants med-spa on wrong day
6. **cancellation_dispute** - Customer disputing cancellation fee
7. **first_time** - First-time caller
8. **regular_customer** - Returning customer

### Generating Data

```bash
# Generate 1000 training samples
python data_generators/generate_data.py 1000 -o training_data.json

# Generate 5000 samples for fine-tuning
python data_generators/generate_data.py 5000 -o training_data_large.json
```

## Training Approaches

### Current Approach: Few-Shot Prompting

**Status**: Currently Active

The agent uses **few-shot prompting** with a comprehensive system prompt:
- System prompt in `prompts/receptionist_base.md` contains business context
- Agent uses OpenAI's base model (GPT-4o-mini) with tools
- No fine-tuning required - works out of the box
- Lower cost, easier to iterate

**How it works:**
1. System prompt provides business context (staff, services, policies)
2. Agent uses tools to perform actions
3. LLM generates responses based on prompt + tools

**Pros:**
- Fast to implement
- No training needed
- Easy to update (just change prompt)
- Lower cost

**Cons:**
- Less consistent than fine-tuned model
- Higher per-request cost
- May not handle edge cases as well

### Alternative Approach: Fine-Tuning

**Status**: Optional Enhancement

For better performance, you can fine-tune a model on the synthetic data:

**Step 1: Generate Training Data**
```bash
python data_generators/generate_data.py 5000 -o training_data.json
```

**Step 2: Convert to Fine-Tuning Format**
```bash
python data_generators/data_converter.py training_data.json fine_tune_data.jsonl openai
```

**Step 3: Fine-Tune Model**
```bash
# Using OpenAI CLI
openai api fine_tunes.create \
  -t fine_tune_data.jsonl \
  -m gpt-3.5-turbo \
  --suffix "lumi-receptionist"

# Wait for training to complete, get model ID
# e.g., ft:gpt-3.5-turbo:org:model-id
```

**Step 4: Use Fine-Tuned Model**
Update `receptionist_agents/config.py`:
```python
RECEPTIONIST_MODEL = "ft:gpt-3.5-turbo:org:your-model-id"
```

**Pros:**
- Better domain understanding
- More consistent responses
- Lower inference costs
- Better handling of edge cases

**Cons:**
- Requires training time (hours)
- Training costs money (~$10-50)
- Less flexible for quick changes

## Data Generation Workflow

```
┌─────────────────────────────────────────────────────────────┐
│           Business Context                                   │
│  (staff, services, policies, scenarios)                     │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│        CustomerSimulator                                      │
│  - Generates realistic utterances                           │
│  - Adds imperfections (filler words, corrections)            │
│  - Varies sentiment and context                             │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│        Training Data (JSON)                                  │
│  {utterance, intent, slots, sentiment, context_tag}         │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
        ▼                         ▼
┌───────────────┐        ┌───────────────┐
│ Few-Shot      │        │ Fine-Tuning    │
│ Prompting     │        │ Format         │
│               │        │                │
│ - System      │        │ - Convert to   │
│   prompt      │        │   JSONL        │
│ - Tools       │        │ - Upload to    │
│ - Base model  │        │   OpenAI       │
│               │        │ - Fine-tune    │
└───────────────┘        └───────────────┘
```

## How Synthetic Data Improves the Agent

### 1. Grounds the Agent in Business Context

The synthetic data ensures the agent understands:
- **Specific staff names** (Sarah, Mike, Elena, Dr. Aesha)
- **Service names** (Swedish Massage, Balayage, Botox)
- **Business scenarios** (parking stress, celebrity requests)
- **Implicit intents** ("gray roots showing" → root touch-up)

### 2. Handles Real-World Speech Patterns

The generator creates data with:
- Filler words: "um", "uh", "like"
- False starts: "Book for Tuesday—no wait, Wednesday"
- Self-corrections: Natural speech patterns
- Emotional context: Urgent, frustrated, happy customers

### 3. Covers Edge Cases

Scenarios like:
- Parking delays
- Celebrity staff requests
- Urgent pain relief
- Cancellation disputes
- Time constraints

## Current Training Status

**Current Implementation:**
- ✅ Synthetic data generator working
- ✅ Data converter to fine-tuning format working
- ✅ Agent uses few-shot prompting (system prompt + tools)
- ⚠️ Fine-tuning not yet implemented (optional)

**To Enable Fine-Tuning:**
1. Generate large dataset (5000+ samples)
2. Convert to fine-tuning format
3. Upload to OpenAI and fine-tune
4. Update model name in config

## Example: Complete Training Workflow

### Step 1: Generate Synthetic Data

```bash
# Generate 5000 diverse training samples
python data_generators/generate_data.py 5000 -o training_data.json
```

This creates samples like:
```json
{
  "utterance": "Um, I'm running like 10 minutes late because parking is terrible down there, can you still take me?",
  "intent": "book_appointment",
  "slots": {"time": "late"},
  "sentiment": "Neutral",
  "context_tag": "parking_stress"
}
```

### Step 2: Convert to Fine-Tuning Format

```bash
python data_generators/data_converter.py training_data.json fine_tune_data.jsonl openai
```

This converts to OpenAI format:
```json
{
  "messages": [
    {"role": "system", "content": "You are Lumi, the AI receptionist..."},
    {"role": "user", "content": "Um, I'm running like 10 minutes late..."},
    {"role": "assistant", "content": "I completely understand - parking..."}
  ]
}
```

### Step 3: Fine-Tune (Optional)

```bash
openai api fine_tunes.create -t fine_tune_data.jsonl -m gpt-3.5-turbo
```

### Step 4: Use Fine-Tuned Model

Update `.env`:
```
RECEPTIONIST_MODEL=ft:gpt-3.5-turbo:org:your-model-id
```

## Data Quality

The synthetic data generator ensures:
- **Realistic utterances** with natural speech patterns
- **Balanced scenarios** across all business contexts
- **Proper annotations** (intent, entities, sentiment)
- **Business-specific** references (staff names, services, policies)

## Integration with Agent

### Few-Shot Prompting (Current)

The agent uses the system prompt which includes:
- Business context from `core/business_context.py`
- Staff information
- Service details
- Policy guidelines

The synthetic data **informs the prompt design** but isn't directly used at runtime.

### Fine-Tuning (Future)

If fine-tuning is enabled:
- Synthetic data is used to train the model
- Model learns patterns from the data
- Better understanding of business-specific scenarios
- More consistent responses

## Best Practices

1. **Generate Diverse Data**: Cover all scenarios and edge cases
2. **Large Dataset**: 5000+ samples for fine-tuning
3. **Quality Over Quantity**: Ensure realistic, annotated data
4. **Iterate**: Generate data for failure cases
5. **Validate**: Use evaluation tools to measure improvement

## Evaluation

Use `training/evaluator.py` to measure agent performance:

```bash
python training/evaluator.py test_data.json
```

Metrics:
- Intent classification accuracy
- Entity extraction F1 score
- Sentiment detection accuracy

## Summary

- **Synthetic Data Generator**: Creates realistic training data with business-specific scenarios
- **Current Training**: Few-shot prompting (system prompt + tools) - **ACTIVE**
- **Optional Training**: Fine-tuning for better performance - **AVAILABLE**
- **Data Format**: JSON with utterance, intent, slots, sentiment, context
- **Integration**: 
  - Data informs system prompt design (business context)
  - Data can be converted to fine-tuning format
  - Agent can generate responses for fine-tuning data

## How It All Ties Together

### Current Workflow (Few-Shot Prompting)

```
Synthetic Data Generator
    ↓
Business Context Extracted
    ↓
System Prompt Created (prompts/receptionist_base.md)
    ↓
Agent Uses Prompt + Tools
    ↓
Handles Customer Interactions
```

**The synthetic data:**
- Informs what scenarios to include in the prompt
- Ensures prompt covers all business cases
- Provides examples of realistic customer speech
- Grounds the agent in business-specific knowledge

### Fine-Tuning Workflow (Optional)

```
Synthetic Data Generator
    ↓
Generate 5000+ Samples
    ↓
Convert to Fine-Tuning Format (uses agent to generate responses)
    ↓
Fine-Tune OpenAI Model
    ↓
Use Fine-Tuned Model
```

**The synthetic data:**
- Directly trains the model
- Teaches model business-specific patterns
- Improves consistency and domain understanding

## Key Point

**The agent IS properly tied to the synthetic data:**
- ✅ Data generator creates realistic, business-grounded examples
- ✅ System prompt incorporates business context from data scenarios
- ✅ Agent uses this context to understand customer requests
- ✅ Data converter can use the agent to generate training responses
- ✅ Fine-tuning infrastructure ready when needed

The synthetic data ensures customers don't just say "Book haircut," but "Book David for a balayage" - and the agent understands the business context.

