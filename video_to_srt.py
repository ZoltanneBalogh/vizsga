import whisper
import sys
import os
import subprocess

def check_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except Exception:
        print("Hiba: az ffmpeg nincs telepítve vagy nincs a PATH-ban.")
        print("Töltsd le: https://ffmpeg.org/download.html")
        sys.exit(1)

def extract_audio(video_path, audio_path="audio.wav"):
    print(f"Hang kinyerése videóból: {video_path} ...")
    subprocess.run([
        "ffmpeg",
        "-y",  # felülírja a létező fájlokat
        "-i", video_path,
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        audio_path
    ], check=True)
    return audio_path

def transcribe(audio_path, model_size="tiny", language="Hungarian"):
    print(f"Transzkribálás Whisper '{model_size}' modellel ...")
    model = whisper.load_model(model_size)
    result = model.transcribe(audio_path, language=language, task="transcribe")
    
    # TXT fájl
    txt_file = os.path.splitext(audio_path)[0] + "_transcript.txt"
    with open(txt_file, "w", encoding="utf-8") as f:
        f.write(result["text"])
    
    # SRT fájl
    srt_file = os.path.splitext(audio_path)[0] + ".srt"
    with open(srt_file, "w", encoding="utf-8") as f:
        segments = result.get("segments", [])
        for i, seg in enumerate(segments, start=1):
            start = seg['start']
            end = seg['end']
            text = seg['text'].strip()
            f.write(f"{i}\n")
            f.write(f"{format_time(start)} --> {format_time(end)}\n")
            f.write(f"{text}\n\n")
    
    print(f"Transzkripció kész! TXT: {txt_file}, SRT: {srt_file}")

def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Használat: python video_to_srt.py video.mp4")
        sys.exit(1)

    video_file = sys.argv[1]

    if not os.path.exists(video_file):
        print(f"Hiba: a fájl nem található: {video_file}")
        sys.exit(1)

    check_ffmpeg()
    audio_file = extract_audio(video_file)
    transcribe(audio_file, model_size="tiny")  # tiny gyors, small pontosabb
