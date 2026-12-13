# ElevenLabs Text-to-Speech CLI

A small Python command-line project for exploring the ElevenLabs text-to-speech REST API. It converts user-provided text into an MP3 using a selected voice and model.

## Setup

Requires Python 3.10 or newer. No external Python packages are needed.

1. Create an ElevenLabs account and an API key with text-to-speech access.
2. Open a terminal in this project.
3. Run:

```bash
python tts.py --demo -o hello.mp3
```

When prompted, enter your API key (the terminal hides it). Alternatively, set the `ELEVENLABS_API_KEY` environment variable in your local shell. Never commit your API key to Git or paste it into a public issue.

Play `hello.mp3` to verify the generated speech. The demo says: "Hello, Amey! From Harry Potter to My Heart Will Go On, welcome to your first voice demo."

The CLI defaults to the George voice and Flash v2.5, with one request per invocation. It does not automatically retry failed requests. Generation consumes credits, so keep demo text short.

## Options

```bash
python tts.py --help
python tts.py "Welcome to my project." --voice JBFqnCBsd6RMkjVDRZzb --model eleven_multilingual_v2 -o welcome.mp3
```

For interactive text input, run `python tts.py`.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests mock the HTTP request and verify the payload, error handling and file output. They do not create real speech or spend API credits. The personalized sample was separately sent to ElevenLabs using its connected speech-generation tool; that is not an end-to-end test of this CLI. A live CLI request requires an ElevenLabs account, API key and network connection; it may consume credits.

## API documentation

- [Text-to-speech endpoint](https://elevenlabs.io/docs/api-reference/text-to-speech/convert)
- [Quickstart](https://elevenlabs.io/docs/eleven-api/quickstart)
