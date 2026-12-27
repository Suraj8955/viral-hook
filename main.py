import os, subprocess, uuid, re
from fastapi import FastAPI, UploadFile, Form
from fastapi.responses import FileResponse, HTMLResponse
from openai import OpenAI
app = FastAPI()
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
os.makedirs("files", exist_ok=True)
SHABD = ["90%","ruko","galti","paisa","secret","mat karna","koi nahi batata","dhyan","barbaad","free","kaise","kyun","sach","jhooth"]
def score(line):
    s = 50
    low = line.lower()
    for w in SHABD:
        if w in low: s += 12
    if re.search(r"\d", line): s += 10
    if "?" in line: s += 8
    if len(line.split()) <= 12: s += 5
    return min(s, 98)
@app.get("/")
def home():
    return HTMLResponse(open("index.html", encoding="utf-8").read())
@app.post("/hook")
async def hook(file: UploadFile):
    naam = f"files/{uuid.uuid4()}_{file.filename}"
    open(naam, "wb").write(await file.read())
    awaaz = naam + ".mp3"
    subprocess.run(["ffmpeg","-y","-i",naam,"-vn","-ac","1","-ar","16000","-b:a","32k",awaaz], check=True, capture_output=True)
    with open(awaaz, "rb") as f:
        r = client.audio.transcriptions.create(model="whisper-1", file=f, response_format="verbose_json")
    hooks = []
    for seg in r.segments:
        line = seg.text.strip()
        if len(line.split()) >= 4:
            hooks.append({"line": line, "start": seg.start, "end": seg.end, "score": score(line)})
    hooks = sorted(hooks, key=lambda x: -x["score"])[:5]
    return {"video": naam, "hooks": hooks}
@app.post("/banao")
async def banao(video: str = Form(...), start: float = Form(...), second: int = Form(5),
                text: str = Form(...), chalu: str = Form("block"), size: int = Form(30),
                rang: str = Form("#ffd400"), jagah: str = Form("16px")):
    out = f"files/out_{uuid.uuid4()}.mp4"
    txt = "files/text.txt"
    open(txt, "w", encoding="utf-8").write(text.upper())
    y = "40" if jagah == "16px" else "(h-text_h)*0.4"
    if chalu == "block":
        pehla = f"[0:v]scale=720:-2,drawtext=textfile={txt}:fontcolor={rang}:fontsize={size+12}:x=(w-text_w)/2:y={y}:borderw=3:bordercolor=black[v0];"
    else:
        pehla = "[0:v]scale=720:-2[v0];"
    cmd = ["ffmpeg","-y","-ss",str(start),"-t",str(second),"-i",video,"-i",video,
      "-filter_complex", pehla + "[1:v]scale=720:-2[v1];[v0][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]",
      "-map","[v]","-map","[a]","-c:v","libx264","-preset","fast","-c:a","aac",out]
    subprocess.run(cmd, check=True)
    return FileResponse(out, filename="hook-video.mp4")
