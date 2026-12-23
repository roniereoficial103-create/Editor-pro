import unittest
import shutil
from tempfile import TemporaryDirectory
from pathlib import Path
from media import command, probe
from assembly import assemble
from finishing import finish

@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
class MediaTests(unittest.IsolatedAsyncioTestCase):
    async def test_render(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            source=p/"source.mp4"
            await command("ffmpeg","-v","error","-y","-f","lavfi","-i","testsrc2=size=180x320:rate=30",
                          "-f","lavfi","-i","sine=frequency=440:sample_rate=48000",
                          "-t","0.5","-c:v","libx264","-c:a","aac",source)
            result=await assemble([str(source)],[{"source":0,"start":0,"end":0.4}],p/"assembly.mp4")
            final=await finish(result["path"],p/"final.mp4")
            meta=await probe(final["path"])
            video=next(s for s in meta["streams"] if s["codec_type"]=="video")
            self.assertEqual((video["width"],video["height"]),(2160,3840))
            self.assertEqual(video["avg_frame_rate"],"30/1")
            self.assertTrue(any(s["codec_type"]=="audio" for s in meta["streams"]))
            await command("ffmpeg","-v","error","-xerror","-i",final["path"],"-f","null","-")
