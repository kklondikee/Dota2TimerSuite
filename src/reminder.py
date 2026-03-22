import threading
import pygame
import os
import time
import math
import io
import wave
import array

_global_volume = 1.0

def set_global_volume(volume):
    global _global_volume
    _global_volume = max(0.0, min(1.0, volume))

def generate_sound(freq, duration, volume=0.3, sample_rate=44100):
    samples = int(sample_rate * duration)
    wave_data = array.array('h', [int(32767 * volume * math.sin(2 * math.pi * freq * i / sample_rate)) for i in range(samples)])
    with io.BytesIO() as f:
        with wave.open(f, 'wb') as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            wav.writeframes(wave_data.tobytes())
        return f.getvalue()

def get_default_sound(name):
    if "Стак" in name:
        return generate_sound(800, 0.2, 0.4)
    elif "Отвод" in name:
        return generate_sound(400, 0.15, 0.4)
    elif "Руна" in name:
        part = generate_sound(1000, 0.1, 0.4)
        return part + part
    else:
        return generate_sound(600, 0.1, 0.3)

class Reminder:
    def __init__(self, name, interval, offset, sound_path, line="any", side="any",
                 enabled=True, advance_notice=0, min_start=0):
        self.name = name
        self.interval = interval
        self.offset = offset
        self.sound_path = sound_path
        self.line = line
        self.side = side
        self.enabled = enabled
        self.advance_notice = advance_notice
        self.min_start = min_start

        self.timer = None
        self.running = False
        self.next_event_time = None
        self.next_warning_time = None

    def start(self):
        if not self.enabled or self.running:
            return
        self.running = True
        self.next_event_time = time.time() + self.offset
        self._schedule_next_warning()
        self._schedule(self.next_warning_time - time.time())

    def _schedule(self, delay):
        if not self.running or delay <= 0:
            return
        self.timer = threading.Timer(delay, self._trigger)
        self.timer.daemon = True
        self.timer.start()

    def _trigger(self):
        if not self.running:
            return
        # Воспроизведение звука
        if self.sound_path and os.path.exists(self.sound_path):
            pygame.mixer.music.load(self.sound_path)
            pygame.mixer.music.set_volume(_global_volume)
            pygame.mixer.music.play()
        else:
            sound_bytes = get_default_sound(self.name)
            if sound_bytes:
                sound = pygame.mixer.Sound(buffer=sound_bytes)
                sound.set_volume(_global_volume)
                sound.play()

        # Переход к следующему событию
        self.next_event_time += self.interval
        now = time.time()
        if self.next_event_time <= now:
            diff = now - self.next_event_time
            steps = int(diff / self.interval) + 1
            self.next_event_time += steps * self.interval
        self.next_warning_time = self.next_event_time - self.advance_notice
        delay = self.next_warning_time - now
        if delay <= 0:
            delay = 1
        self._schedule(delay)

    def _schedule_next_warning(self):
        self.next_warning_time = self.next_event_time - self.advance_notice

    def stop(self):
        self.running = False
        if self.timer:
            self.timer.cancel()
            self.timer = None
        self.next_event_time = None
        self.next_warning_time = None

    def set_enabled(self, enabled):
        if self.enabled == enabled:
            return
        self.enabled = enabled
        if enabled:
            self.start()
        else:
            self.stop()

    def to_dict(self):
        return {
            "name": self.name,
            "interval": self.interval,
            "offset": self.offset,
            "sound_path": self.sound_path,
            "line": self.line,
            "side": self.side,
            "enabled": self.enabled,
            "advance_notice": self.advance_notice,
            "min_start": self.min_start
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data["name"],
            interval=data["interval"],
            offset=data["offset"],
            sound_path=data.get("sound_path", ""),
            line=data.get("line", "any"),
            side=data.get("side", "any"),
            enabled=data.get("enabled", True),
            advance_notice=data.get("advance_notice", 0),
            min_start=data.get("min_start", 0)
        )