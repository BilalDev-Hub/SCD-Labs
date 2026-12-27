"""AI Accessibility Assistant - terminal version (single file).

SETUP (Windows)
1. Python 3.10+   python.org (tick "Add Python to PATH")
2. Tesseract OCR program
   https://github.com/UB-Mannheim/tesseract/wiki
   (install to the default folder)
3. pip install Pillow pytesseract
   requests colorama
   optional (voice / microphone): pip install pyttsx3 SpeechRecognition pyaudio
4. AI features need a key: setx ANTHROPIC_API_KEY "your_key" (then reopen the terminal)
RUN
python aia.py                           interactive - type 'help'
python aia.py "capture --file a.png" "ocr"   run commands in order, then exit
Optional environment variables: TESSERACT_CMD (path to tesseract.exe), AIA_MODEL, AIA_HOME
"""
import atexit
import base64
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

try:
    import pytesseract
    import requests
    from PIL import Image, ImageFilter, ImageOps
except ImportError as missing:
    sys.exit(
        f"Missing library '{missing.name}'. "
        "Run: pip install Pillow pytesseract requests colorama"
    )
try:
    import colorama
    colorama.just_fix_windows_console()  # ANSI colours on the Windows terminal
except ImportError:
    # ANSI colours may be unavailable when colorama is not installed.
    pass


class AppError(Exception):
    """A problem shown to the user as a plain message."""


# ------------------------------------------------------------------ settings
THEMES = {
    "standard": {"head": "1;36", "ok": "32", "err": "31", "info": "0"},
    "high": {"head": "1;93", "ok": "1;92", "err": "1;91", "info": "1;97"},
    "soft": {"head": "36", "ok": "32", "err": "35", "info": "0"},
}
RANGES = {
    "default_zoom": (int, 100, 400),
    "speech_speed": (float, 0.5, 2.0),
    "speech_volume": (int, 0, 100),
}


def settings_file() -> Path:
    """Return the path used to store application settings."""
    return Path(os.environ.get("AIA_HOME", Path.home() / ".ai_accessibility")) / "settings.json"


@dataclass
class Settings:
    contrast: str = "standard"
    large_text: bool = False
    default_zoom: int = 200
    speech_speed: float = 1.0
    speech_volume: int = 80

    def set(self, key: str, raw: str) -> object:
        """Validate and update one setting."""
        if key not in asdict(self):
            raise ValueError(f"Unknown setting '{key}'. Choose from: {', '.join(asdict(self))}")
        if key == "contrast":
            if raw not in THEMES:
                raise ValueError(f"contrast must be one of: {', '.join(THEMES)}")
            value = raw
        elif key == "large_text":
            if raw.lower() not in ("on", "off", "yes", "no", "true", "false"):
                raise ValueError("large_text must be on or off")
            value = raw.lower() in ("on", "yes", "true")
        else:
            kind, low, high = RANGES[key]
            try:
                value = kind(raw)
            except ValueError:
                raise ValueError(f"{key} must be a number") from None
            if not low <= value <= high:
                raise ValueError(f"{key} must be between {low} and {high}")
        setattr(self, key, value)
        return value

    def save(self) -> None:
        """Write the current settings to disk."""
        path = settings_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")

    @classmethod
    def load(cls) -> "Settings":
        """Load settings, falling back to defaults when unavailable."""
        s = cls()
        try:
            for key, raw in json.loads(settings_file().read_text(encoding="utf-8")).items():
                try:
                    s.set(key, str(raw))
                except ValueError:
                    pass  # ignore a bad saved value
        except (OSError, ValueError):
            pass  # first run or damaged file: defaults
        return s


# ------------------------------------------------------------------- imaging
_temp_files: list[str] = []


def cleanup_temp_files() -> None:
    """Remove temporary image files created by the application."""
    for path in _temp_files:
        try:
            os.remove(path)
        except FileNotFoundError:
            continue
        except OSError:
            continue


atexit.register(cleanup_temp_files)  # FR-11


