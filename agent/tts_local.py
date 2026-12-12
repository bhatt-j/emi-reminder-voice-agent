"""Local Telugu text-to-speech for LiveKit, running on this machine.

Two open models are supported:
- parler: AI4Bharat Indic Parler-TTS (Apache 2.0). Natural voice, slower.
  Gated on Hugging Face: accept its terms and run `hf auth login` once.
- mms:    Meta MMS-TTS Telugu (CC-BY-NC 4.0). Fast but more robotic; non-commercial only.
"""

import asyncio
import threading
import uuid
from typing import Literal, Protocol

import numpy as np
import torch
from livekit.agents import APIConnectOptions, tts
from livekit.agents.types import DEFAULT_API_CONNECT_OPTIONS

PARLER_MODEL = "ai4bharat/indic-parler-tts"
MMS_MODEL = "facebook/mms-tts-tel"

# Indic Parler-TTS picks the voice from a plain-language description.
PARLER_VOICE = (
    "Lalitha speaks in a calm, warm and polite voice at a moderate pace. "
    "The recording is very clear with no background noise."
)


def pick_device() -> str:
    return "mps" if torch.backends.mps.is_available() else "cpu"


class Backend(Protocol):
    sample_rate: int

    def generate(self, text: str) -> np.ndarray: ...


class MmsBackend:
    def __init__(self, device: str) -> None:
        from transformers import AutoTokenizer, VitsModel

        self.device = device
        self.tokenizer = AutoTokenizer.from_pretrained(MMS_MODEL)
        self.model = VitsModel.from_pretrained(MMS_MODEL).to(device)
        self.sample_rate = self.model.config.sampling_rate

    @torch.inference_mode()
    def generate(self, text: str) -> np.ndarray:
        inputs = self.tokenizer(text, return_tensors="pt").to(self.device)
        return self.model(**inputs).waveform[0].float().cpu().numpy()


class ParlerBackend:
    def __init__(self, device: str, voice: str = PARLER_VOICE) -> None:
        from parler_tts import ParlerTTSForConditionalGeneration
        from transformers import AutoTokenizer

        self.device = device
        self.model = ParlerTTSForConditionalGeneration.from_pretrained(PARLER_MODEL).to(device)
        self.tokenizer = AutoTokenizer.from_pretrained(PARLER_MODEL)
        self.description_tokenizer = AutoTokenizer.from_pretrained(
            self.model.config.text_encoder._name_or_path
        )
        self.description = self.description_tokenizer(voice, return_tensors="pt").to(device)
        self.sample_rate = self.model.config.sampling_rate

    @torch.inference_mode()
    def generate(self, text: str) -> np.ndarray:
        prompt = self.tokenizer(text, return_tensors="pt").to(self.device)
        audio = self.model.generate(
            input_ids=self.description.input_ids,
            attention_mask=self.description.attention_mask,
            prompt_input_ids=prompt.input_ids,
            prompt_attention_mask=prompt.attention_mask,
        )
        return audio[0].float().cpu().numpy()


def to_pcm16(audio: np.ndarray) -> bytes:
    return (np.clip(audio, -1.0, 1.0) * 32767).astype(np.int16).tobytes()


class LocalTTS(tts.TTS):
    """LiveKit TTS that turns each sentence into audio with a local model."""

    def __init__(self, model: Literal["parler", "mms"] = "parler", device: str | None = None) -> None:
        device = device or pick_device()
        self.backend: Backend = ParlerBackend(device) if model == "parler" else MmsBackend(device)
        self._lock = threading.Lock()  # one generation at a time on the model
        self.backend.generate("నమస్కారం")  # warm-up: the first run is several times slower
        super().__init__(
            capabilities=tts.TTSCapabilities(streaming=False),
            sample_rate=self.backend.sample_rate,
            num_channels=1,
        )

    @property
    def model(self) -> str:
        return PARLER_MODEL if isinstance(self.backend, ParlerBackend) else MMS_MODEL

    @property
    def provider(self) -> str:
        return "local"

    def generate_pcm(self, text: str) -> bytes:
        with self._lock:
            return to_pcm16(self.backend.generate(text))

    def synthesize(
        self, text: str, *, conn_options: APIConnectOptions = DEFAULT_API_CONNECT_OPTIONS
    ) -> "LocalChunkedStream":
        return LocalChunkedStream(tts=self, input_text=text, conn_options=conn_options)


class LocalChunkedStream(tts.ChunkedStream):
    def __init__(self, *, tts: LocalTTS, input_text: str, conn_options: APIConnectOptions) -> None:
        super().__init__(tts=tts, input_text=input_text, conn_options=conn_options)
        self._local_tts = tts

    async def _run(self, output_emitter: tts.AudioEmitter) -> None:
        output_emitter.initialize(
            request_id=uuid.uuid4().hex,
            sample_rate=self._local_tts.sample_rate,
            num_channels=1,
            mime_type="audio/pcm",
        )
        # Run the model in a thread so the call's audio loop is not blocked.
        pcm = await asyncio.to_thread(self._local_tts.generate_pcm, self._input_text)
        output_emitter.push(pcm)
        output_emitter.flush()
