# EMI Reminder Voice Agent (Telugu)

A demo voice agent that calls a borrower in Telugu, reminds them of their EMI amount and due date, asks when they will pay, writes the answer to a sheet, and hands over to a person if the borrower mentions a dispute or money trouble.

## Tech stack

| Part | Choice |
|---|---|
| Voice framework | LiveKit Agents |
| Speech to text | Whisper large-v3 (Groq) |
| LLM | gpt-oss-120b (Groq) |
| Text to speech | AI4Bharat Indic Parler-TTS (local) |
| Voice activity detection | Silero VAD |
| Sheet | Google Sheets |

## Project structure

```
agent/   voice agent code
data/    sample borrower data
docs/    cost and architecture notes
tests/   tests
```

## Setup

_To be added._

## Run

_To be added._

## Cost per minute

_To be added._

---

© 2026. All rights reserved. This code is shared for review only; no licence is granted to use, copy or distribute it.
