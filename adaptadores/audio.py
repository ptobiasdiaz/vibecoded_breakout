"""Música y efectos originales reproducidos con pygame.mixer."""

from array import array
from io import BytesIO
from math import sin, tau
import sys
import wave

from contracts.simulation import GameplayEvent, LevelFinished, LevelOutcome, LevelStarted


_SAMPLE_RATE = 22050
_MELODY = ((262, 0.4), (330, 0.4), (392, 0.4), (523, 0.8),
           (440, 0.4), (392, 0.4), (330, 0.4), (294, 0.8))
_EFFECTS = {
    "start": ((330, 0.09), (440, 0.12)),
    "completed": ((440, 0.09), (554, 0.09), (659, 0.17)),
    "failed": ((330, 0.12), (196, 0.19)),
    "action": ((660, 0.06),),
}


def _wave(notes: tuple[tuple[int, float], ...]) -> BytesIO:
    samples = array("h")
    fade = _SAMPLE_RATE // 100
    for frequency, duration in notes:
        count = round(duration * _SAMPLE_RATE)
        for index in range(count):
            envelope = min(1.0, index / fade, (count - 1 - index) / fade)
            samples.append(round(11000 * envelope * sin(tau * frequency * index / _SAMPLE_RATE)))
    if sys.byteorder == "big":
        samples.byteswap()

    stream = BytesIO()
    with wave.open(stream, "wb") as track:
        track.setparams((1, 2, _SAMPLE_RATE, 0, "NONE", "not compressed"))
        track.writeframes(samples.tobytes())
    stream.seek(0)
    return stream


class MixerAudioOutput:
    """Un único adaptador gestiona el canal global de música de pygame."""

    def __init__(
        self, *, enabled: bool = True, music_volume: float = 0.35, effects_volume: float = 0.65
    ) -> None:
        self._mixer = None
        self._owns_mixer = False
        self._music_stream = None
        self._effects = {}
        self.initialization_error: Exception | None = None
        self.set_volume(music=music_volume, effects=effects_volume)
        if not enabled:
            return

        try:
            import pygame
        except ImportError as error:
            self.initialization_error = error
            return

        try:
            mixer = pygame.mixer
            if mixer.get_init() is None:
                mixer.init(frequency=_SAMPLE_RATE)
                self._owns_mixer = True
            self._music_stream = _wave(_MELODY)
            self._effects = {name: mixer.Sound(file=_wave(notes)) for name, notes in _EFFECTS.items()}
            for sound in self._effects.values():
                sound.set_volume(effects_volume)
            mixer.music.load(self._music_stream, "wav")
            mixer.music.set_volume(music_volume)
        except (pygame.error, AttributeError, NotImplementedError) as error:
            self.initialization_error = error
            if self._owns_mixer:
                mixer.quit()
                self._owns_mixer = False
            self._effects.clear()
            self._music_stream = None
            return

        self._mixer = mixer

    @property
    def enabled(self) -> bool:
        return self._mixer is not None

    def set_volume(self, *, music: float, effects: float) -> None:
        if not 0 <= music <= 1 or not 0 <= effects <= 1:
            raise ValueError("los volúmenes deben estar entre 0 y 1")
        if self._mixer is not None:
            self._mixer.music.set_volume(music)
            for sound in self._effects.values():
                sound.set_volume(effects)

    def start_music(self) -> None:
        if self._mixer is not None and not self._mixer.music.get_busy():
            self._mixer.music.play(loops=-1)

    def stop_music(self) -> None:
        if self._mixer is not None:
            self._mixer.music.stop()

    def play(
        self, events: tuple[LevelStarted | LevelFinished | GameplayEvent[object], ...]
    ) -> None:
        if self._mixer is None:
            return
        for event in events:
            if isinstance(event, LevelStarted):
                self.start_music()
                self._effects["start"].play()
            elif isinstance(event, LevelFinished):
                self.stop_music()
                effect = "completed" if event.outcome is LevelOutcome.COMPLETED else "failed"
                self._effects[effect].play()
            elif isinstance(event, GameplayEvent):
                self._effects["action"].play()

    def close(self) -> None:
        if self._mixer is not None:
            self.stop_music()
            self._mixer.music.unload()
            for sound in self._effects.values():
                sound.stop()
            if self._owns_mixer:
                self._mixer.quit()
            self._mixer = None
            self._owns_mixer = False
            self._effects.clear()
            self._music_stream = None
