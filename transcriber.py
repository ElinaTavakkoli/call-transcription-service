import whisper


class Transcriber:

    def __init__(self, model_name="small"):
        self.model = whisper.load_model(model_name)

    def transcribe(self, audio_path):

        result = self.model.transcribe(
            str(audio_path),
            language="fa",
            task="transcribe",
            fp16=False
        )

        return result["text"].strip()

if __name__ == "__main__":

    transcriber = Transcriber("small")

    text = transcriber.transcribe(
        "input/out-09000000000-20261209-143015.mp3"
    )

    print(text)