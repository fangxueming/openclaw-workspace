import whisper

model = whisper.load_model("base")
result = model.transcribe(
    r"C:\Users\18757\.openclaw\media\inbound\c1e55522-eb7c-4e0c-b1d0-d4c70734d2e7.ogg",
    language="zh"
)

with open(r"C:\Users\18757\.openclaw\workspace\result2.txt", "w", encoding="utf-8") as f:
    f.write(result["text"])
