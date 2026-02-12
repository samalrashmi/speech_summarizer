from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

import numpy as np
import sounddevice as sd
from scipy.io import wavfile


class IAudioRecorder(ABC):
    @abstractmethod
    def record(self, seconds: int) -> np.ndarray:
        raise NotImplementedError

    @abstractmethod
    def save_wav(self, audio: np.ndarray, path: Path) -> None:
        raise NotImplementedError


class SoundDeviceRecorder(IAudioRecorder):
    def __init__(self, sample_rate: int, channels: int) -> None:
        self._sample_rate = sample_rate
        self._channels = channels

    def record(self, seconds: int) -> np.ndarray:
        if seconds <= 0:
            raise ValueError("record seconds must be greater than zero")
        frames = int(seconds * self._sample_rate)
        audio = sd.rec(
            frames,
            samplerate=self._sample_rate,
            channels=self._channels,
            dtype="float32",
        )
        sd.wait()
        return audio

    def save_wav(self, audio: np.ndarray, path: Path) -> None:
        if audio.size == 0:
            raise ValueError("no audio data to save")
        wavfile.write(path, self._sample_rate, audio)