def grab_screen(region: tuple[int, int, int, int] | None = None):
    """Capture the full screen or the requested rectangular region."""
    try:
        from PIL import ImageGrab
        box = None
        if region is not None:
            x, y, width, height = region
            box = (x, y, x + width, y + height)
        return ImageGrab.grab(bbox=box)
    except (OSError, RuntimeError, ValueError) as error:
        message = str(error).splitlines()[0]
        raise AppError(
            f"Screen capture is not available here ({message}). "
            "Use: capture --file image.png"
        ) from None


def load_image(path: str | Path) -> Image.Image:
    """Open an image file and convert it to RGB."""
    try:
        return Image.open(path).convert("RGB")
    except (OSError, ValueError):
        raise AppError(f"Could not open image '{path}'. Check the file name.") from None


def preprocess(img: Image.Image) -> Image.Image:
    """FR-02: grayscale, contrast, enlarge small images, and sharpen."""
    gray = ImageOps.autocontrast(ImageOps.grayscale(img))
    if max(gray.size) < 1200:
        gray = gray.resize((gray.width * 2, gray.height * 2), Image.LANCZOS)
    return gray.filter(ImageFilter.SHARPEN)


def zoom_image(img: Image.Image, level: int) -> tuple[Image.Image, int]:
    """Resize an image to a zoom percentage between 100 and 400."""
    level = max(100, min(400, level))
    resized = img.resize(
        (img.width * level // 100, img.height * level // 100),
        Image.LANCZOS,
    )
    return resized, level


def open_in_viewer(img: Image.Image) -> bool:
    """Save an image temporarily and open it in the system viewer."""
    handle, path = tempfile.mkstemp(suffix=".png")
    os.close(handle)
    _temp_files.append(path)
    img.save(path)
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)
        else:
            subprocess.run(
                ["open" if sys.platform == "darwin" else "xdg-open", path],
                check=True,
                capture_output=True,
            )
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def ansi_preview(img: Image.Image) -> str:
    """Draw the image in the terminal with half-block characters."""
    cols = max(1, min(shutil.get_terminal_size().columns - 2, 100, img.width))
    rows = max(2, int(img.height * cols / img.width) // 2 * 2)
    small = img.convert("RGB").resize((cols, rows), Image.LANCZOS)
    lines = []
    for y in range(0, rows, 2):
        pixels = (
            small.getpixel((x, y)) + small.getpixel((x, y + 1))
            for x in range(cols)
        )
        blocks = (
            f"\x1b[38;2;{top[0]};{top[1]};{top[2]}m"
            f"\x1b[48;2;{bottom[0]};{bottom[1]};{bottom[2]}m\u2580"
            for top, bottom in ((p[:3], p[3:]) for p in pixels)
        )
        lines.append("".join(blocks) + "\x1b[0m")
    return "\n".join(lines)


# ----------------------------------------------------------------------- OCR
def extract_text(img: Image.Image) -> str:
    """Extract readable text from an image using Tesseract OCR."""
    cmd = os.environ.get("TESSERACT_CMD")
    win_default = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if cmd:
        pytesseract.pytesseract.tesseract_cmd = cmd
    elif os.name == "nt" and os.path.exists(win_default):
        pytesseract.pytesseract.tesseract_cmd = win_default
    prepared = preprocess(img)
    try:
        data = pytesseract.image_to_data(prepared, output_type=pytesseract.Output.DICT)
    except pytesseract.TesseractNotFoundError:
        raise AppError(
            "Tesseract OCR is not installed. Install it, or set TESSERACT_CMD "
            "to the path of tesseract.exe."
        ) from None
    words = [float(c) for w, c in zip(data["text"], data["conf"]) if w.strip() and float(c) >= 0]
    if not words or sum(words) / len(words) < 40:
        raise AppError("No readable text was detected. Try zooming in or selecting a clearer area.")
    return re.sub(r"\n{3,}", "\n\n", pytesseract.image_to_string(prepared).strip())


# ------------------------------------------------------------------------ AI
PROMPTS = {
    "simplify": "You help people with reading difficulties. Rewrite the user's text in short, plain "
                "sentences. Keep the meaning. Output only the rewritten text.",
    "explain": "Explain this technical text, instruction or error message in simple language: say what "
               "it means, then what the user should do next. Maximum 120 words.",
    "describe": "Describe this image clearly for someone who has difficulty seeing it: layout, any "
                "visible text, colours and controls. Be concise.",
}


def ask_ai(task: str, text: str | None = None, image: Image.Image | None = None) -> str:
    """Send text or an image to the configured Anthropic model."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise AppError(
            'No API key found. Windows: setx ANTHROPIC_API_KEY '
            '"your_key", then reopen the terminal.'
        )
    if task == "describe":
        buffer = io.BytesIO()
        if image is None:
            raise AppError("An image is required for the describe task.")
        image.convert("RGB").save(buffer, "PNG")
        content = [
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/png",
                    "data": base64.b64encode(buffer.getvalue()).decode(),
                },
            },
            {"type": "text", "text": "Describe this image."},
        ]
    else:
        content = text
    body = {
        "model": os.environ.get("AIA_MODEL", "claude-sonnet-5-5"),
        "max_tokens": 600,
        "system": PROMPTS[task],
        "messages": [{"role": "user", "content": content}],
    }
    try:
        reply = requests.post(
            "https://api.anthropic.com/v1/messages",
            json=body,
            timeout=30,
            headers={
                "x-api-key": key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
        )
    except requests.exceptions.ConnectionError:
        raise AppError(
            "Cannot reach the AI service. Check your internet connection, "
            "then type: retry"
        ) from None
    except requests.exceptions.Timeout:
        raise AppError("The AI service took too long to answer. Type: retry") from None
    if reply.status_code == 401:
        raise AppError("The API key was rejected. Check ANTHROPIC_API_KEY.")
    if reply.status_code == 429:
        raise AppError("Too many requests right now. Wait a moment, then type: retry")
    if reply.status_code != 200:
        raise AppError(f"The AI service returned an error ({reply.status_code}). Type: retry")
    answer = "".join(b.get("text", "") for b in reply.json().get("content", [])).strip()
    if not answer:
        raise AppError("The AI service sent an empty answer. Type: retry")
    return answer


# -------------------------------------------------------------------- speech
class _ConsoleVoice:
    """Fallback voice that prints text when pyttsx3 is unavailable."""

    def __init__(self) -> None:
        self.text = ""

    def setProperty(self, key, value):  # pylint: disable=invalid-name
        """Accept voice properties for compatibility with pyttsx3."""

    def say(self, text: str) -> None:
        """Store the sentence to be printed."""
        self.text = text

    def runAndWait(self):  # pylint: disable=invalid-name
        """Print the stored sentence as a speech fallback."""
        print(f"  [speaking] {self.text}")
        time.sleep(min(1.5, 0.02 * len(self.text)))


def _default_voice():
    """Create a speech engine or return the console fallback."""
    try:
        import pyttsx3
        return pyttsx3.init(), True
    except (ImportError, RuntimeError, OSError):
        return _ConsoleVoice(), False


class Speaker:
    """Speaks sentence by sentence, so pause/resume/stop work between sentences."""

    def __init__(self, settings: Settings, voice_factory=_default_voice) -> None:
        """Initialize speech controls and their background worker."""
        self.settings, self.factory, self.state = settings, voice_factory, "idle"
        self._thread, self._stop, self._paused = None, threading.Event(), threading.Event()

    def start(self, text: str) -> None:
        """Start reading text in a background thread."""
        if not text.strip():
            raise AppError("There is no text to read aloud.")
        self.stop()
        self._stop.clear()
        self._paused.clear()
        self.state = "playing"
        sentences = [s for s in re.split(r"(?<=[.!?])\s+|\n+", text.strip()) if s.strip()]
        self._thread = threading.Thread(target=self._run, args=(sentences,), daemon=True)
        self._thread.start()

    def _run(self, sentences: list[str]) -> None:
        """Speak sentences until playback is stopped or completed."""
        voice, real = self.factory()
        if not real:
            print("  (No voice engine found, so speech is simulated. Install: pip install pyttsx3)")
        try:
            i = 0
            while i < len(sentences) and not self._stop.is_set():
                if self._paused.is_set():
                    time.sleep(0.05)
                    continue
                voice.setProperty("rate", int(175 * self.settings.speech_speed))
                voice.setProperty("volume", self.settings.speech_volume / 100)
                voice.say(sentences[i])
                voice.runAndWait()
                i += 1
        finally:
            self.state = "idle"

    def pause(self) -> str:
        """Pause playback between sentences."""
        if self.state == "playing":
            self._paused.set()
            self.state = "paused"
        return self.state

    def resume(self) -> str:
        """Resume paused playback."""
        if self.state == "paused":
            self._paused.clear()
            self.state = "playing"
        return self.state

    def stop(self) -> str:
        """Stop playback and wait briefly for the worker thread."""
        self._stop.set()
        self._paused.clear()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5)
        self.state = "idle"
        return self.state

    def wait(self) -> None:
        """Wait until the speech worker has finished."""
        if self._thread:
            self._thread.join()


def listen(timeout: int = 8, phrase_limit: int = 15) -> str:
    """Capture speech from the microphone and convert it to text."""
    try:
        import speech_recognition as sr
    except ImportError:
        raise AppError("Speech-to-text needs: pip install SpeechRecognition pyaudio") from None
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as mic:
            print("  Listening... speak now.")
            recognizer.adjust_for_ambient_noise(mic, duration=0.5)
            audio = recognizer.listen(mic, timeout=timeout, phrase_time_limit=phrase_limit)
        text = recognizer.recognize_google(audio)
    except sr.WaitTimeoutError:
        raise AppError("No speech was heard. Type: listen to try again.") from None
    except sr.UnknownValueError:
        raise AppError("The speech could not be understood. Type: listen to try again.") from None
    except sr.RequestError:
        raise AppError("The speech service is unavailable (internet needed). Type: listen to retry.") from None
    except (OSError, AttributeError):
        raise AppError("No microphone was found.") from None
    return text[:1].upper() + text[1:]


# ----------------------------------------------------------------------- app
HELP = """Commands
  capture X Y W H   capture a screen area (pixels)    capture --full [--delay 5]
  capture --file F  load an image file instead        zoom [100-400|in|out] [--preview]
  ocr               read text from the image          text / type / copy / clear
  simplify | explain  AI help for the current text    describe  AI description of the image
  speak [text]      read aloud    pause | resume | stop    listen  speech to text
  settings          show settings   set NAME VALUE  (contrast, large_text, default_zoom,
                                                     speech_speed, speech_volume)
  save image|text [path]  keep a capture or text    retry  repeat the last failed command
  help | quit"""


class App:
    def __init__(self) -> None:
        """Initialize application settings, speech, and session state."""
        self.settings = Settings.load()
        self.speaker = Speaker(self.settings)
        self.image, self.text, self.output = None, "", ""  # memory only (FR-11)
        self.zoom_level, self.failed = None, None

    # -- output
    def say(self, kind: str, msg: str) -> None:
        """Print a message using the selected terminal theme."""
        tag = {"ok": "[OK] ", "err": "[ERROR] "}.get(kind, "")
        if sys.stdout.isatty() and not os.environ.get("NO_COLOR"):
            code = THEMES[self.settings.contrast][kind]
            tag = f"\x1b[{code}m{tag}\x1b[0m" if kind in ("ok", "err") else tag
            msg = msg if kind in ("ok", "err") else f"\x1b[{code}m{msg}\x1b[0m"
        print(tag + msg)

    def show(self, title: str, text: str, ai: bool = False) -> None:
        """Display text with optional AI-generated content warning."""
        self.output = text
        self.say("head", f"\n--- {'[AI-generated] ' if ai else ''}{title} ---")
        if self.settings.large_text:  # large-text mode: narrow lines, one sentence per line
            for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
                print(textwrap.fill(sentence, 50) + "\n")
        else:
            for line in text.strip().splitlines():
                print(textwrap.fill(line, 90) if line.strip() else "")
        if ai:
            self.say("info", "(AI can make mistakes. Please check anything important.)")
        self.say("head", "-" * 40)

    # -- dispatch
    def handle(self, line):
        """Run one command. Returns False when the user wants to quit."""
        try:
            parts = shlex.split(line)
        except ValueError:
            self.say("err", "Unbalanced quotes in the command.")
            return True
        if not parts:
            return True
        name, args = parts[0].lower(), parts[1:]
        if name in ("quit", "exit"):
            self.speaker.stop()
            return False
        if name == "retry":
            if not self.failed:
                self.say("info", "Nothing to retry.")
                return True
            line, self.failed = self.failed, None
            return self.handle(line)
        method = getattr(self, "cmd_" + name, None)
        if method is None:
            self.say("err", f"Unknown command '{name}'. Type: help")
            return True
        try:
            method(args)
        except AppError as error:
            self.say("err", str(error))
            self.failed = line
        except (OSError, RuntimeError, ValueError, TypeError) as error:
            # Keep the command loop alive for expected runtime failures (FR-10).
            self.say(
                "err",
                f"Something went wrong ({type(error).__name__}: {error}).",
            )
            self.failed = line
        return True

    def need_image(self) -> Image.Image:
        if self.image is None:
            raise AppError("There is no image yet. Use: capture X Y W H  or  capture --file image.png")
        return self.image

    def need_text(self, args: tuple[str, ...] = ()) -> str:
        text = " ".join(args) or self.text
        if not text.strip():
            raise AppError("There is no text yet. Use: ocr, type, or listen first.")
        return text

    # -- commands
    def cmd_help(self, _args: list[str]) -> None:
        """Display available commands."""
        self.say("info", HELP)

    def cmd_capture(self, args: list[str]) -> None:
        """Capture a screen region or load an image from a file."""
        if "--file" in args:
            path = args[args.index("--file") + 1:][:1]
            if not path:
                raise AppError("Usage: capture --file image.png")
            self.image = load_image(path[0])
        else:
            if "--delay" in args:
                try:
                    seconds = int(args[args.index("--delay") + 1])
                except (ValueError, IndexError):
                    raise AppError("Usage: capture --full --delay 5") from None
                for left in range(seconds, 0, -1):
                    print(f"  Capturing in {left}...")
                    time.sleep(1)
            if "--full" in args:
                region = None
            else:
                nums = [a for a in args if a.lstrip("-").isdigit()]
                if len(nums) != 4:
                    raise AppError("Usage: capture X Y W H  |  capture --full  |  capture --file F")
                x, y, w, h = map(int, nums)
                if x < 0 or y < 0 or w <= 0 or h <= 0:
                    raise AppError("The area must have X, Y of 0 or more and a positive width and height.")
                region = (x, y, w, h)
            self.image = grab_screen(region)
        self.zoom_level = None
        self.say(
            "ok",
            f"Captured {self.image.width} x {self.image.height} px (kept in memory only; "
            "use 'save image' to keep it). Next: zoom, ocr, describe",
        )

    def cmd_zoom(self, args: list[str]) -> None:
        """Zoom and preview the current image."""
        img = self.need_image()
        words = [a for a in args if a != "--preview"]
        level = self.zoom_level or self.settings.default_zoom
        if words and words[0] in ("in", "out"):
            level += 25 if words[0] == "in" else -25
        elif words:
            try:
                level = int(words[0])
            except ValueError:
                raise AppError("Usage: zoom 200  |  zoom in  |  zoom out") from None
        big, self.zoom_level = zoom_image(img, level)
        opened = open_in_viewer(big)
        viewer_message = " (opened in your image viewer)" if opened else ""
        self.say(
            "ok",
            f"Zoom {self.zoom_level}% -> {big.width} x {big.height} px"
            f"{viewer_message}",
        )
        if "--preview" in args or not opened:
            print(ansi_preview(big))

    def cmd_ocr(self, _args: list[str]) -> None:
        """Extract text from the current image."""
        self.text = extract_text(self.need_image())
        self.show("Extracted text", self.text)

    def cmd_text(self, _args: list[str]) -> None:
        """Display the current text."""
        self.show("Current text", self.need_text())

    def cmd_type(self, _args: list[str]) -> None:
        """Read multiline text from the terminal."""
        print("Type your text. Finish with an empty line.")
        lines = []
        while (line := input("> ")).strip():
            lines.append(line)
        self.text = "\n".join(lines)
        self.say("ok", f"Saved {len(self.text)} characters.")

    def cmd_copy(self, _args: list[str]) -> None:
        """Copy the latest output or current text to the clipboard."""
        text = self.output or self.need_text()
        try:
            if sys.platform.startswith("win"):
                subprocess.run(["clip"], input=text.encode("utf-16"), check=True)
            else:
                tool = ["pbcopy"] if sys.platform == "darwin" else ["xclip", "-selection", "clipboard"]
                subprocess.run(tool, input=text.encode(), check=True)
            self.say("ok", "Copied to the clipboard.")
        except (OSError, subprocess.SubprocessError):
            raise AppError(
                "Could not use the clipboard. Select the text with your mouse instead."
            ) from None

    def cmd_simplify(self, args: list[str]) -> None:
        """Simplify the current or supplied text with AI."""
        self.show("Simplified text", ask_ai("simplify", text=self.need_text(args)), ai=True)

    def cmd_explain(self, args: list[str]) -> None:
        """Explain the current or supplied text with AI."""
        self.show("Explanation", ask_ai("explain", text=self.need_text(args)), ai=True)

    def cmd_describe(self, _args: list[str]) -> None:
        """Generate an AI description of the current image."""
        self.show("Image description", ask_ai("describe", image=self.need_image()), ai=True)

    def cmd_speak(self, args: list[str]) -> None:
        """Read supplied or current text aloud."""
        self.speaker.start(" ".join(args) or self.output or self.text)
        self.say("ok", "Reading aloud. Use: pause, resume, stop")

    def cmd_pause(self, _args: list[str]) -> None:
        """Pause speech playback."""
        self.say("info", f"Speech is {self.speaker.pause()}.")

    def cmd_resume(self, _args: list[str]) -> None:
        """Resume speech playback."""
        self.say("info", f"Speech is {self.speaker.resume()}.")

    def cmd_stop(self, _args: list[str]) -> None:
        """Stop speech playback."""
        self.say("info", f"Speech is {self.speaker.stop()}.")

    def cmd_listen(self, _args: list[str]) -> None:
        """Listen to microphone input and display recognized text."""
        self.text = listen()
        self.show("You said", self.text)

    def cmd_settings(self, _args: list[str]) -> None:
        """Display all current settings."""
        for key, value in asdict(self.settings).items():
            self.say("info", f"  {key:14} {value}")

    def cmd_set(self, args: list[str]) -> None:
        """Validate, apply, and save one setting."""
        if len(args) != 2:
            raise AppError("Usage: set NAME VALUE  (example: set contrast high)")
        try:
            value = self.settings.set(*args)
        except ValueError as error:
            raise AppError(str(error)) from None
        self.settings.save()
        self.say("ok", f"{args[0]} is now {value} (applied immediately and saved).")

    def cmd_save(self, args: list[str]) -> None:
        """Save the current image or text to a file."""
        what, stamp = (args[0] if args else ""), datetime.now().strftime("%Y%m%d_%H%M%S")
        if what == "image":
            path = args[1] if len(args) > 1 else f"capture_{stamp}.png"
            self.need_image().save(path)
        elif what == "text":
            path = args[1] if len(args) > 1 else f"text_{stamp}.txt"
            Path(path).write_text(self.output or self.need_text(), encoding="utf-8")
        else:
            raise AppError("Usage: save image [path]  |  save text [path]")
        self.say("ok", f"Saved to {path}")

    def cmd_clear(self, _args: list[str]) -> None:
        """Clear the current image and text from memory."""
        self.image, self.text, self.output, self.zoom_level = None, "", "", None
        self.say("ok", "Image and text removed from memory.")


def main() -> None:
    """Run the interactive or one-shot command-line application."""
    app = App()
    if len(sys.argv) > 1:  # one-shot mode
        for line in sys.argv[1:]:
            print(f"\n> {line}")
            if not app.handle(line):
                break
        app.speaker.wait()
        return
    app.say(
        "head",
        "AI Accessibility Assistant (terminal) - type 'help' for commands, "
        "'quit' to exit",
    )
    while True:
        try:
            line = input("\naia> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not app.handle(line):
            break
    app.speaker.stop()


if __name__ == "__main__":
    main()
