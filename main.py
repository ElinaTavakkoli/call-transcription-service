import time
import shutil
import logging
import requests

from config import (
    INPUT_DIR,
    PROCESSED_DIR,
    FAILED_DIR,
    LOG_DIR,
    POLL_INTERVAL,
    MODEL_NAME,
    API_URL
)

from parser import parse_filename
from transcriber import Transcriber
from api_client import send_to_api


def setup():

    for directory in [
        INPUT_DIR,
        PROCESSED_DIR,
        FAILED_DIR,
        LOG_DIR
    ]:
        directory.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(
                LOG_DIR / "service.log",
                encoding="utf-8"
            ),
            logging.StreamHandler()
        ]
    )


def process_file(audio_file, transcriber, cache, signature):

    logging.info("Processing: %s", audio_file.name)

    cached = cache.get(audio_file)

    # Reuse the previous transcription if the file
    # has not changed.
    if cached is not None and cached[0] == signature:

        payload = cached[1]

        logging.info("Using cached transcription")

    else:

        cache.pop(audio_file, None)

        try:

            metadata = parse_filename(audio_file.name)

            logging.info("Filename parsed successfully")

            logging.info("Transcription started")

            start_time = time.perf_counter()

            transcript = transcriber.transcribe(audio_file)

            elapsed_time = time.perf_counter() - start_time

            logging.info(
                "Transcription completed in %.2f seconds",
                elapsed_time
            )

            logging.info(
                "Transcript length: %d characters",
                len(transcript)
            )

            if not transcript.strip():
                raise ValueError("Empty transcription")

            payload = {
                **metadata,
                "transcript": transcript
            }

            # Store the result before sending it to the API.
            cache[audio_file] = (signature, payload)

        except Exception:

            logging.exception(
                "Invalid or unreadable audio file"
            )

            shutil.move(
                str(audio_file),
                str(FAILED_DIR / audio_file.name)
            )

            return

    try:

        logging.info("Sending data to API")

        status = send_to_api(API_URL, payload)

    except requests.RequestException as error:

        logging.warning(
            "API request failed. Will retry: %s",
            error
        )

        return

    shutil.move(
        str(audio_file),
        str(PROCESSED_DIR / audio_file.name)
    )

    # Remove cached data after successful processing.
    cache.pop(audio_file, None)

    logging.info(
        "File processed successfully. HTTP %s",
        status
    )


def main():

    setup()

    if not API_URL:
        raise ValueError("API_URL is not configured")

    if POLL_INTERVAL <= 0:
        raise ValueError("POLL_INTERVAL must be positive")

    logging.info("Service started")

    logging.info("Loading Whisper model: %s", MODEL_NAME)

    transcriber = Transcriber(MODEL_NAME)

    logging.info("Whisper model loaded")

    previous_files = {}

    cache = {}

    while True:

        current_files = {}

        try:

            for audio_file in INPUT_DIR.iterdir():

                try:

                    if not audio_file.is_file():
                        continue

                    if audio_file.suffix.lower() not in {
                        ".wav", ".mp3"
                    }:
                        continue

                    stat = audio_file.stat()

                    signature = (
                        stat.st_size,
                        stat.st_mtime_ns
                    )

                    current_files[audio_file] = signature

                    if previous_files.get(audio_file) != signature:
                        continue

                    process_file(
                        audio_file,
                        transcriber,
                        cache,
                        signature
                    )

                except Exception:

                    logging.exception("File processing failed")

            # Remove cached entries for files no longer
            # present in the input directory.
            for path in list(cache):

                if path not in current_files:
                    cache.pop(path, None)

        except OSError:

            logging.exception("Folder scan failed")

        previous_files = current_files

        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":

    try:

        main()

    except KeyboardInterrupt:

        logging.info("Service stopped")