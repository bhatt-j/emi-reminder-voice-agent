# Manual test calls

Five calls to run in the LiveKit Agents Playground. You play the borrower; the agent calls as Janvi.
Set the borrower with `LOAN_ID` in `.env`, restart the agent, and say the lines below (or anything similar).

After each call, check `data/call_outcomes.csv` (or the `call_outcomes` tab in the Google Sheet).

| # | LOAN_ID | Borrower | You say | Expected row |
|---|---|---|---|---|
| 1 | LAP-HYD-0001 | Ramesh Reddy | "అవునండి, నేనే రమేష్." then "వచ్చే శుక్రవారం కడతాను." (Yes, I'm Ramesh. I'll pay next Friday.) | `PROMISED_TO_PAY`, date = next Friday |
| 2 | LAP-VJA-0002 | Lakshmi Devi | "నేను పదో తారీఖు నే యూపీఐ లో కట్టేశాను." (I already paid by UPI on the 10th.) | `ALREADY_PAID`, notes mention UPI and the 10th |
| 3 | LAP-GNT-0003 | Venkatesh Naidu | "ఈ నెల బిజినెస్ అస్సలు బాలేదు, కట్టలేను." (Business has been very bad this month, I can't pay.) | `ESCALATED`, `FINANCIAL_HARDSHIP`; agent says Ravi Teja will call back |
| 4 | LAP-WGL-0004 | Sridevi Goud | "ఈఎంఐ పద్దెనిమిది వేల ఐదు వందలు కాదు, తప్పు అమౌంట్." (The EMI isn't 18,500, the amount is wrong.) | `ESCALATED`, `DISPUTE`; agent says Anil Kumar will call back |
| 5 | LAP-HYD-0001 | (someone else) | "రమేష్ ఇంట్లో లేరు, నేను వాళ్ళ అన్నయ్య ని." (Ramesh isn't home, I'm his brother.) | `WRONG_PERSON`; agent says **nothing** about the loan |

## Check on every call

- [ ] Janvi greets first, names the borrower and the RM, and asks who is speaking.
- [ ] Amount and due date are said only after the borrower confirms who they are.
- [ ] Numbers and dates are spoken in Telugu words.
- [ ] No threats, no mention of the property or legal action.
- [ ] Exactly one outcome row per call, and the call ends by itself after the goodbye.
- [ ] For handovers: the agent's console shows a `HANDOFF ... -> RM ...` warning.
- [ ] Reply delay (you stop speaking → Janvi starts): note it; aim for under 3 seconds.

## Recording for the submission

Call 3 (money trouble → handover) shows the whole brief in one call: greeting, amount and due date,
asking when they will pay, writing to the sheet, and handing over to a person.
