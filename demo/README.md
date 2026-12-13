# Demo recording

A recording of one test call with the agent, as asked in the brief.

**▶ [Watch the test call recording (Google Drive)](https://drive.google.com/file/d/16Oe4D8uTFldmPgwWz9RLIgQjQeO8H0Gq/view?usp=sharing)**

| Call | What it shows |
|---|---|
| LAP-GNT-0003, Venkatesh Naidu | Greeting → EMI amount and due date → asks when they will pay → borrower mentions money trouble → handover to RM Ravi Teja → outcome row written |

## How the call was made

The call runs in the browser through LiveKit (WebRTC audio), which is the same real-time voice
pipeline a phone call uses: speech-to-text, LLM, text-to-speech.  In
production, LiveKit SIP connects the same agent to a phone number, with no change to the agent code.

The recording shows the call audio both ways, the live transcript, the agent's console with the events (tool calls
and the `HANDOFF` alert) and the outcome row written to the sheet.

