# Call Transcription Service

A lightweight Python background service that monitors a directory for new audio recordings, transcribes Persian speech using OpenAI Whisper, extracts call metadata from filenames, and sends the results to an external API.

## Features

- Periodic directory polling
- WAV and MP3 support
- Filename parsing and metadata extraction
- Persian speech-to-text using Whisper
- HTTP POST requests with JSON payloads
- File stability checking
- Automatic retry on API failures
- In-memory transcription caching
- Error handling and logging
- Processed and failed file management
- Automated unit tests

## Prerequisites

- Python 3.12 (development environment)
- FFmpeg installed and available in PATH
- Internet access for the initial model download and API communication

## Installation

Clone the repository and open the project directory.

Create a virtual environment:

```
python -m venv .venv
```

Activate it on Windows PowerShell:

```
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```
python -m pip install -r requirements.txt
```

Verify FFmpeg:

```
ffmpeg -version
```

## Configuration

Copy `.env.example` to `.env`:

```
Copy-Item .env.example .env
```

Configure the following variables:

```
POLL_INTERVAL=30
WHISPER_MODEL=small
API_URL=https://webhook.site/YOUR-UNIQUE-ID
```

Replace the API URL with your own endpoint. Webhook.site can be used as a mock CRM endpoint for testing.

## Usage

Start the service:

```
python main.py
```

The required runtime directories are created automatically.

Copy an audio file into the `input/` directory. Filenames must follow this format:

```
out-PHONE-YYYYMMDD-HHMMSS.mp3
```

For example:

```
out-09999999999-20261209-143015.mp3
```

The Whisper model is downloaded on the first run if it is not already available locally.

Successfully processed files are moved to `processed/`. Invalid or unreadable files are moved to `failed/`. API failures are logged, and the corresponding files remain in the input directory for retry.

Press Ctrl+C to stop the service.

## Example API Payload

```json
{
    "phone": "09999999999",
    "date": "2026-12-09",
    "time": "14:30:15",
    "transcript": "سلام، این یک تماس آزمایشی است."
}
```

The payload above is illustrative. Actual transcription results and sample audio are provided in the `samples/` directory.

## Project Structure

```
call-transcription-service/
├── main.py
├── parser.py
├── transcriber.py
├── api_client.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── tests/
├── samples/
└── README.md
```

## Testing

Run the unit tests:

```
python -m unittest discover -s tests -v
```

The tests cover filename validation and retry behavior using mocked API responses and transcription results.

## Logging

Service activity and errors are recorded in the terminal and in `logs/service.log`.

## Known Limitations

- Audio files are processed sequentially.
- The polling interval begins after each processing cycle.
- The transcription cache is stored in memory and is cleared when the service restarts.
- Duplicate API submissions are possible if a request is received but its response is lost.
- File stability checking is heuristic and does not guarantee that file writing has completed.
- Transcription accuracy depends on audio quality, speaker accent, and Whisper model capabilities.

The Whisper model can be changed through environment variables without modifying the source code.

## Technologies

Python, OpenAI Whisper, PyTorch, FFmpeg, Requests, python-dotenv, and unittest.