# Felsökning

## iPhone visar inte skrivaren

iOS är strängare än andra klienter. Kontrollera att IPP-svaret går igenom testet:

```bash
ipptool -tv ipp://localhost/printers/Samsung_C480W get-printer-attributes.test | grep -E 'PASS|FAIL|Duplicate'
```

Vid **FAIL** med ett attribut som skickas två gånger, till exempel `media-default`: ta bort dubbletten från kön
(`lpadmin -p Samsung_C480W -R media-default`) och sätt formatet bara via `-o PageSize=A4`.

Kontrollera också annonsen: `avahi-browse -rt _ipp._tcp` ska visa `URF=` och `Color=T`.

## Klienterna förväljer Letter i stället för A4

`media-ready` visar Letter/Legal. Lägg till `DefaultPaperSize A4` i `cupsd.conf` och `a4` i `/etc/papersize`,
och starta sedan om CUPS.

## Svartvita jobb fastnar: "gstopxl filter failed"

Du använder den generiska PCL-XL-PPD:n. Byt till Samsungs PS-PPD ([ubuntu.md, 2.1](ubuntu.md#21-samsungs-ppd)).

## Skannern: motorn går men inget skannas, sedan "Fel under enhets-I/O"

Någon har valt ADF som källa, och skannern har hängt sig.

1. Stäng av skrivaren, vänta 10 sekunder och slå på den igen (`usbreset` räcker inte).
2. Kontrollera: `scanimage -L` ska visa `xerox_mfp:…`.
3. Installera ADF-patchen för AirSane och `config.local.js` för scanservjs, så att ADF inte går att välja.

Läsa status för AirSane:

```bash
curl -s http://localhost:8090/eSCL/ScannerStatus
# JobStateReason ResourcesAreNotReady = fel från SANE (t.ex. ADF)
```

## scanservjs hittar inte skannern efter en omstart av skrivaren

USB-adressen har ändrats. Installera udev-regeln `config/udev/99-scanservjs-c480w.rules`, eller töm cachen manuellt:

```bash
rm -f /var/lib/scanservjs/devices.json
```

## Skannern syns två gånger på servern eller i scanservjs

Backendarna `airscan`/`escl` är på i serverns `/etc/sane.d/` och hittar AirSane själv. Stäng av dem där.

## "Printer worn out" / förbrukningsdelar som inte är original

Den här servern påverkar inte det. Räknarna för bildtrumma, band med mera kan nollställas i skrivarens
servicemeny (*Tech Mode* → *Data Setup* → *Clear Count*). Läs servicemanualen och gör det på egen risk.
Tonerkassetternas chip avgör själv vad det rapporterar.
