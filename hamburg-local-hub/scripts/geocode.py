"""Statisches Geocoding über config/districts.json.

Bewusst KEIN Live-Geocoding (z. B. Nominatim): Tageslimits, Nutzungsbedingungen
und Verzögerung würden den Pipeline-Lauf bremsen und flaky machen.
Stattdessen: kuratierte Liste mit Aliassen + Koordinaten. Passt ein Alias auf
Titel/Beschreibung, wird der Ort übernommen – sonst bleibt location=None
(„nicht angegeben“). Es wird nie eine Location erfunden.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Optional


def _norm(text: str) -> str:
    """Fürs Matching: klein, Umlaute falten, Bindestriche/Satzzeichen normalisieren."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.replace("ß", "ss")
    replacements = {"ä": "ae", "ö": "oe", "ü": "ue"}
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text


def _alias_pattern(alias: str) -> re.Pattern:
    # Wortgrenzen tolerant: Anfang/Ende oder Nicht-Buchstabe/Ziffer
    return re.compile(r"(?<![a-z0-9])" + re.escape(_norm(alias)) + r"(?![a-z0-9])")


class PlaceIndex:
    def __init__(self, places: list[dict]):
        self.places = places
        index: list[tuple[int, dict, re.Pattern]] = []
        for place in places:
            for alias in place.get("aliases", [place["name"]]):
                index.append((len(alias), place, _alias_pattern(alias)))
        # Längste Aliasse zuerst: "Buchholz in der Nordheide" schlägt "Buchholz",
        # "Hamburg-Nord" schlägt evtl. enthaltene Teiltreffer.
        index.sort(key=lambda t: -t[0])
        self._index = index

    def match(self, text: str) -> Optional[dict]:
        if not text:
            return None
        haystack = _norm(text)
        for _length, place, pattern in self._index:
            if pattern.search(haystack):
                return {
                    "location": place["name"],
                    "region": place.get("region"),
                    "lat": place.get("lat"),
                    "lng": place.get("lng"),
                    "matched_alias": place.get("name"),
                }
        return None


def load_place_index(places: list[dict]) -> PlaceIndex:
    return PlaceIndex(places)
