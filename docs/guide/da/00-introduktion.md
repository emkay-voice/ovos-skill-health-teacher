# Sundhedslæreren

*En vejledning til forældre, pædagoger, lærere og jer, der gennemser teksterne.*

> **Ikke gennemset endnu.** Ingen sundhedsfaglig (læge, sygeplejerske, sundhedsplejerske eller farmaceut) har læst teksterne igennem endnu. Læreren er udgivet som alpha: prøv den sammen med barnet, og lyt med.

Emkay er en stemmeassistent med et ansigt. Den er bygget på OpenVoiceOS, den åbne stemmeplatform, og kører i en browser på en tablet, en telefon eller en computer. **Sundhedslæreren** er en af Emkays lærere. Den har to dele. **Del A, hygiejne**, handler om hænder, hoste og nys, negle, hår og håndklæder – med en **håndvaskemakker**, der vasker hænder sammen med barnet i 20–30 sekunder, med en lille sang og en tegning af hænderne. **Del B, sygdom og medicin**, handler om bakterier og virus, at være syg, medicin og sikkerhed, lægen og vacciner, for de større børn immunforsvaret, smitte og sygdomme, hvordan vacciner virker, antibiotika og lidt førstehjælp, og for unge og voksne bakterier, virus og svampe og resistens, hvordan medicin virker og bivirkninger, pålidelig sundhedsviden og kroniske sygdomme som astma, type 1-diabetes og fødevareallergi.

Det meste af vejledningen er **lavet ud fra læreren selv** af `tools/make_guide.py`: hver sætning, hvert spørgsmål, hver forklaring, hvert nummer, man kan ringe til, og hver kilde. Det, du læser, er præcis det, læreren siger. Når en tekst ændres, laves vejledningen igen.

## Hvad den er

- **Samtaler – og en makker ved vasken.** Hver samtale er et par korte sætninger, nogle små spørgsmål med to svar og en afslutning. Håndvaskemakkeren tager ét lille skridt ad gangen.
- **En kilde til hver sætning.** Alt om sundhed bygger på officielle danske kilder: sundhed.dk, Sundhedsstyrelsen og Statens Serum Institut. Kilden står under sætningen på skærmen, mens den bliver sagt, og ved siden af er der en lille tegning – venlige bakterier, kroppens forsvarere eller en medicinpakke, der viser hvor man læser.
- **Altid hvor man ringer.** Hver samtale i del B slutter med, hvor man ringer: egen læge, lægevagten og alarmnummeret – ud fra landet i Emkays placering, hvert nummer med kilde og den dag, det er tjekket.
- **Tre niveauer.** Niveau 1 til ca. 4–8 år (hygiejne og første del af B), niveau 2 til ca. 8–12 år (med hygiejne i køkkenet og legen »bakterie eller virus?«) og niveau 3 til ca. 13 år og op – også voksne.
- **På 14 sprog.** Dansk og engelsk er skrevet i hånden. De andre er maskinoversat og bygger indtil videre på de danske kilder.
- **På enheden.** Alt kører på enheden. Kun *emne gennemgået* gemmes – intet om helbred.

## Hvad den ikke er

- **Ingen doser og ingen mængder af medicin** – heller ikke »normale«. Et spørgsmål om dosis får altid en venlig henvisning til apoteket eller lægen, også når det stilles til assistenten uden for læreren.
- **Ingen diagnoser og intet symptomtjek.** »Er jeg syg?« eller »har mit barn feber?« besvares aldrig – kun »det kan lægen svare på, sig det til en voksen«, og numrene.
- **Medicin kun fra en voksen.** Det siger læreren igen og igen.
- **Den spørger aldrig til barnets egne sygdomme** og gemmer intet om helbred.
- **Ikke en erstatning** for lægen, sygeplejersken eller sundhedsplejersken. Den kan gentage og forklare derhjemme, i barnets tempo.
- **Ikke gennemset endnu.** Indtil en sundhedsfaglig har læst hver tekst, er læreren kun ude som alpha, markeret som ikke gennemset i README'en, på PyPI, i kontrolpanelet og på dens kort i Emkay-butikken. Barnet hører aldrig advarslen – den er til de voksne.

## Sådan er vejledningen bygget op

1. *Introduktion* – denne.
2. *Sådan foregår det* – håndvaskemakkeren og en samtale.
3. *Grundreglerne, sikkerheden og privatlivet.*
4. *Til jer, der gennemser teksterne.*
5. *Samtalerne* – hvert emne med hver sætning, hvert spørgsmål og hver kilde.
6. *Håndvaskemakkeren, henvisningerne og hverdagens spørgsmål.*
7. *Hvor man ringer* – land for land, med kilder og datoer.
8. *Kilderne.*
9. *Gennemsynsark* – én linje pr. tekst, med plads til bemærkninger.
