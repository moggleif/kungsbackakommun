---
status: accepted
date: 2027-01-02
decision-makers: projektägaren
consulted: AI-agenten
---

# Hämtningsläget skrivs av steg 2 i en egen fil

## Context and Problem Statement

PolitikSveriges startsida ska färga varje kommun och region efter hur
stor del av dokumenten som är hämtad (K125,
[#662](https://github.com/moggleif/kungsbackakommun/issues/662)). Poolen
vet vad som är hämtat, men inte hur mycket som återstår: ett dokument
som väntar på nästa körning står bara i kandidatlistan, som raderas med
jobbet. Hur får startsidan båda talen?

## Decision Drivers

* Andelen ska räknas av det källan har, inte av det poolen har.
* En körning utan ändringar ska inte ge en PR.
* Startsidan ska inte behöva läsa hundratals repons dokument.

## Considered Options

* A – Steg 2 skriver två tal i en egen fil i repot
* B – Ett eget kommando efter steg 2
* C – Startsidan räknar ur körningens logg

## Decision Outcome

Vald: A, eftersom steg 2 redan har kandidaterna och poolen i minnet, och
ingen nattkörning behöver ett nytt steg. `hamtningslage/<kommun>.json`
skrivs efter varje del, utan tid. Arkivet räknas inte: det fyller luckor
i det som källan inte längre har, och dess lista är olika lång varje
natt.

### Consequences

* Bra, eftersom andelen också är rätt mitt i den första hämtningen.
* Bra, eftersom en fil som saknas betyder att läget är okänt.
* Dåligt, eftersom nattkörningens prövning av vilka filer som får
  ändras släpper igenom en katalog till, här och i datarepona.
* Neutralt, eftersom ett dokument som källan har men som inte går att
  hämta håller andelen under 100 %.

### Confirmation

`tests/test_hamtningslage.py` prövar talen när allt är hämtat, när en fil
saknas, efter en del och för en tidigare källnyckel, och att arkivet inte
skriver filen.

## Pros and Cons of the Options

### A – Steg 2 skriver filen

* Bra, eftersom inget läses om.
* Dåligt, eftersom steg 2 får ännu en utdata.

### B – Ett eget kommando

* Bra, eftersom steg 2 är orört.
* Dåligt, eftersom varje datarepos nattkörning måste ändras, och poolen
  läses en gång till.

### C – Körningens logg

* Bra, eftersom inget ändras här.
* Dåligt, eftersom loggen kräver inloggning, raderas efter en tid och
  inte har ett format att lita på.
