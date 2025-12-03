# Receptionist Agent Architecture

## Overview

This system implements an AI receptionist agent for Lumina Spa & Salon using the OpenAI Agents SDK, following the architecture pattern from the [consulting-agent](https://github.com/Jasonhadzi/consulting-agent) repository, simplified for a single-agent use case.

The agent is trained using **synthetic data generation** and **few-shot prompting**. See [TRAINING.md](TRAINING.md) for detailed training documentation.

## Architecture Pattern

The system uses a **single receptionist agent with tools** pattern:

1. **Receptionist Agent** - Main agent that handles all customer interactions directly
2. **Tools** - Function tools for actions (booking, cancellation, availability checks)
3. **CSV Storage** - Bookings stored in `data/bookings.csv`

This is simpler than the consulting-agent's multi-agent architecture because:
- Receptionist tasks are more straightforward (book, cancel, inquire)
- Single agent can handle all interactions effectively
- Tools provide the necessary action capabilities
- No orchestrator needed for a single agent system

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Customer Query                            │
│  "I need to book a massage with Sarah for tomorrow"         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│           Receptionist Agent                                │
│  - Understands intent                                       │
│  - Uses appropriate tools                                    │
│  - Maintains conversation flow                              │
│  - Provides empathetic responses                            │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
        ┌────────────┴────────────┐
        │                         │
        ▼                         ▼
┌───────────────┐        ┌───────────────┐
│   Tools       │        │   CSV Storage │
│               │        │               │
│ - create_     │◄───────┤ bookings.csv  │
│   booking     │        │               │
│ - cancel_     │        └───────────────┘
│   booking     │
│ - check_      │
│   availability│
│ - get_booking │
│   _info       │
│ - list_       │
│   bookings    │
└───────────────┘
```

## File Structure

```
receptionist-agent/
├── core/                      # Core utilities and business logic
│   ├── __init__.py
│   ├── tools.py              # Function tools (booking, cancellation, etc.)
│   ├── utils.py              # Shared utilities
│   └── business_context.py   # Business rules and context
├── receptionist_agents/       # Agent implementation
│   ├── __init__.py
│   └── config.py             # Agent builder and ReceptionistAgent class
├── prompts/                   # System prompts
│   └── receptionist_base.md  # Agent system prompt
├── data_generators/           # Training data generation
│   ├── __init__.py
│   ├── data_generator.py     # Synthetic data generator
│   ├── data_converter.py     # Convert to fine-tuning format
│   └── generate_data.py      # CLI for data generation
├── training/                  # Evaluation tools
│   ├── __init__.py
│   └── evaluator.py          # Agent evaluation
├── examples/                  # Usage examples
│   └── basic_usage.py        # Basic usage example
├── data/                      # Data storage
│   └── bookings.csv          # Booking records (auto-created)
├── run_receptionist_agent.py  # Main entry point
├── requirements.txt           # Dependencies
├── .env.example              # Environment variables template
└── README.md                 # Documentation
```

## Key Components

### 1. Receptionist Agent (`receptionist_agents/config.py`)

Main agent that:
- Processes customer queries directly
- Uses appropriate tools based on intent
- Maintains conversation context
- Provides empathetic, professional responses

The `ReceptionistAgent` class is a simple wrapper around the OpenAI Agent that:
- Builds the agent with tools and prompts
- Handles agent execution
- Returns structured responses

### 2. Tools (`core/tools.py`)

Function tools that perform actions:

- **`create_booking`** - Creates new appointment, saves to CSV
- **`cancel_booking`** - Cancels appointment, updates CSV
- **`check_availability`** - Checks available time slots
- **`get_booking_info`** - Retrieves booking details
- **`list_bookings`** - Lists bookings for a client or date

All tools use Pydantic models for type safety and validation.

### 3. CSV Storage (`data/bookings.csv`)

Stores booking records with columns:
- `booking_id` - Unique identifier
- `client_name` - Customer name
- `service` - Service name
- `staff` - Staff member
- `date` - Appointment date (YYYY-MM-DD)
- `time` - Appointment time (HH:MM)
- `duration` - Duration in minutes
- `status` - confirmed/cancelled
- `created_at` - Timestamp
- `cancelled_at` - Cancellation timestamp

### 4. Prompts (`prompts/receptionist_base.md`)

System prompt that defines:
- Agent personality (warm, professional, empathetic)
- Business context (staff, services, policies)
- Workflow guidelines
- Example interactions

### 5. Core Utilities (`core/`)

- **`business_context.py`** - Business rules, staff info, services, policies
- **`utils.py`** - Shared utilities (retry logic, date parsing, etc.)

## Execution Flow

1. **Customer Query** → `run_receptionist_agent.py`
2. **Receptionist Agent** → Processes query, identifies intent
3. **Tool Selection** → Agent selects appropriate tool(s)
4. **Tool Execution** → Tool performs action (reads/writes CSV)
5. **Response Generation** → Agent formulates response
6. **Return to Customer** → Final response delivered

## Example Workflow

**Customer**: "I need to book a Swedish massage with Sarah for tomorrow at 2pm"

1. Receptionist Agent understands: booking intent, service, staff, date, time
2. Agent calls `check_availability` tool
3. Tool checks CSV for conflicts
4. If available, agent calls `create_booking` tool
5. Tool creates booking, writes to CSV
6. Agent generates confirmation message
7. Response: "Booking confirmed! Your booking ID is BK202501011400..."

## Key Design Patterns

### 1. Agent-as-Tool Pattern

Tools are wrapped as function tools using `@FunctionTool`:

```python
@FunctionTool(name_override="create_booking", ...)
def create_booking(input: BookingInput) -> Dict[str, Any]:
    # Create booking logic
    # Write to CSV
    return result
```

**Benefits**:
- Clear tool interface for LLM
- Type safety with Pydantic models
- Easy to test and maintain

### 2. CSV-Based Storage

Simple, file-based storage for bookings:
- No database required
- Easy to inspect and debug
- Can be migrated to database later

### 3. Retry with Rate Limit Handling

Automatic retry for rate limit errors:
- Exponential backoff
- Parses wait time from error messages
- Keeps session alive during retries

### 4. Simplified Single-Agent Architecture

No orchestrator wrapper needed:
- Direct agent usage
- Simpler code path
- Easier to understand and maintain
- Can add orchestrator later if multi-agent needed

## Extensibility

### Adding New Tools

1. Create function in `core/tools.py` with `@FunctionTool` decorator
2. Add Pydantic model for input
3. Add to `RECEPTIONIST_TOOLS` list in `core/tools.py`
4. Update prompt in `prompts/receptionist_base.md` if needed

### Adding Multi-Agent Support

If needed in the future:
1. Create specialized agents (booking_agent, cancellation_agent)
2. Add orchestrator to coordinate agents
3. Follow consulting-agent pattern for agent coordination

## Error Handling

- **Rate Limits**: Automatic retry with exponential backoff
- **Tool Failures**: Graceful error messages to customer
- **Missing Data**: Clear error messages, suggestions
- **CSV Errors**: File creation if missing, error handling

## Performance Considerations

- **Model Selection**: GPT-4o-mini for cost efficiency
- **CSV Caching**: Could add in-memory cache for frequent reads

## Usage Examples

### Basic Usage

```python
from receptionist_agents import ReceptionistAgent

agent = ReceptionistAgent()
response = agent.process("I need to book a massage")
print(response['response'])
```

### Interactive Mode

```bash
python run_receptionist_agent.py --interactive
```

### Single Question

```bash
python run_receptionist_agent.py --question "I need to book a massage"
```

### Example Script

```bash
python examples/basic_usage.py
```

## Training and Data Generation

### Synthetic Data Generation

The system includes a comprehensive synthetic data generator (`data_generators/data_generator.py`) that creates realistic training data:

**Features:**
- Generates customer utterances with natural speech patterns
- Includes filler words, false starts, self-corrections
- Covers all business scenarios (parking stress, celebrity requests, etc.)
- Annotates with intent, entities, sentiment, context

**Data Format:**
```json
{
  "utterance": "Customer's natural speech",
  "intent": "book_appointment | cancel_appointment | inquiry",
  "slots": {"service": "...", "staff": "...", ...},
  "sentiment": "Positive | Neutral | Negative | Urgent",
  "context_tag": "parking_stress | celebrity_request | ..."
}
```

### Training Approach

**Current: Few-Shot Prompting**
- Agent uses comprehensive system prompt with business context
- No fine-tuning required - works immediately
- System prompt in `prompts/receptionist_base.md` contains all business knowledge
- Tools provide action capabilities

**Optional: Fine-Tuning**
- Synthetic data can be converted to fine-tuning format
- Use `data_generators/data_converter.py` to convert
- Fine-tune OpenAI model for better domain understanding
- See `TRAINING.md` for complete workflow

### How Data Generation Ties to Agent

1. **Synthetic Data** → Informs prompt design and business context
2. **System Prompt** → Contains business knowledge from data scenarios
3. **Agent** → Uses prompt + tools to handle customer interactions
4. **Fine-Tuning** (optional) → Trains model on synthetic data for better performance

See [TRAINING.md](TRAINING.md) for detailed training documentation.

## Future Enhancements

1. **Database Migration**: Move from CSV to SQLite/PostgreSQL
2. **Multi-Agent**: Add specialized agents if complexity increases
3. **Calendar Integration**: Real calendar system instead of CSV
4. **SMS/Email**: Notifications for bookings/cancellations
5. **Analytics**: Track booking patterns, popular services
6. **Fine-Tuning**: Implement fine-tuning workflow for production
7. **Orchestrator**: Add orchestrator if multi-agent coordination needed
