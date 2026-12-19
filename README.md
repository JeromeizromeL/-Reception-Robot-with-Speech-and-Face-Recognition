# Offline reception desk

Test a fictional reception desk from a terminal. It responds to five spoken or
typed commands and can check a supplied picture for a frontal face. It runs
locally and never starts a microphone or camera.

![A WAV file goes through a five-word speech recognizer to a local response. Text bypasses speech.](docs/overview.svg)

## Try the text menu

Use Python 3.10–3.12. No packages are needed for text mode.

```sh
python reception.py
python reception.py --text delivery
```

Choose **meeting**, **delivery**, **directions**, **help** or **stop**.
Each run is one independent interaction. Responses are examples for a demo
lobby. No staff are contacted and no entries are recorded.

## Try speech and face detection

Use only media you have permission to process. Keep recordings and photos
outside the repository. Use a short mono, 16-bit PCM WAV sampled at 16 kHz
(up to 10 seconds), with a single English menu word. Both inputs are optional.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reception.py --wav ../delivery.wav
python reception.py --image ../sample.jpg --text directions
python -m unittest -v
```

PocketSphinx uses its bundled US English model with a restricted vocabulary.
It may mistake other speech for a menu item. OpenCV checks for the presence
of a face without identifying the person. This result never gates access.
Neither detector should be used for authentication. The program reads the
supplied files in memory and leaves the originals on disk.

Without the optional packages the two media tests are skipped. A synthetic
audio sample can be created using an FFmpeg build with the Flite filter.

```sh
ffmpeg -f lavfi -i "flite=text=delivery:voice=slt" -ar 16000 -ac 1 ../delivery.wav
```
