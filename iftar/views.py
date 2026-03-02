from __future__ import annotations

import csv
import secrets
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


@dataclass
class Participant:
    raw: dict[str, str]

    @property
    def id(self) -> str:
        return self.raw.get("id", "")

    @property
    def display_items(self) -> list[tuple[str, str]]:
        items: list[tuple[str, str]] = []
        for key, value in self.raw.items():
            label = key.replace("_", " ").replace("-", " ").title()
            items.append((label, value))
        return items


def _load_participants(data_file: Path) -> list[Participant]:
    if not data_file.exists():
        return []

    with data_file.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [Participant(row) for row in reader if row.get("id")]


def _find_participant_by_id(participants: list[Participant], participant_id: str) -> Participant | None:
    participant_id = participant_id.strip()
    for p in participants:
        if p.id.strip() == participant_id:
            return p
    return None


def _ensure_tokens_file(tokens_file: Path) -> None:
    if not tokens_file.exists():
        tokens_file.touch()


def _load_tokens(tokens_file: Path) -> dict[str, str]:
    tokens: dict[str, str] = {}
    if not tokens_file.exists():
        return tokens

    with tokens_file.open(newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 2:
                tokens[row[0].strip()] = row[1].strip()
    return tokens


def _save_token(tokens_file: Path, participant_id: str, token: str) -> None:
    created_at = datetime.now().isoformat(timespec="seconds")
    with tokens_file.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([participant_id, token, created_at])


def _get_or_create_token(participant_id: str) -> str:
    tokens_file: Path = Path(settings.TOKENS_FILE)
    _ensure_tokens_file(tokens_file)
    tokens = _load_tokens(tokens_file)

    existing = tokens.get(participant_id.strip())
    if existing:
        return existing

    token = secrets.token_urlsafe(8).upper()
    _save_token(tokens_file, participant_id, token)
    return token


def lookup_view(request: HttpRequest) -> HttpResponse:
    context: dict[str, Any] = {
        "participant": None,
        "token": None,
        "error": None,
        "entered_id": "",
    }

    if request.method == "POST":
        entered_id = request.POST.get("participant_id", "").strip()
        context["entered_id"] = entered_id

        if not entered_id:
            context["error"] = "Please enter a valid ID."
        else:
            participants = _load_participants(Path(settings.DATA_FILE))
            participant = _find_participant_by_id(participants, entered_id)
            if not participant:
                context["error"] = "No matching record was found for this ID."
            else:
                context["participant"] = participant
                context["token"] = _get_or_create_token(participant.id)

    return render(request, "iftar/lookup.html", context)

