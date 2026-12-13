# EMI Reminder Voice Agent (Telugu)

A voice agent that calls a borrower in Telugu, reminds them of their EMI amount and due date, asks
when they will pay, writes the answer to a sheet, and hands over to their relationship manager (RM)
if the borrower mentions a dispute or money trouble.

## Demo

**▶ [Watch the test call recording (Google Drive)](https://drive.google.com/file/d/16Oe4D8uTFldmPgwWz9RLIgQjQeO8H0Gq/view?usp=sharing)**

Borrower Venkatesh Naidu (LAP-GNT-0003, 17 days overdue) says business is bad and he cannot pay.
The agent greets him, confirms who he is, states the EMI and due date, asks when he will pay, hands
over to his RM Ravi Teja, and writes the outcome row. More in [demo/README.md](demo/README.md).

Outcomes from the first live test calls: [data/call_outcomes.csv](data/call_outcomes.csv).

## How a call works

```
Borrower (browser, WebRTC audio)
        │  speech
        ▼
Silero VAD ─► Whisper large-v3 (Groq) ─► gpt-oss-120b (Groq) ─► local Telugu TTS ─► speech back
                                              │ tool calls
                                              ▼
                              outcome row ─► Google Sheet / CSV
```

1. **Greet**: the agent ("Janvi" from Optimo Capital) speaks first, with a varied opening line, names
   the RM it is calling for, and asks if it is speaking with the borrower.
2. **Confirm identity**: if someone else answers, it says nothing about the loan.
3. **Remind**: EMI amount, due date and any overdue amount, spoken in Telugu words.
4. **Ask when they will pay**, then record exactly one outcome and end the call:

| Tool | When | Row written |
|---|---|---|
| `record_payment_promise` | Borrower gives a date (rejects invalid or past dates) | `PROMISED_TO_PAY` + date |
| `mark_already_paid` | Borrower says they paid; asks how and when | `ALREADY_PAID` |
| `handoff_to_human` | Dispute, money trouble, asks for a person, or upset | `ESCALATED` + reason |
| `schedule_callback` | Borrower is busy | `CALLBACK` |
| `mark_wrong_person` | Someone else answered | `WRONG_PERSON` |
| `end_call` | After the outcome is recorded | (ends the call) |

Guardrails in the prompt: no threats or pressure, no mention of the property or legal action, stay on
the EMI, and never reveal loan details before identity is confirmed.

**Handover**: in this demo the handover is the `ESCALATED` row (with the reason and what the borrower
said) plus a `HANDOFF` alert naming the RM. In production it would transfer the call or notify the RM.

## Tech stack

All open source or open-weight models.

| Part | Choice | Notes |
|---|---|---|
| Voice framework | [LiveKit Agents](https://github.com/livekit/agents) 1.9 | Apache 2.0 |
| Speech to text | Whisper large-v3, hosted on Groq | Open-weight |
| LLM | gpt-oss-120b, hosted on Groq | Open-weight, Apache 2.0 |
| Text to speech | Meta MMS-TTS Telugu (used in the demo) or AI4Bharat Indic Parler-TTS, both run locally | Set with `TTS_MODEL=mms` or `parler`. MMS is CC-BY-NC (non-commercial); Parler is Apache 2.0 |
| Voice activity detection | Silero VAD | Runs locally |
| Outcomes | Google Sheets, or `data/call_outcomes.csv` when no sheet is set up (used in the demo) | |

The call runs in the browser through LiveKit. In production, LiveKit SIP connects the same agent to
a phone number with no change to the agent code.

## Project structure

```
agent/
  main.py          entry point: loads the borrower, builds the session, starts the call
  config.py        settings from .env
  store.py         read borrowers, write outcomes (Google Sheets or CSV)
  tts_local.py     local Telugu TTS (MMS / Indic Parler) as a LiveKit TTS
  models/          Borrower, CallOutcome
  prompts/         call instructions, agent persona, opening lines
  tools/           one file per tool, plus the shared call state
data/              sample borrowers and call outcomes
demo/              link to the test call recording
docs/              manual test call script
tests/             unit tests (offline, no keys needed)
```

## Setup

Needs Python 3.12, [uv](https://docs.astral.sh/uv/), and free accounts on
[LiveKit Cloud](https://cloud.livekit.io) and [Groq](https://console.groq.com).

```bash
uv venv --python 3.12
uv pip install -r requirements.txt
cp .env.example .env            # add LiveKit and Groq keys
.venv/bin/python -m agent.main download-files    # Silero VAD model, once
```

Optional:
- **Google Sheets**: create a service account, share the sheet with it, put its JSON key at
  `credentials/service-account.json` and set `SHEET_ID`. The sheet needs a `borrowers` tab
  (import `data/sample_borrowers.csv`); a `call_outcomes` tab is created on the first call.
- **Indic Parler-TTS**: accept the model's terms on Hugging Face, run `.venv/bin/hf auth login`,
  and set `TTS_MODEL=parler` (3.8 GB download on first run).

## Run

```bash
.venv/bin/python -m agent.main dev
```

Open the [LiveKit Agents Playground](https://agents-playground.livekit.io), connect to your LiveKit
project and speak as the borrower. Choose who is called with `LOAN_ID` in `.env` (see
`data/sample_borrowers.csv`), and follow [docs/TEST_SCRIPT.md](docs/TEST_SCRIPT.md) for the five
test calls.

Tests:

```bash
.venv/bin/python -m pytest
```

## Cost per minute

_To be added._

---

© 2026. All rights reserved. This code is shared for review only; no licence is granted to use, copy or distribute it.
