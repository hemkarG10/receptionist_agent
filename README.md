# Lumi - AI Receptionist Agent

An intelligent AI receptionist agent for Lumina Spa & Salon built with OpenAI Agents SDK. Handles customer interactions, bookings, cancellations, and inquiries using a simplified single-agent architecture.

## Architecture

This project follows the architecture pattern from the [consulting-agent](https://github.com/Jasonhadzi/consulting-agent) repository, simplified for a single-agent use case.

- **Single Receptionist Agent** with function tools (no orchestrator needed)
- **CSV-based Storage** for bookings (`data/bookings.csv`)
- **Tool-based Actions** for booking, cancellation, availability checks

## Project Structure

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
│   └── receptionist_base.md   # Agent system prompt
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
├── .env.example              # Environment template
└── ARCHITECTURE.md           # Detailed architecture docs
```

## Features

- **Natural Language Understanding**: Processes customer queries with context
- **Booking Management**: Create, cancel, and check bookings via CSV
- **Availability Checking**: Real-time availability queries
- **Policy Enforcement**: Handles cancellation fees, lateness policies
- **Synthetic Data Generation**: Realistic training data generator with business scenarios
- **Training Support**: Data converter for fine-tuning (optional)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd receptionist-agent
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add: OPENAI_API_KEY=your_key_here
   ```

## Usage

### Running the Agent

**Interactive Mode:**
```bash
python run_receptionist_agent.py --interactive
```

**Single Question:**
```bash
python run_receptionist_agent.py --question "I need to book a massage with Sarah"
```

### Example Usage

See `examples/basic_usage.py` for a simple example:

```bash
python examples/basic_usage.py
```

### Generating Training Data

```bash
# Generate 1000 training samples
python data_generators/generate_data.py 1000 -o training_data.json

# Generate 5000 samples for fine-tuning
python data_generators/generate_data.py 5000 -o training_data_large.json
```

### Converting to Fine-Tuning Format

```bash
python data_generators/data_converter.py training_data.json fine_tune_data.jsonl openai
```

## Training and Synthetic Data

### How Synthetic Data Generation Works

The system includes a `CustomerSimulator` that generates realistic training data:

- **Realistic Speech**: Adds filler words, false starts, self-corrections
- **Business Scenarios**: Covers parking stress, celebrity requests, urgent pain, etc.
- **Proper Annotations**: Includes intent, entities, sentiment, context tags
- **Grounds Agent**: Ensures agent understands business-specific references

### Training Approach

**Current Implementation: Few-Shot Prompting**
- Agent uses comprehensive system prompt with business context
- No fine-tuning required - works immediately
- System prompt contains all business knowledge (staff, services, policies)
- Tools provide action capabilities

**Optional: Fine-Tuning**
- Synthetic data can be used to fine-tune the model
- Better domain understanding and consistency
- See `TRAINING.md` for complete workflow

### Complete Training Workflow

1. **Generate Synthetic Data**
   ```bash
   python data_generators/generate_data.py 5000 -o training_data.json
   ```

2. **Convert to Fine-Tuning Format** (if fine-tuning)
   ```bash
   python data_generators/data_converter.py training_data.json fine_tune_data.jsonl openai
   ```

3. **Fine-Tune Model** (optional)
   ```bash
   openai api fine_tunes.create -t fine_tune_data.jsonl -m gpt-3.5-turbo
   ```

4. **Use Fine-Tuned Model** (update `.env` with model ID)

See [TRAINING.md](TRAINING.md) for detailed documentation on:
- How synthetic data generation works
- Training approaches (few-shot vs fine-tuning)
- Complete training workflow
- Data format and scenarios

## Business Context

### Lumina Spa & Salon

- **Location**: Downtown Metro Area (busy, noisy, parking challenges)
- **Vibe**: "Accessible Luxury" - energetic but relaxing
- **Key Challenge**: Parking is terrible; clients often run 10 minutes late

### Staff Members

- **Sarah** (Massage Lead): Local celebrity, booked 3 weeks in advance
- **Mike** (Deep Tissue): Known for "painful but effective" work
- **Elena** (Nails): Very fast, can handle quick appointments
- **Dr. Aesha** (Med-Spa): Only available on Thursdays for Botox/Fillers

### Policies

- **Cancellation**: <24 hours notice = 50% fee
- **Lateness**: >15 mins late = Automatic cancellation

## Tools

The agent uses the following function tools:

1. **`create_booking`** - Creates new appointment, saves to CSV
2. **`cancel_booking`** - Cancels appointment, updates CSV
3. **`check_availability`** - Checks available time slots
4. **`get_booking_info`** - Retrieves booking details
5. **`list_bookings`** - Lists bookings for a client or date

## CSV Storage

Bookings are stored in `data/bookings.csv` with columns:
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

## Development

### Adding New Tools

1. Create function in `core/tools.py` with `@FunctionTool` decorator
2. Add Pydantic model for input validation
3. Add to `RECEPTIONIST_TOOLS` list in `core/tools.py`
4. Update prompt in `prompts/receptionist_base.md` if needed

### Modifying Prompts

Edit `prompts/receptionist_base.md` to change agent behavior.

## Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) - Detailed architecture documentation
- [TRAINING.md](TRAINING.md) - Synthetic data generation and training workflow

## Requirements

- Python 3.12+
- OpenAI API key
- See `requirements.txt` for dependencies

## License

This project is provided as-is for educational and demonstration purposes.
