"""Où sont le skill et le dossier durable de l'utilisateur."""

import os
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]


# La variable sert aux tests : ils ne touchent jamais le vrai dossier de l'utilisateur.
MAISON = Path(os.environ.get("TRANSCRIPTION_COURS_MAISON") or Path.home() / ".transcription-cours-video")
