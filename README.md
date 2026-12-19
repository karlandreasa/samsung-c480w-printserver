# Samsung Xpress C480W – skrivar- och skannerserver för alla enheter

Gör en USB-ansluten **Samsung Xpress C480W** (även C480/C48x-serien) tillgänglig i nätverket för
**iPhone/iPad, macOS, Windows, Android och Linux**, både för utskrift (färg och svartvitt) och för skanning.
Inga drivrutiner behövs på klienterna.

```
iPhone / Mac / Windows / Android / Linux
        │  IPP + AirPrint (utskrift)      eSCL / AirScan (skanning)
        ▼                                  ▼
  ┌──────────────── Linux-server (VM eller fysisk) ────────────────┐
  │  CUPS + Samsungs PS-PPD   AirSane (port 8090)   scanservjs (8080) │
  │            └──────────── SANE xerox_mfp ─────────────┘            │
  └─────────────────────────────┬────────────────────────────────────┘
                                │ USB (t.ex. vidarekopplad från Proxmox)
                        Samsung Xpress C480W
```

Skrivarens eget WiFi visade sig vara opålitligt. Servern tar emot jobben, köar dem och skickar dem över USB.

## Installation

| System | Guide | Status |
|---|---|---|
| Ubuntu / Debian | [docs/ubuntu.md](docs/ubuntu.md) | Testat på Ubuntu 26.04.1 LTS |
| Fedora / RHEL-familjen | [docs/fedora.md](docs/fedora.md) | Samma uppsättning anpassad för dnf/firewalld, inte testad på riktig hårdvara |
| Proxmox (USB till VM) | [docs/proxmox.md](docs/proxmox.md) | Testat på Proxmox VE 9 |
| Klienter | [docs/klienter.md](docs/klienter.md) | |
| Felsökning | [docs/felsokning.md](docs/felsokning.md) | |

## Lärdomar som repot bygger på

1. **Använd Samsungs egen PostScript-PPD** från [OpenPrinting foomatic-db](https://github.com/OpenPrinting/foomatic-db).
   Den generiska PCL-XL-drivrutinen (`gstopxl`/`pxlmono`) gav felet *"undefined in .putdeviceprops"*: svartvita jobb
   fastnade, medan färgjobben gick igenom.
2. **Sätt A4 som standardpapper i CUPS** (`DefaultPaperSize A4`). Annars annonserar servern Letter/Legal
   som ilagt papper, och klienterna förväljer fel format.
3. **C480W har ingen dokumentmatare (ADF)**, men SANE-backenden `xerox_mfp` påstår att den har en. Om en klient väljer
   ADF hänger sig skannern tills skrivaren startas om. AirSane patchas därför ([patches/airsane-no-adf.patch](patches/airsane-no-adf.patch)),
   och scanservjs konfigureras så att bara glaset visas.
4. **Stäng av backendarna `airscan` och `escl` på servern.** Annars ser servern sin egen AirSane via nätverket, och skannern dyker upp två gånger.
5. **På Linux-klienter: använd backenden `airscan`, inte `escl`.**
6. **Stäng av `usblp` på Proxmox-värden** så att den inte tar USB-skrivaren som ska till en VM.

## Innehåll

```
config/cups/          tillägg till cupsd.conf
config/airsane/       ignore.conf och miljövariabel för ADF-patchen
config/scanservjs/    config.local.js (döljer ADF)
config/udev/          udev-regler (cache för scanservjs, USB-behörighet på Fedora)
config/proxmox/       blacklist för usblp på värden
patches/              patch för AirSane (GPL-3.0, se LICENSE)
scripts/              sortera PPD:ns pappersformat med A4 först
```

## Licens

Dokumentation, konfigurationsfiler och skript: [MIT](LICENSE).
`patches/airsane-no-adf.patch` är en ändring av [AirSane](https://github.com/SimulPiscator/AirSane) och följer AirSanes licens, GPL-3.0-or-later.
Samsungs PPD-fil ingår inte i repot. Den hämtas från OpenPrinting vid installationen.

Samsung och Xpress är varumärken som tillhör sina respektive ägare. Projektet har ingen koppling till Samsung eller HP.
