"""Local WAV synthesis and cancellable, ordered playback of validated speech."""
import asyncio
import json
import math
from pathlib import Path
import re
import shutil
import struct
import sys
from tempfile import TemporaryDirectory
from typing import Protocol
import wave


class SpeechProvider(Protocol):
    async def synthesize(self, text: str, output: Path) -> None: ...


class AudioPlayer(Protocol):
    async def play(self, audio: Path) -> None: ...


def speech_segments(text, limit=160):
    """Yield exact substrings so runtime acknowledgment retains the original prefix."""
    if limit < 1:
        raise ValueError('Speech segment limit must be positive')
    start = 0
    while start < len(text):
        end = min(start + limit, len(text))
        window = text[start:end]
        sentence_ends = list(re.finditer(r'[.!?…]+(?=\s|$)\s*|\n+', window))
        if sentence_ends:
            end = start + sentence_ends[0].end()
        elif end < len(text):
            boundary = window.rfind(' ')
            if boundary > 0:
                end = start + boundary + 1
        if text[start:end].strip() == '' and end < len(text):
            end += 1
        yield text[start:end]
        start = end


async def local_process(*command, data=None):
    spawning = asyncio.create_task(asyncio.create_subprocess_exec(
        *command, stdin=asyncio.subprocess.PIPE if data is not None else asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL,
    ))
    try:
        process = await asyncio.shield(spawning)
    except asyncio.CancelledError:
        # The OS may have started the child before asyncio exposes its handle.
        # Keep ownership of startup so cancellation can still reap that child.
        try:
            process = await spawning
        except OSError:
            pass
        else:
            await stop_process(process)
        raise
    try:
        await process.communicate(data)
    finally:
        await stop_process(process)
    if process.returncode:
        raise OSError('Local audio process failed')


async def stop_process(process):
    if process.returncode is None:
        try:
            process.kill()
        except ProcessLookupError:
            pass
        await process.wait()


class MockSpeech:
    async def synthesize(self, text, output):
        # A quiet, short cue makes this fixture recognizable as mock audio.
        rate = 16000
        samples = (int(1200 * math.sin(2 * math.pi * 440 * i / rate)) for i in range(rate // 12))
        with wave.open(str(output), 'wb') as audio:
            audio.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
            audio.writeframes(b''.join(struct.pack('<h', sample) for sample in samples))


class WindowsVietnameseSpeech:
    SCRIPT = r"""
$ErrorActionPreference = 'Stop'
[Console]::InputEncoding = [System.Text.UTF8Encoding]::new($false)
$request = [Console]::In.ReadToEnd() | ConvertFrom-Json
Add-Type -AssemblyName System.Speech
$speaker = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $voice = $speaker.GetInstalledVoices() |
        Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name -eq 'vi-VN' } |
        Sort-Object { $_.VoiceInfo.Name } | Select-Object -First 1
    if (-not $voice) { throw 'No enabled Vietnamese voice' }
    $speaker.SelectVoice($voice.VoiceInfo.Name)
    $speaker.SetOutputToWaveFile([string]$request.path)
    $speaker.Speak([string]$request.text)
} finally {
    $speaker.Dispose()
}
"""

    def __init__(self, powershell):
        self.powershell = powershell

    async def synthesize(self, text, output):
        data = json.dumps({'text': text, 'path': str(output)}, ensure_ascii=False).encode('utf-8')
        await local_process(self.powershell, '-NoProfile', '-NonInteractive', '-Command', self.SCRIPT, data=data)


class WindowsPlayer:
    async def play(self, audio):
        # A child owns the device call. Cancellation kills and reaps the child
        # before its WAV is cleaned up and the next turn can play.
        await local_process(sys.executable, '-c',
                            'import sys, winsound; winsound.PlaySound(sys.argv[1], '
                            'winsound.SND_FILENAME | winsound.SND_NODEFAULT)',
                            str(audio))


class VoiceOutput:
    def __init__(self, provider: SpeechProvider, player: AudioPlayer):
        self.provider = provider
        self.player = player

    async def play(self, text):
        # The single runtime worker provides backpressure. At most one segment
        # is synthesized and played at a time, so there is no stale audio buffer.
        if not text.strip():
            return
        with TemporaryDirectory(prefix='lunarlive-audio-') as directory:
            audio = Path(directory) / 'speech.wav'
            await self.provider.synthesize(text, audio)
            await self.player.play(audio)


def local_voice(mode):
    if mode == 'off':
        return None
    if sys.platform != 'win32':
        raise ValueError('Local playback currently requires Windows')
    if mode == 'windows-vi':
        executable = shutil.which('pwsh.exe') or shutil.which('powershell.exe')
        if not executable:
            raise ValueError('PowerShell is required for local Vietnamese synthesis')
        provider = WindowsVietnameseSpeech(executable)
    elif mode == 'mock':
        provider = MockSpeech()
    else:
        raise ValueError('Unknown local voice mode')
    return VoiceOutput(provider, WindowsPlayer())
