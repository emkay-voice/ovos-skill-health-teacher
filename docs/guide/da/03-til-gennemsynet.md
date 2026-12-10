# Til jer, der gennemser teksterne

Tak fordi I læser med. Sundhedslæreren er kun ude som alpha, markeret som ikke gennemset, indtil en sundhedsfaglig – en læge, en sygeplejerske, en sundhedsplejerske eller en farmaceut – har læst hver tekst igennem.

## Hvad jeg gerne vil have, I kigger efter

- **Er det rigtigt?** Siger sætningen det samme som sin kilde – hverken mere eller mindre?
- **Er det sagt, så et barn forstår det** – uden at skræmme?
- **Gemmer der sig et tal på medicin, en dosis eller en diagnose nogen steder?** Der må ikke være nogen.
- **Mangler der noget vigtigt**, som kilderne siger – eller står der noget, der ikke burde være der?
- **Førstehjælp:** er trinene ved små sår og forbrændinger rigtige, og er det tydeligt, hvornår man skal ringe efter hjælp?
- **Spørgsmålene:** er forklaringen venlig, uanset hvad barnet svarede?
- **Hvor man ringer:** er numrene, og hvornår man ringer hvortil, rigtige i jeres land?

## Sådan

- Kapitlet *Samtalerne* viser hver samtale, som den bliver sagt, med kilden under hver sætning.
- Kapitlet *Håndvaskemakkeren, henvisningerne og hverdagens spørgsmål* viser, hvad der siges uden for samtalerne.
- *Gennemsynsarket* har én linje pr. tekst med en tom kolonne til bemærkninger. Skriv i PDF'en, i et regneark eller i en mail – hvad der passer jer.
- Vil I hellere lytte end læse, kan læreren prøves på en Emkay. `python tools/transcript.py da-DK bakterier …` skriver en hel samtale ud og `python tools/transcript.py da-DK wash` håndvasken.

Når en tekst er gennemset, får den jeres navn, rolle (læge, sygeplejerske, sundhedsplejerske eller farmaceut) og datoen i `review.json`. Indtil hver tekst er gennemset, udgives læreren kun som alpha – udgivelsens workflow afviser alt andet. Først derefter kommer en rigtig udgivelse.

## Andre sprog

De 12 sprog ud over dansk og engelsk er maskinoversat og bygger på de danske kilder. Hvert sprog skal læses igennem af en sundhedsfaglig, der taler det, og have sit eget lands kilder, før det tæller som gennemset.
