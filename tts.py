"""Convert text to an MP3 with the ElevenLabs Text-to-Speech API."""
import argparse
import getpass
import json
import os
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

DEFAULT_VOICE = "JBFqnCBsd6RMkjVDRZzb"
DEFAULT_MODEL = "eleven_flash_v2_5"
DEMO_TEXT = "Hello, Amey! From Harry Potter to My Heart Will Go On, welcome to your first voice demo."


def synthesize(text, api_key, voice_id=DEFAULT_VOICE, model=DEFAULT_MODEL):
    """Return MP3 bytes from the ElevenLabs REST API."""
    if not text.strip():
        raise ValueError("Text cannot be empty.")
    if not api_key.strip():
        raise ValueError("An ElevenLabs API key is required.")

    query = urlencode({"output_format": "mp3_44100_128"})
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{quote(voice_id, safe='')}?{query}"
    request = Request(
        url,
        data=json.dumps({"text": text, "model_id": model}).encode("utf-8"),
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=60) as response:
            audio = response.read()
    except HTTPError as exc:
        hint = {
            401: "Check your API key and permissions.",
            403: "Check your account access to this voice or model.",
            422: "Check the text, voice ID and model.",
            429: "Check your quota or retry later.",
        }.get(exc.code, "Please retry or check the API status.")
        raise RuntimeError(f"ElevenLabs returned HTTP {exc.code}. {hint}") from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError("Unable to connect to ElevenLabs.") from exc

    if not audio:
        raise RuntimeError("ElevenLabs returned an empty audio response.")
    return audio


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="?", help="Text to convert (prompts if omitted)")
    parser.add_argument("--demo", action="store_true", help="Use the short personalized sample")
    parser.add_argument("-o", "--output", type=Path, default=Path("output.mp3"))
    parser.add_argument("--voice", default=DEFAULT_VOICE, help="ElevenLabs voice ID")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    args = parser.parse_args(argv)

    try:
        if args.demo and args.text is not None:
            raise ValueError("Choose either --demo or custom text, not both.")
        text = DEMO_TEXT if args.demo else (args.text if args.text is not None else input("Text: "))
        if not text.strip():
            raise ValueError("Text cannot be empty.")
        api_key = os.environ.get("ELEVENLABS_API_KEY") or getpass.getpass("ElevenLabs API key: ")
        audio = synthesize(text, api_key, args.voice, args.model)
        args.output.write_bytes(audio)
        print(f"Saved {len(audio):,} bytes to {args.output}")
        return 0
    except (ValueError, RuntimeError, OSError, EOFError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nCancelled.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
