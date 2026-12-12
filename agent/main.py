"""Minimal LiveKit voice agent: Telugu speech in, Telugu text out.

Text-to-speech is added in a later step, so for now the agent's replies
appear as text in the LiveKit playground transcript.

Run:  python -m agent.main dev
"""

import logging

from dotenv import load_dotenv
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, JobProcess, cli, room_io
from livekit.plugins import groq, silero

from agent.config import PROJECT_ROOT, get_settings

# LiveKit's CLI reads LIVEKIT_URL / API key / secret from the environment.
load_dotenv(PROJECT_ROOT / ".env")

logger = logging.getLogger("emi-agent")


def prewarm(proc: JobProcess) -> None:
    """Load the voice activity detector once per worker process, before calls arrive."""
    proc.userdata["vad"] = silero.VAD.load()


server = AgentServer(setup_fnc=prewarm)


class ReminderAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=(
                "You are a polite voice assistant. Speak only in Telugu. "
                "Keep every reply to one or two short sentences."
            )
        )


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    settings = get_settings()

    session = AgentSession(
        vad=ctx.proc.userdata["vad"],
        stt=groq.STT(
            model=settings.stt_model,
            language=settings.language,
            api_key=settings.groq_api_key,
        ),
        llm=groq.LLM(model=settings.llm_model, api_key=settings.groq_api_key),
        turn_handling={"turn_detection": "vad"},
    )

    await session.start(
        agent=ReminderAgent(),
        room=ctx.room,
        room_options=room_io.RoomOptions(audio_output=False),  # no TTS yet
    )
    await session.generate_reply(instructions="Greet the user in Telugu and ask how they are.")


if __name__ == "__main__":
    cli.run_app(server)
