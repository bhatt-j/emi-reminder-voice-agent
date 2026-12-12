"""emi voice agent: Telugu speech in, Telugu speech out.
Run:  python -m agent.main dev
"""

import logging

from dotenv import load_dotenv
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, JobProcess, cli
from livekit.plugins import groq, silero

from agent.config import PROJECT_ROOT, get_settings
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
        tts=ctx.proc.userdata["tts"],
        turn_handling={"turn_detection": "vad"},
    )

    await session.start(agent=ReminderAgent(), room=ctx.room)
    await session.generate_reply(instructions="Greet the user in Telugu and ask how they are.")


if __name__ == "__main__":
    cli.run_app(server)
