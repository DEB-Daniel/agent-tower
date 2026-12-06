"""Sprachansage: der PC (oder ein Echo) sagt, wenn der Agent auf dich wartet oder fertig ist.

Der ESP hat keinen Lautsprecher, der PC schon. Wir nutzen die Sprachausgabe, die das
Betriebssystem mitbringt, also ohne Konto und ohne Zusatzpaket:
- Windows: System.Speech über PowerShell
- macOS: say
- Linux: spd-say oder espeak-ng (falls installiert)

Echo als Lautsprecher: Echo per Bluetooth mit dem PC koppeln („Alexa, koppeln“),
dann kommt die PC-Ansage aus dem Echo. Ohne Bluetooth geht es nur über einen
Fremddienst: Voice Monkey (Konto nötig, Kosten je nach Tarif). Amazon selbst bietet
keine freie Schnittstelle für Ansagen.

Einstellungen in .env:
  AGENT_LIGHT_VOICE=on              (off = still; Standard: on)
  VOICEMONKEY_TOKEN=...             (optional, für Ansagen direkt auf dem Echo)
  VOICEMONKEY_DEVICE=...
"""
from __future__ import annotations

import logging
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable

import httpx

from .states import LOOKS

log_ = logging.getLogger("agent_light.voice")

VOICEMONKEY_URL = "https://api-v3.voicemonkey.io/announce"
COOLDOWN_S = 20  # gleiche Ansage nicht öfter als alle 20 s
MIN_WORK_S = 30  # „fertig“ nur nach längerer Arbeit, nicht nach jeder kurzen Chat-Antwort
NAMES = {"claude": "Claude", "gemini": "Gemini", "codex": "Codex", "demo": "Claude"}
SAFE_DETAIL = re.compile(r"^[\w.\- ]{1,40}$")  # nur Projektnamen vorlesen, keine langen Texte


def text_for(source: str, state: str, detail: str = "") -> str | None:
    """Was gesagt wird. None = nichts sagen."""
    parts = source.split(":")
    who = NAMES.get(parts[1], parts[1].capitalize()) if parts[0] == "agent" and len(parts) > 1 else "Der Agent"
    where = f", {detail}" if detail and SAFE_DETAIL.match(detail) else ""
    if state == "agent_waiting":
        return f"{who} wartet auf dich{where}."
    if state == "agent_done":
        return f"{who} ist fertig{where}."
    if state == "ci_failed":
        repo = source.split(":", 1)[1].split("/")[-1] if ":" in source else ""
        return f"Build fehlgeschlagen{', ' + repo if repo else ''}."
    return None


def pc_command(text: str, platform: str = sys.platform,
               which: Callable[[str], str | None] = shutil.which) -> tuple[list[str], dict] | None:
    """Befehl + Umgebung für die Sprachausgabe. Der Text geht nie durch eine Shell."""
    env = {}
    if platform.startswith("win"):
        env["AGENT_LIGHT_SAY"] = text  # über die Umgebung, damit nichts im Befehl landet
        ps = ("Add-Type -AssemblyName System.Speech; "
              "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
              # deutsche Stimme nehmen, falls installiert (auf englischem Windows sonst Englisch)
              "$v = $s.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -like 'de*' } "
              "| Select-Object -First 1; "
              "if ($v) { $s.SelectVoice($v.VoiceInfo.Name) }; "
              "$s.Speak($env:AGENT_LIGHT_SAY)")
        return ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], env
    if platform == "darwin":
        return ["say", text], env  # Text beginnt immer mit einem Namen, nie mit "-"
    if which("spd-say"):
        return ["spd-say", "-l", "de", "-w", "--", text], env
    for prog in ("espeak-ng", "espeak"):
        if which(prog):
            return [prog, "-v", "de", "--", text], env
    return None


