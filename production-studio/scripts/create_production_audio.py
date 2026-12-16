import json, math, random, wave
from pathlib import Path
p=json.load(open("production-props.json",encoding="utf-8"))
duration=float(p["durationSeconds"]); sr=22050
out=Path("public/audio"); out.mkdir(parents=True,exist_ok=True)
scenes=p.get("scenes",[])
def write(name,samples):
    with wave.open(str(out/name),"wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        b=bytearray()
        for l,r in samples:
            b.extend(int(max(-1,min(1,l))*32767).to_bytes(2,"little",signed=True))
            b.extend(int(max(-1,min(1,r))*32767).to_bytes(2,"little",signed=True))
        w.writeframes(b)
music=[]; sfx=[]; random.seed(17)
for i in range(int(sr*duration)):
    t=i/sr; root=[110.0,130.81,146.83,98.0][int(t//4)%4]
    fade=max(0,min(1,t/1.2,(duration-t)/1.8))
    bed=(math.sin(2*math.pi*root*t)+.45*math.sin(2*math.pi*root*1.5*t)+.2*math.sin(2*math.pi*root*2*t))*.025*fade
    music.append((bed,bed*.96))
    fx=0.0
    for scene in scenes[1:]:
        dt=t-float(scene["start"])
        if 0<=dt<.55:
            env=math.exp(-dt*7)
            fx+=(math.sin(2*math.pi*(720-420*dt)*dt)*.10+(random.random()*2-1)*.025)*env
    sfx.append((fx,fx*.9))
write("background-music.wav",music); write("scene-sfx.wav",sfx)
print(f"Generated audio layers for {duration:.1f}s")
