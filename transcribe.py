import whisper

model = whisper.load_model("base")
result = model.transcribe(
    r"C:\Users\18757\.openclaw\media\inbound\c9473ef3-8049-4fab-8d96-f70f02f4a69f.ogg",
    language="zh"
)

with open(r"C:\Users\18757\.openclaw\workspace\result.txt", "w", encoding="utf-8") as f:
    f.write(result["text"])
