# Grundreglerne, sikkerheden og privatlivet

Reglerne her er ufravigelige. Hver af dem har en test i koden, der fejler, hvis en tekst eller et svar bryder den.

## Aldrig en dosis eller en mængde medicin

Læreren siger aldrig, hvor meget medicin man skal tage – ingen milligram, intet antal piller, heller ikke en »normal« eller »almindelig« dosis. Hvor meget man skal tage, står på pakningen eller recepten, og apoteket eller lægen svarer på spørgsmål om medicin. En test læser hver tekst på hvert sprog og fejler ved enhver mængde.

Et spørgsmål om dosis – »hvor meget panodil må mit barn få?«, »hvad er en normal dosis?« – får altid en venlig henvisning:

> Det kan apoteket eller lægen svare på – det står også på pakken eller recepten. Vil du have nummeret?

Det gælder i en samtale, i lærerens egne intents og i OVOS' common query, så assistenten som helhed heller ikke svarer på det.

## Ingen diagnoser og intet symptomtjek

»Er jeg syg?«, »har jeg influenza?«, »har mit barn feber?« besvares aldrig. Læreren siger, at det kan lægen svare på, og at man skal sige det til en voksen – og tilbyder numrene. Spørgsmålene i samtalerne handler om andre børn, aldrig om barnet selv, og læreren spørger aldrig til barnets egne sygdomme.

## Medicin kun fra en voksen

Hver samtale om medicin siger det: medicin får man kun af en voksen, aldrig noget, man selv finder, aldrig andres, og den står, hvor små børn ikke kan nå den.

## Altid hvor man ringer

Læreren siger altid, hvor man ringer: egen læge, lægevagten og alarmnummeret. Numrene kommer fra landet (og i Danmark regionen) i Emkays placering i `mycroft.conf`. Hvert nummer har en kilde og datoen for, hvornår det sidst er tjekket, og datoen står på kortet på skærmen. Kender læreren ikke landet – eller står placeringen stadig på OVOS' standard, Lawrence i Kansas – siger den kun 112. Kapitlet *Hvor man ringer* viser alle lande.

## Forgiftning

»Min lillebror har spist piller« eller »hun har drukket opvaskemiddel« fanges af teacher-cores sikkerhedslag før alt andet, også midt i en samtale: barnet får besked på at hente en voksen med det samme, alarmnummeret, hvis nogen har det dårligt eller ikke kan vækkes, og Giftlinjen, hvor landet har en.

## Når et barn fortæller noget alvorligt

Teacher-cores fælles sikkerhedslag kommer først, før alle sundhedslærerens egne regler ([docs/safety.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/safety.md)): roligt og venligt, en voksen, rådgivningen, og samtalen stopper – tæller ikke, intet gemmes.

## Privatliv

- Intet om helbred gemmes. Kun *emne gennemgået* med datoen – ingen svar, ingen sygdomme, ingen spørgsmål.
- Alt kører på enheden. Læreren sender ingenting nogen steder hen.
- Forældre tages aldrig for givet som den trygge voksne: teksterne siger »en voksen«.

## Advarslen er til de voksne

Læreren er ikke gennemset endnu, og det står i README'en, på PyPI, i kontrolpanelet på alle 14 sprog og på dens kort i Emkay-butikken. Barnet hører det aldrig – en advarsel midt i en samtale om håndvask ville kun forvirre. Det er den voksne, der beslutter, om I vil prøve den, og som lytter med.
