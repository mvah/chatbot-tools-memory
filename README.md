# ChatBot with Tools, Memory & Improvement Loop
**Author:** Fabrice Mvah — AI in Finance, Johns Hopkins

## What This Project Demonstrates

| Part | Feature | Key Concept |
|------|---------|-------------|
| 1 | Basic chatbot | Context rot (truncated history) |
| 2 | + Web search tool | Real-time information retrieval |
| 3 | + Write-to-file tool | Persistent long-term memory |
| 4 | Reader agent | Consuming stored memory for analysis |
| 5 | Improvement loop | Autonomous self-review every 15 min |

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env
jupyter notebook assignment.ipynb
```

## Running the Improvement Loop

```bash
# Default (15-minute interval)
python improvement_loop.py

# Quick test (60s interval, 2 iterations)
python improvement_loop.py --interval=60 --max=2

# Stop: delete the flag file or Ctrl+C
del LOOP_RUNNING.flag
```

## Project Structure

```
chatbot-tools-memory/
├── assignment.ipynb        # Main notebook (Parts 1–5 demos)
├── improvement_loop.py     # Part 5 — autonomous improvement loop
├── memory/                 # Created by Part 3 — saved research files
├── IMPROVEMENT_NOTES.md    # Created by Part 5 — loop suggestions
├── requirements.txt
├── .env.example
└── README.md
```

## Model Used
`claude-haiku-4-5-20251001` — fast and cost-efficient for continuous agentic loops.
