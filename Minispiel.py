#!/usr/bin/env python3
"""Growth Mindset Minispiel2

Textbasiertes Quiz zum Üben von Growth Mindset Reaktionen.
Diese Version kann auch über einen Browser gespielt werden.
"""

from __future__ import annotations

import http.server
import os
import socketserver
import sys
import webbrowser
from pathlib import Path
from typing import TypedDict, List


class Round(TypedDict):
    situation: str
    choices: List[str]
    correct: int
    insight: str


ROUNDS: List[Round] = [
    {
        "situation": "Dein erster Lösungsweg funktioniert nicht.",
        "choices": [
            "Dann bin ich wohl nicht gut darin.",
            "Ich probiere eine andere Strategie und prüfe, wo es hakt.",
            "Ich warte, bis jemand die Aufgabe für mich löst."
        ],
        "correct": 1,
        "insight": "Neue Strategien machen aus einem Fehler einen nächsten Versuch."
    },
    {
        "situation": "Eine Mitschülerin oder ein Mitschüler löst die Aufgabe schneller als du.",
        "choices": [
            "Andere können das eben, ich nicht.",
            "Ich frage nach, welcher Lösungsweg genutzt wurde.",
            "Dann lohnt sich mein eigener Versuch nicht mehr."
        ],
        "correct": 1,
        "insight": "Andere können Vorbilder und Lernquellen sein – kein Beweis gegen die eigene Fähigkeit."
    },
    {
        "situation": "Du bekommst eine kritische Rückmeldung.",
        "choices": [
            "Ich höre genau hin und wähle einen Punkt zum Verbessern.",
            "Die Rückmeldung beweist, dass ich ungeeignet bin.",
            "Ich ignoriere sie lieber."
        ],
        "correct": 0,
        "insight": "Konkretes Feedback zeigt dir einen möglichen nächsten Lernschritt."
    },
    {
        "situation": "Vor dir liegt eine besonders schwierige Aufgabe.",
        "choices": [
            "Ich teile sie in kleine Schritte und beginne mit dem ersten.",
            "Wenn es schwer ist, fehlt mir das Talent.",
            "Ich wähle lieber nur Aufgaben, die ich sicher kann."
        ],
        "correct": 0,
        "insight": "Herausforderungen sind Trainingsgelegenheiten. Kleine Schritte machen sie bearbeitbar."
    },
    {
        "situation": "Du denkst: 'Ich kann das nicht.'",
        "choices": [
            "Das stimmt vermutlich für immer.",
            "Andere sollen es einfach übernehmen.",
            "Ich kann das noch nicht – was brauche ich als Nächstes?"
        ],
        "correct": 2,
        "insight": "Das Wort 'noch' öffnet den Blick für Entwicklung und Unterstützung."
    },
    {
        "situation": "Du hast dich angestrengt, aber bisher kaum Fortschritt gemacht.",
        "choices": [
            "Ich mache einfach immer wieder genau dasselbe.",
            "Ich ändere meine Strategie und hole mir gezielt Unterstützung.",
            "Anstrengung bringt offenbar nie etwas."
        ],
        "correct": 1,
        "insight": "Growth Mindset bedeutet nicht nur mehr Mühe, sondern auch bessere Strategien und passende Hilfe."
    }
]


class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True


def clear_console() -> None:
    command = "cls" if os.name == "nt" else "clear"
    os.system(command)


def read_choice(number_of_choices: int) -> int:
    while True:
        answer = input(f"Deine Wahl (1-{number_of_choices}): ").strip()
        if answer.isdigit():
            value = int(answer)
            if 1 <= value <= number_of_choices:
                return value - 1
        print(f"Bitte gib eine Zahl von 1 bis {number_of_choices} ein.")


def show_intro() -> None:
    clear_console()
    print("=== Growth Mindset Minispiel ===")
    print("Lerne, welche Reaktionen ein Growth Mindset fördern.")
    print("Du bekommst sechs Situationen. Wähle jeweils die passende Antwort.")
    print()
    input("Drücke Enter, um zu starten...")


def show_result(score: int, total: int) -> None:
    print("\n=== Ergebnis ===")
    print(f"Du hast {score} von {total} Growth-Mindset-Antworten erkannt.")
    if score == total:
        print("Fantastisch! Deine Pflanze ist kräftig gewachsen.")
    elif score >= total - 1:
        print("Super! Du bist auf dem richtigen Weg und hast fast alle richtigen Antworten gewählt.")
    elif score >= total // 2:
        print("Gut gemacht. Du hast bereits ein Wachstumsmindset gezeigt, und es gibt noch mehr zu lernen.")
    else:
        print("Das ist ein guter Start. Denke daran: Fehler sind Lernchancen.")
    print("\nMein Motto: Ich kann es noch nicht – aber ich kann den nächsten Schritt gehen.")


def play_round(round_index: int, game_round: Round) -> bool:
    clear_console()
    print(f"Runde {round_index + 1} von {len(ROUNDS)}")
    print("--------------------------------------")
    print(game_round["situation"])
    print()
    for idx, choice in enumerate(game_round["choices"], start=1):
        print(f"  {idx}. {choice}")
    print()

    selected = read_choice(len(game_round["choices"]))
    is_correct = selected == game_round["correct"]

    print()
    if is_correct:
        print("✅ Wachstumsschritt!")
    else:
        print("❌ Noch nicht.")
    print(game_round["insight"])
    print()
    input("Drücke Enter für die nächste Runde...")
    return is_correct


def run_browser() -> int:
    web_dir = Path(__file__).parent
    os.chdir(web_dir)

    port = 8000
    handler = http.server.SimpleHTTPRequestHandler
    for candidate in range(port, port + 10):
        try:
            with ReusableTCPServer(("", candidate), handler) as httpd:
                url = f"http://localhost:{candidate}/"
                print(f"Starte Webversion unter {url}")
                print("Öffne den Link im Browser oder drücke Strg+C zum Beenden.")
                webbrowser.open(url)
                try:
                    httpd.serve_forever()
                except KeyboardInterrupt:
                    print("\nWebserver wird beendet.")
                return 0
        except OSError:
            continue

    print("Kein freier Port gefunden. Bitte prüfen Sie laufende Server.")
    return 1


def main_console() -> int:
    while True:
        show_intro()
        score = 0

        for index, game_round in enumerate(ROUNDS):
            if play_round(index, game_round):
                score += 1

        clear_console()
        show_result(score, len(ROUNDS))
        print()

        retry = input("Möchtest du noch einmal spielen? (j/n): ").strip().lower()
        if retry not in {"j", "ja", "y", "yes"}:
            print("\nDanke fürs Spielen! Weiterhin viel Erfolg beim Wachsen.")
            return 0


def main() -> int:
    if len(sys.argv) > 1:
        argument = sys.argv[1].lower()
        if argument in {"cli", "--cli", "console"}:
            return main_console()
        if argument in {"web", "--web", "browser"}:
            return run_browser()

    return run_browser()


if __name__ == "__main__":
    raise SystemExit(main())
