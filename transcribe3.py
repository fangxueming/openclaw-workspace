import whisper

model = whisper.load_model("base", device="cpu")
result = model.transcribe(
    r"C:\Users\18757\.openclaw\media\inbound\c1e55522-eb7c-4e0c-b1d0-d4c70734d2e7.ogg",
    language="zh",
    fp16=False,
    temperature=0.0
)

print(result["text"])
