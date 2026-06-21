# AI Agent Toolkit

A collection of **deterministic Python tools** that empower autonomous AI agents to interact with the real world, calculate business logic, and process files.

## Philosophy

In the [Agentic Assistant Framework](https://github.com/jugripa/agentic-assistant-template), AI agents are responsible for reasoning and orchestration, but they should **never** be trusted to do math, parse complex documents, or manage APIs purely through text. 

This repository contains the deterministic "hands" of the agent — small, specialized Python scripts that guarantee accurate execution.

## Tools Included

### 1. Document Converter (`document_converter/`)
A wrapper around Microsoft's `markitdown` utility that allows agents to seamlessly convert complex business documents into LLM-friendly markdown.
- **Supports:** PDF, Word (.docx), Excel (.xlsx), PowerPoint (.pptx)
- **Usage:** Used by agents during the *Discovery Phase* to ingest client materials before analysis.

### 2. Google Calendar Engine (`calendar_engine/`)
An OAuth2-authenticated integration allowing agents to interact directly with Google Calendar.
- **Features:** Read availability, schedule meetings, parse invitees.
- **Usage:** Powers the Executive Assistant agent's scheduling skill without relying on hallucination-prone date math.

### 3. Sales & Consulting Engine (`sales_engine/`)
Business logic calculators used by the Sales AI to generate deterministic proposals.
- **`roi_calculator.py`**: Computes projected ROI for AI automation implementations based on current labor costs, error rates, and software licensing.
- **`wave_prioritizer.py`**: A scoring algorithm that sorts proposed AI features into implementation "Waves" (Quick Wins, Core Infrastructure, Moonshots) based on effort vs. impact.

## Setup & Usage

Each tool is designed to be called directly via the command line by an AI agent using a `run_command` or similar IDE tool.

```bash
# Convert a client brief to markdown
python document_converter/convert.py /path/to/client_brief.pdf

# Calculate ROI for a proposal
python sales_engine/roi_calculator.py --current-cost 150000 --expected-automation 0.40 --license-cost 2000
```

*Note: The Calendar Engine requires a `credentials.json` file from Google Cloud Console to operate.*

## License
MIT
