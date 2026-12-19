"""Try an offline reception desk with text or short, prerecorded English commands."""

import argparse
from pathlib import Path
import sys
import wave

RESPONSES = {
    "meeting": "Please check in with your host at the front desk.",
    "delivery": "The delivery counter is next to reception.",
    "directions": "The lobby map is opposite the entrance.",
    "help": "Please ask the receptionist for assistance.",
    "stop": "Goodbye.",
}


def reply(command):
    normalized = command.lower().strip(" .?!\n\t")
    return RESPONSES.get(normalized, "Please type one of the menu options or ask the receptionist.")


def read_audio(path):
    with wave.open(str(path), "rb") as audio:
        if (audio.getnchannels(), audio.getsampwidth(), audio.getframerate()) != (1, 2, 16000):
            raise ValueError("Expected a mono 16-bit PCM WAV file sampled at 16000 Hz")
        frames = audio.getnframes()
        if not 0 < frames <= 16000 * 10:
            raise ValueError("Provide a nonempty recording of at most ten seconds")
        data = audio.readframes(frames)
        if len(data) != 2 * frames:
            raise ValueError("Truncated recording")
        return data


def listen(path):
    samples = read_audio(path)
    from pocketsphinx import Decoder

    # Limit the vocabulary to the menu so no full transcription is needed.
    decoder = Decoder(lm=None, loglevel="FATAL")
    grammar = "#JSGF V1.0; grammar desk; public <intent> = " + " | ".join(RESPONSES) + ";"
    decoder.add_jsgf_string("menu", grammar)
    decoder.activate_search("menu")
    decoder.start_utt()
    decoder.process_raw(samples, full_utt=True)
    decoder.end_utt()
    result = decoder.hyp()
    return result.hypstr if result else ""


def face_present(path):
    import cv2

    frame = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if frame is None:
        raise ValueError("Cannot decode the supplied image")
    cascade = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
    detector = cv2.CascadeClassifier(str(cascade))
    if detector.empty():
        raise RuntimeError("Missing OpenCV frontal face detector")
    boxes = detector.detectMultiScale(frame, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40))
    return len(boxes) > 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--text", help="select a menu option")
    source.add_argument("--wav", type=Path, help="one recorded menu option")
    parser.add_argument("--image", type=Path, help="optional photo for a face presence check")
    args = parser.parse_args()
    try:
        if args.image:
            print("Face detected." if face_present(args.image) else "No face detected.")
        command = args.text
        if args.wav:
            command = listen(args.wav)
            print("Speech estimate:", command or "unclear")
        if command is None:
            command = input("Choose " + ", ".join(RESPONSES) + " > ")
        print(reply(command))
    except ImportError:
        parser.error("Install the media dependencies with python -m pip install -r requirements.txt")
    except EOFError:
        parser.error("Empty input or truncated media file")
    except KeyboardInterrupt:
        return 1
    except (OSError, RuntimeError, ValueError, wave.Error) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
