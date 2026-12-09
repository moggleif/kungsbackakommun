"""Krav: K124 i docs/02-KRAV.md, ADR-0148. Test: tests/test_textning.py.

En textning i WebVTT läses som repliker: när repliken börjar i inspelningen
och vad som sägs. En BOM först tas bort. Ett block utan tidsrad, som
huvudet eller en anteckning, är ingen replik.
"""

from dataclasses import dataclass

PIL = " --> "


@dataclass(frozen=True)
class Replik:
    # Hela sekunder från inspelningens början.
    start: int
    text: str


def repliker(vtt: str) -> list[Replik]:
    vtt = vtt.removeprefix("\ufeff")
    if not vtt.startswith("WEBVTT"):
        raise ValueError("textningen börjar inte med WEBVTT")
    block = vtt.replace("\r\n", "\n").split("\n\n")
    return [r for b in block if (r := replik(b.splitlines())) is not None]


def replik(rader: list[str]) -> Replik | None:
    for nr, rad in enumerate(rader):
        if PIL in rad:
            return Replik(sekunder(rad.split(PIL)[0]), " ".join(rader[nr + 1 :]))
    return None


# `mm:ss.ttt` eller `hh:mm:ss.ttt`.
def sekunder(tid: str) -> int:
    delar = reversed(tid.strip().split(":"))
    return int(sum(float(d) * 60**i for i, d in enumerate(delar)))
