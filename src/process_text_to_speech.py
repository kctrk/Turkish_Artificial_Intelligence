import asyncio
import concurrent.futures
from gtts import gTTS
from pathlib import Path
from pydub import AudioSegment
from pydub.playback import play

async def speak_async(answer:str)->None:
    loop=asyncio.get_running_loop()
    with concurrent.futures.ThreadPoolExecutor() as pool:
        await loop.run_in_executor(pool,text_to_speech,answer)

def text_to_speech(answer:str)->None:
    try:
        tts=gTTS(text=answer,lang='en')
        audio_folder=Path("generated_audio")
        audio_folder.mkdir(exist_ok=True)
        audio_file=audio_folder/"output_audio.mp3"

        tts.save(str(audio_file))

        audio=AudioSegment.from_file(audio_file)
        play(audio)

    except Exception as e:
        print("hata kardeşş:{e}")
