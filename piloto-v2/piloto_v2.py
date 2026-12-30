#!/usr/bin/env python3
"""Piloto frames v2 Byte a Byte: audio novo por cena, sincronia ffprobe, loudnorm -14 uma vez."""
import hashlib, json, subprocess, sys
from pathlib import Path

BASE = Path.home() / "workspace/canal-youtube/piloto-frames-v2"
FALAS = [
    "O dado entra: idade igual a dezoito.",
    "O programa faz uma pergunta: idade é maior ou igual a dezoito?",
    "Dois caminhos aparecem. Só um deles executa.",
    "Dezoito é a fronteira. Maior ou igual inclui o dezoito, então o caminho sim acende.",
    "No código numerado, leia a pergunta antes de executar.",
    "No terminal real, o erro aparece, a correção entra, e a saída é maior de idade.",
]
evidencia = []

def run(cmd, stdin=None):
    r = subprocess.run(cmd, input=stdin, capture_output=True, text=True)
    evidencia.append({"comando": " ".join(cmd), "exit": r.returncode})
    print("+", " ".join(cmd), "exit", r.returncode)
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-2000:]); sys.exit(r.returncode)
    return r

def dur(p):
    r = run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(p)])
    return float(r.stdout.strip())

cenas = []
for i, fala in enumerate(FALAS, 1):
    frame = BASE / f"frames/v2-{i}.png"
    audio = BASE / f"audio/cena-{i:02d}.wav"
    run(["tts","speak","--language","pt_BR","--format","wav",
         "--output",str(audio),"--text-stdin"], stdin=fala)
    d = dur(audio)
    cena = BASE / f"cenas/cena-{i:02d}.mp4"
    run(["ffmpeg","-y","-loop","1","-i",str(frame),"-i",str(audio),
         "-t",f"{d:.3f}","-r","30","-c:v","libx264","-pix_fmt","yuv420p",
         "-c:a","aac","-ar","48000","-shortest",str(cena)])
    cenas.append({"cena":i,"fala":fala,"frame":str(frame),"audio":str(audio),
                  "duracao_audio_s":round(d,3),"duracao_cena_s":round(dur(cena),3)})

concat = BASE / "concat.txt"
concat.write_text("".join(f"file '{BASE}/cenas/cena-{i:02d}.mp4'\n" for i in range(1,7)))
bruto = BASE / "piloto-v2-bruto.mp4"; final = BASE / "piloto-frames-v2.mp4"
run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(bruto)])
# loudnorm uma unica vez no final
run(["ffmpeg","-y","-i",str(bruto),"-af","loudnorm=I=-14:TP=-1.5:LRA=11",
     "-c:v","copy","-c:a","aac","-ar","48000",str(final)])
med = run(["ffmpeg","-i",str(final),"-af","loudnorm=print_format=json","-f","null","-"])
loud = med.stderr[med.stderr.rfind("{"):]

hashes = {}
for p in sorted(BASE.rglob("*")):
    if p.is_file() and p.name not in ("manifesto.json","piloto-v2.log"):
        hashes[str(p.relative_to(BASE))] = hashlib.sha256(p.read_bytes()).hexdigest()
manifesto = {"cenas":cenas,"video":str(final),"duracao_s":round(dur(final),3),
             "resolucao":"1920x1080","loudnorm_alvo":"I=-14 (uma vez)",
             "loudnorm_medido":loud,"evidencia":evidencia,"hashes":hashes,
             "lacunas":["voz: motor atual do projeto via tts (default), sem edge-tts",
                        "frames v2 em PNG via Pillow (folha aprovada), nao SVG",
                        "terminal frame estatico da folha v2, sem cast novo"]}
(BASE/"manifesto.json").write_text(json.dumps(manifesto,ensure_ascii=False,indent=2))
print("OK", final, manifesto["duracao_s"])
