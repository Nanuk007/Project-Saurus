import asyncio
import edge_tts
import tempfile
from pathlib import Path
from playsound import playsound

async def test():
    text = "Testing direct voice"
    voice = "en-US-DavisNeural"
    
    tmp = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
    tmp_path = Path(tmp.name)
    tmp.close()
    
    print(f"Generating speech to {tmp_path}...")
    comm = edge_tts.Communicate(text, voice, rate='+10%')
    await comm.save(str(tmp_path))
    
    print(f"Playing audio...")
    playsound(str(tmp_path))
    
    print("Done!")
    tmp_path.unlink()

asyncio.run(test())
