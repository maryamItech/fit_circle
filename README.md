# FitCircle Booking Assistant (Demo)

A small Python assistant for FitCircle fictional sports booking availability in Damascus.

## Features
- Extracts booking details from Syrian Arabic, English, and mixed-language messages using Gemini.
- Calculates relative dates in Python using Damascus time.
- Generates fictional availability for five Damascus areas over the next seven days.
- Confirms an exact demo match, suggests alternative slots or areas, or asks a short follow-up when required details are missing.
- Includes 11 example customer messages for testing.

## Setup
Python 3.11 recommended.

```bash
python -m venv .venv

# Windows PowerShell:
.venv\Scripts\activate

pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and add your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Keep `.env` private and never commit it to GitHub.

## Run
From the project root:

```bash
python -m src.main
```

Type a customer message. Type `exit` to stop.

## Run the test messages

```bash
python tests/run_tests.py
```

The test script processes the example messages and saves the results to:

```text
results/test_results.csv
```

The tests call the configured Gemini model and may use API quota.

## Design Choices
- The LLM extracts customer intent and booking details; Python handles date calculations and availability checks.
- Availability is generated as fictional JSON data for five Damascus areas over a seven-day period.
- Missing required booking details trigger a short follow-up question.
- Alternative suggestions prioritize the requested area and then the closest available time.
- Confirmations are demo confirmations only; no real reservation is created.

## Known Limitations
- Venue names and availability slots are fictional demo data.
- The system is not connected to real venues, WhatsApp, payments, or a production reservation database.
- The date parser supports common relative dates and weekday names, but not every natural-language date expression.
- Exact start time and duration are required; broad phrases such as “evening” may need clarification.
- Some Arabic date expressions, such as “مبارح”, may not yet be handled consistently.

## AI Tools Used
- **Gemini** was used to extract booking details from Arabic, English, and mixed-language customer messages.
- **ChatGPT** assisted with code development, debugging, test design, and README preparation.
- The extracted results were reviewed and corrected in Python, especially date handling and availability validation.
