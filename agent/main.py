"""emi voice agent: Telugu speech in, Telugu speech out.
Run:  python -m agent.main dev
"""

import asyncio
import json
import logging
from collections.abc import AsyncIterable
from datetime import date

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    JobProcess,
    ModelSettings,
    UserInputTranscribedEvent,
    cli,
)
from livekit.plugins import groq, silero

from agent.config import PROJECT_ROOT, get_settings
from agent.models import Borrower
from agent.prompts import build_instructions, greeting_instruction
from agent.store import get_store
from agent.tools import CallState, build_tools
from agent.tts_local import LocalTTS

# LiveKit's CLI reads LIVEKIT_URL / API key / secret from the environment.
load_dotenv(PROJECT_ROOT / ".env")

logger = logging.getLogger("emi-agent")


def prewarm(proc: JobProcess) -> None:
    """Load the models once per worker process, before a call arrives."""
    proc.userdata["vad"] = silero.VAD.load()
    proc.userdata["tts"] = LocalTTS(get_settings().tts_model)


server = AgentServer(
    setup_fnc=prewarm,
    num_idle_processes=1,  # keep one process with models loaded, ready for the next call
    initialize_process_timeout=180,  # loading the local TTS model takes longer than the 10 s default
)


class ReminderAgent(Agent):
    def __init__(self, borrower: Borrower, today: date) -> None:
        self.borrower = borrower
        super().__init__(instructions=build_instructions(borrower, today), tools=build_tools())

    async def on_enter(self) -> None:
        # The agent speaks first, like an outbound call.
        await self.session.generate_reply(instructions=greeting_instruction(self.borrower))

    async def tts_node(self, text: AsyncIterable[str], model_settings: ModelSettings):
        """Log each full reply from the LLM before it is spoken, then speak it as usual."""

        async def logged_text() -> AsyncIterable[str]:
            parts: list[str] = []
            async for chunk in text:
                parts.append(chunk)
                yield chunk
            logger.info("AGENT says: %s", "".join(parts).strip())

        frame: rtc.AudioFrame
        async for frame in Agent.default.tts_node(self, logged_text(), model_settings):
            yield frame


def loan_id_for(ctx: JobContext, default: str) -> str:
    """The loan to call: from the call request's metadata ({"loan_id": ...}) if given."""
    try:
        return json.loads(ctx.job.metadata or "{}").get("loan_id") or default
    except json.JSONDecodeError:
        return default


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    settings = get_settings()
    store = get_store(settings)
    loan_id = loan_id_for(ctx, settings.loan_id)
    borrower = await asyncio.to_thread(store.get_borrower, loan_id)
    state = CallState(borrower=borrower, store=store, today=date.today())
    logger.info("Calling %s (%s), RM %s", borrower.name, borrower.loan_id, borrower.rm_name)

    session = AgentSession[CallState](
        userdata=state,
        vad=ctx.proc.userdata["vad"],
        stt=groq.STT(
            model=settings.stt_model,
            language=settings.language,
            api_key=settings.groq_api_key,
        ),
        llm=groq.LLM(model=settings.llm_model, api_key=settings.groq_api_key),
        tts=ctx.proc.userdata["tts"],
        turn_handling={"turn_detection": "vad"},
    )

    @session.on("user_input_transcribed")
    def log_user_speech(ev: UserInputTranscribedEvent) -> None:
        if ev.is_final:
            logger.info("USER said: %s", ev.transcript.strip())

    await session.start(agent=ReminderAgent(borrower, state.today), room=ctx.room)


if __name__ == "__main__":
    cli.run_app(server)
