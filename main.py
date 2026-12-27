import os, json, subprocess, uuid
from fastapi import FastAPI, UploadFile, Form
from fastapi.responses import FileResponse
from openai import OpenAI

app = FastAPI()
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
os.makedirs("videos", exist_ok=True)

@app.get("/")
def home():
    return FileResponse("index.html")

@app.post("/hook")
async def hook(file: UploadFile):
    naam = f"videos/{uuid.uuid4()}.mp4"
    with open(naam, "wb") as f:
        f.write(await file.read())

    awaaz = naam + ".mp3"
    subprocess.run(["ffmpeg","-y","-i",naam,"-vn","-ac","1","-ar","16000",awaaz], check=True)

    with open(awaaz, "rb") as f:
        likhai = client.audio.transcriptions.create(
            model="whisper-1", file=f,
            response_format="verbose_json",
            timestamp_granularities=["segment"])

    saari = [{"line": s.text.strip(), "start": s.start, "end": s.end}
             for s in likhai.segments if s.text.strip()]

    jawab = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":
            "In lines me se 3 best viral hook chuno. Har ek ko 1-100 score do. "
            "Sirf JSON list do, har item me line, start, end, score ho.\n"
            + json.dumps(saari, ensure_ascii=False)}])
    txt = jawab.choices[0].message.content
    hooks = json.loads(txt[txt.find("["):txt.rfind("]")+1])

    return {"video": naam, "hooks": hooks[:3], "saari": saari}

@app.post("/banao")
async def banao(video: str = Form(...), start: float = Form(...),
                second: int = Form(...), textSecond: int = Form(...),
                text: str = Form(...), chalu: str = Form(...),
                size: int = Form(...), rang: str = Form(...),
                jagah: str = Form(...)):
    out = f"videos/{uuid.uuid4()}-out.mp4"
    hook_tukda = f"videos/{uuid.uuid4()}-h.mp4"

    # hook ka tukda kaato
    subprocess.run(["ffmpeg","-y","-ss",str(start),"-i",video,
                    "-t",str(second),"-c","copy",hook_tukda], check=True)

    # hook aage + pura video peeche jodo
    listfile = hook_tukda + ".txt"
    with open(listfile, "w") as f:
        f.write(f"file '{os.path.abspath(hook_tukda)}'\n")
        f.write(f"file '{os.path.abspath(video)}'\n")
    joda = f"videos/{uuid.uuid4()}-j.mp4"
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",listfile,
                    "-c","copy",joda], check=True)

    if chalu == "none" or not text.strip():
        return FileResponse(joda, media_type="video/mp4", filename="hook-video.mp4")

    saaf = text.replace("'","").replace(":"," ").replace("%","")
    y = "40" if jagah == "16px" else "h*0.4"
    rang2 = "0x" + rang.lstrip("#")
    draw = (f"drawtext=text='{saaf}':fontsize={size*2}:fontcolor={rang2}:"
            f"borderw=4:bordercolor=black:x=(w-text_w)/2:y={y}:"
            f"enable='lt(t,{textSecond})'")
    subprocess.run(["ffmpeg","-y","-i",joda,"-vf",draw,"-c:a","copy",out], check=True)
    return FileResponse(out, media_type="video/mp4", filename="hook-video.mp4")