class Voice:
    """Spricht im Hintergrund, eine Ansage nach der anderen. Blockiert die Bridge nie."""

    def __init__(self, pc: bool = True, vm_token: str = "", vm_device: str = "",
                 run: Callable[..., object] = subprocess.run, http: httpx.Client | None = None,
                 clock: Callable[[], float] = time.monotonic):
        self.pc, self.vm_token, self.vm_device = pc, vm_token, vm_device
        self.run, self.http, self.clock = run, http, clock
        self._recent: dict[str, float] = {}
        self._warned: set[str] = set()
        self._q: queue.Queue[str] = queue.Queue(maxsize=5)
        self._thread: threading.Thread | None = None
        self._start_lock = threading.Lock()
        self._working_since: dict[str, float] = {}

    def __bool__(self) -> bool:
        return self.pc or bool(self.vm_token and self.vm_device)

    def on_change(self, source: str, state: str, detail: str = "", focus: bool = False) -> None:
        """Wird von der Engine bei jedem Zustandswechsel aufgerufen."""
        if not self:
            return
        now = self.clock()
        if state == "agent_working":
            self._working_since.setdefault(source, now)
            return
        started = self._working_since.pop(source, None)
        if state == "agent_done" and (started is None or now - started < MIN_WORK_S):
            return
        if focus and not LOOKS[state].critical:
            return
        text = text_for(source, state, detail)
        if not text:
            return
        if now - self._recent.get(text, -COOLDOWN_S) < COOLDOWN_S:
            return
        self._recent[text] = now
        try:
            self._q.put_nowait(text)
        except queue.Full:
            return  # lieber eine Ansage weglassen als ewig hinterherreden
        with self._start_lock:  # genau ein Sprecher, der dauerhaft wartet
            if self._thread is None:
                self._thread = threading.Thread(target=self._work, daemon=True, name="agent-light-voice")
                self._thread.start()

    def _work(self) -> None:
        while True:
            text = self._q.get()
            try:
                self.say(text)
            except Exception:
                pass

    def say(self, text: str) -> None:
        if self.pc:
            self._say_pc(text)
        if self.vm_token and self.vm_device:
            self._say_echo(text)

    def _warn(self, key: str, msg: str, *args) -> None:
        if key not in self._warned:
            self._warned.add(key)
            log_.warning(msg, *args)

    def _say_pc(self, text: str) -> None:
        cmd = pc_command(text)
        if cmd is None:
            self._warn("pc", "Keine Sprachausgabe gefunden (Linux: sudo apt install speech-dispatcher)")
            return
        args, extra = cmd
        try:
            self.run(args, env={**os.environ, **extra}, timeout=30, check=False,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))  # Windows: kein Fenster
        except Exception as e:
            self._warn("pc", "Sprachausgabe fehlgeschlagen: %s", type(e).__name__)

    def _say_echo(self, text: str) -> None:
        body = {"token": self.vm_token, "device": self.vm_device, "speech": text, "language": "de-DE"}
        try:
            c = self.http or httpx.Client(timeout=10)
            try:
                r = c.post(VOICEMONKEY_URL, json=body)
            finally:
                if self.http is None:
                    c.close()
            if r.status_code >= 400:
                self._warn("echo", "Voice Monkey antwortet mit HTTP %s", r.status_code)
        except httpx.HTTPError as e:  # ohne URL/Token im Log
            self._warn("echo", "Voice Monkey nicht erreichbar: %s", type(e).__name__)


def from_env() -> Voice:
    pc = os.environ.get("AGENT_LIGHT_VOICE", "on").strip().lower() not in ("off", "0", "false", "aus", "nein")
    return Voice(pc=pc, vm_token=os.environ.get("VOICEMONKEY_TOKEN", "").strip(),
                 vm_device=os.environ.get("VOICEMONKEY_DEVICE", "").strip())


def main(argv: list[str] | None = None) -> None:
    """Probe: python -m agent_light.sinks_voice"""
    v = from_env()
    v.pc = True
    v.say("Hallo, hier ist Agent Light. Claude wartet auf dich.")


if __name__ == "__main__":
    main()
