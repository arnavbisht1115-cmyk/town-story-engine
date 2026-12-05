#!/usr/bin/env python3
"""Render speaker-tagged dialogue with distinct Microsoft Edge neural voices.
Usage: python audio_tools/multivoice.py dialogue.json bounce/clips/<clip-name>
Writes audio/vo_raw.mp3 for the existing caption alignment/mix pipeline.
"""
import asyncio, json, pathlib, subprocess, sys
import edge_tts

VOICE = {
 "NARRATOR":{"voice":"en-US-ChristopherNeural","rate":"-2%","pitch":"-1Hz"},
 "KAI":{"voice":"en-US-AndrewNeural","rate":"+4%","pitch":"+3Hz"},
 "STEVE":{"voice":"en-US-BrianNeural","rate":"+1%","pitch":"-2Hz"},
 "MIRA":{"voice":"en-US-AvaNeural","rate":"+0%","pitch":"+1Hz"},
 "CURATOR":{"voice":"en-US-RogerNeural","rate":"-8%","pitch":"-12Hz"},
 "MOTHER":{"voice":"en-US-JennyNeural","rate":"-3%","pitch":"-1Hz"},
 "GIRL":{"voice":"en-US-AnaNeural","rate":"+1%","pitch":"+5Hz"},
}

async def synthesize(text, cfg, dest):
 last=None
 for attempt in range(3):
  try:
   await edge_tts.Communicate(text=text,voice=cfg["voice"],rate=cfg["rate"],pitch=cfg["pitch"]).save(str(dest))
   if dest.exists() and dest.stat().st_size>1200: return
   raise RuntimeError("TTS returned an empty audio file")
  except Exception as exc:
   last=exc
   if attempt<2: await asyncio.sleep(1.5*(attempt+1))
 raise RuntimeError(f"Could not synthesize with {cfg['voice']}: {last}")

async def main():
 if len(sys.argv)!=3: raise SystemExit("usage: multivoice.py dialogue.json clip-directory")
 data=json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
 segments=data.get("segments",[])
 if not segments: raise SystemExit("No dialogue segments supplied")
 for i,item in enumerate(segments):
  if item.get("speaker") not in VOICE: raise SystemExit(f"Unknown speaker at segment {i+1}: {item.get('speaker')}")
  if not item.get("text","").strip(): raise SystemExit(f"Empty text at segment {i+1}")
 clip=pathlib.Path(sys.argv[2]); audio=clip/"audio"; audio.mkdir(parents=True,exist_ok=True)
 work=audio/"multivoice_parts"; work.mkdir(parents=True,exist_ok=True)
 entries=[]; report=[]
 for index,item in enumerate(segments,1):
  speaker=item["speaker"]; cfg=VOICE[speaker]; part=work/f"{index:04d}_{speaker.lower()}.mp3"
  print(f"[{index}/{len(segments)}] {speaker}: {cfg['voice']}")
  await synthesize(item["text"].strip(),cfg,part); entries.append(part)
  report.append({"index":index,"speaker":speaker,"voice":cfg["voice"],"text":item["text"].strip(),"file":part.name})
  if index<len(segments):
   silence=work/"pause.mp3"
   if not silence.exists():
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","lavfi","-i","anullsrc=r=48000:cl=mono","-t","0.16","-codec:a","libmp3lame","-q:a","9",str(silence)],check=True)
   entries.append(silence)
 concat=work/"concat.txt"
 concat.write_text("\n".join("file '"+str(p.resolve()).replace("'","'\\''")+"'" for p in entries)+"\n",encoding="utf-8")
 output=audio/"vo_raw.mp3"
 subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(concat),"-vn","-ac","1","-ar","48000","-codec:a","libmp3lame","-q:a","3",str(output)],check=True)
 if not output.exists() or output.stat().st_size<5000: raise SystemExit("Multi-speaker render produced an invalid file")
 (audio/"voice_manifest.json").write_text(json.dumps({"engine":"rany2/edge-tts","segments":report},indent=2)+"\n",encoding="utf-8")
 print(f"Multi-speaker audio ready: {output} ({output.stat().st_size} bytes)")

if __name__=="__main__": asyncio.run(main())
