import asyncio
import wave

import pytest

from src.budget import Budget
from src.cognitive.contracts import Event
from src.cognitive.gateway import Gateway
from src.cognitive.nguyet import NguyetRuntime, chat, configuration
from src.cognitive.store import Store
from src.cognitive.voice import MockSpeech, VoiceOutput, speech_segments
from src.providers import Event as ProviderEvent


def test_validated_terminal_reply_reaches_audio_then_text(capsys):
    class Fixture:
        is_mock = True

        async def stream(self, messages, model, parameters):
            yield ProviderEvent(text='{"action":"speak","speech":"Chào cậu. Chuyện chiếc ô nhé?"}')

    class Player:
        def __init__(self):
            self.paths = []

        async def play(self, audio):
            self.paths.append(audio)
            with wave.open(str(audio), 'rb') as clip:
                assert clip.getnframes() > 0
                assert clip.getframerate() == 16000

    profile, guidance, frame = configuration()
    store, budget = Store(':memory:', profile), Budget(':memory:')
    try:
        player = Player()
        voice = VoiceOutput(MockSpeech(), player)
        result = asyncio.run(chat(profile, guidance, frame, store, Gateway(Fixture(), budget),
                                  iter(['Chào Nguyệt!', '/exit']), voice=voice))
        assert result == 0
        assert len(player.paths) == 2 and not any(path.exists() for path in player.paths)
        assert 'Nguyệt: Chào cậu.' in capsys.readouterr().out
        assert store.presented('local') == ['Chào cậu. Chuyện chiếc ô nhé?']
    finally:
        store.db.close()
        budget.db.close()


@pytest.mark.parametrize('interrupt', [False, True])
def test_voice_failure_or_interrupt_acknowledges_only_completed_audio(interrupt):
    async def exercise():
        class Fixture:
            is_mock = True

            async def stream(self, messages, model, parameters):
                yield ProviderEvent(text='{"action":"speak","speech":"Câu đầu. Câu sau."}')

        class Player:
            def __init__(self):
                self.paths = []

            async def play(self, audio):
                self.paths.append(audio)
                if len(self.paths) == 2:
                    started.set()
                    if interrupt:
                        await asyncio.Event().wait()
                    else:
                        raise OSError('Synthetic device failure')

        started = asyncio.Event()
        profile, guidance, frame = configuration()
        store, budget = Store(':memory:', profile), Budget(':memory:')
        player = Player()
        voice = VoiceOutput(MockSpeech(), player)
        runtime = NguyetRuntime(profile, store, Gateway(Fixture(), budget), voice.play,
                                pragmatics=guidance, frame=frame, segment_speech=speech_segments)
        worker = asyncio.create_task(runtime.worker())
        try:
            assert await runtime.submit(Event(viewer='an', text='Tiếp chuyện', private=True))
            await asyncio.wait_for(started.wait(), 5)
            if interrupt:
                await runtime.stop_active()
            await asyncio.wait_for(runtime.queue.join(), 5)
            assert store.db.execute('SELECT presented,status FROM utterances').fetchone() == (
                'Câu đầu. ', 'interrupted',
            )
            assert len(player.paths) == 2 and not any(path.exists() for path in player.paths)
        finally:
            await runtime.close()
            await asyncio.wait_for(worker, 5)
            store.db.close()
            budget.db.close()

    asyncio.run(exercise())
