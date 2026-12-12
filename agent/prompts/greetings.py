"""The agent's opening line, varied from call to call."""

import random

from agent.models import Borrower
from agent.prompts.persona import AGENT_NAME_TE, COMPANY_TE

# Opening lines; one is picked at random so calls do not all sound the same.
GREETINGS = [
    f"నమస్కారం అండి, నేను {COMPANY_TE} నుండి {AGENT_NAME_TE} మాట్లాడుతున్నాను.",
    f"నమస్తే అండి, నా పేరు {AGENT_NAME_TE}, {COMPANY_TE} నుండి కాల్ చేస్తున్నాను.",
    f"హలో అండి, {COMPANY_TE} నుండి {AGENT_NAME_TE} ని మాట్లాడుతున్నా.",
    f"నమస్కారం, {AGENT_NAME_TE} ని అండి, {COMPANY_TE} నుండి.",
]


def greeting_instruction(borrower: Borrower) -> str:
    """Instruction for the agent's first turn, with a randomly chosen opening line."""
    return (
        f'Start the call. Open with this line, or a natural variation of it: "{random.choice(GREETINGS)}" '
        f"Then, in your own words, say you are calling on behalf of {borrower.rm_name}, and ask "
        f'if you are speaking with {borrower.name} ("{borrower.name.split()[0]} గారు"). '
        "Sound warm and natural, like a real phone call. Do not mention the loan yet."
    )
