"""Measure local WAV synthesis and optional playback on a Vietnamese development corpus."""
import argparse
import asyncio
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import wave

from src.cognitive.voice import local_voice, speech_segments


async def measure(mode,play):
    corpus=Path(__file__).resolve().parents[1]/'benchmarks/development/nguyet-voice.json'
    voice=local_voice(mode)
    rows=[]
    for name,text in json.loads(corpus.read_text(encoding='utf-8')):
        segments=list(speech_segments(text))
        assert ''.join(segments)==text
        with TemporaryDirectory(prefix='lunarlive-voice-study-') as directory:
            output=Path(directory)/'speech.wav'
            start=time.monotonic()
            ready=0.0
            duration=0.0
            played=0.0
            for index,segment in enumerate(segments):
                await asyncio.wait_for(voice.provider.synthesize(segment,output),30)
                if index==0:
                    ready=time.monotonic()-start
                with wave.open(str(output),'rb') as audio:
                    duration+=audio.getnframes()/audio.getframerate()
                if play==name:
                    playback_started=time.monotonic()
                    await asyncio.wait_for(voice.player.play(output),30)
                    played+=time.monotonic()-playback_started
                output.unlink()
        rows.append({'case':name,'segments':len(segments),'first_wav_s':round(ready,3),
                     'wav_seconds':round(duration,3),'completed_playback_s':round(played,3) if played else None})
    return {'status':'VERIFIED','mode':mode,'cases':rows,'first_audible_sample':'NOT RUN',
            'human_listening':'NOT RUN'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--voice',choices=('mock','windows-vi'),default='windows-vi')
    parser.add_argument('--play-case',choices=('greeting','reaction','teasing','emotional','long',
                                              'names','gaming','mixed','numbers','pause'))
    args=parser.parse_args()
    print(json.dumps(asyncio.run(measure(args.voice,args.play_case)),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
