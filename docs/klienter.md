# Klienter

Ingen klient behöver Samsungs drivrutin. **Installera den inte**: jobbet skulle då behandlas två gånger.

## Utskrift

| Klient | Gör så här |
|---|---|
| iPhone / iPad | Dela → Skriv ut → välj **Samsung C480W @ servern** (AirPrint) |
| macOS | Systeminställningar → Skrivare → Lägg till; den visas som AirPrint |
| Android | Inbyggd utskriftstjänst eller Mopria Print Service |
| Windows 10/11 | Inställningar → Skrivare och skannrar → Lägg till enhet. Använder *Microsoft IPP Class Driver*. Manuellt: `http://<SERVER-IP>:631/printers/Samsung_C480W` |
| Linux | Hittas automatiskt som drivrutinsfri IPP-skrivare (IPP Everywhere) |

Samsung-specifika val (tonerspar, färgläge) syns inte på klienterna. Ställ in dem som standard på servern:
`lpadmin -p Samsung_C480W -o <Option>=<Värde>`. Se tillgängliga val med `lpoptions -p Samsung_C480W -l`.

Efter ändringar på servern sparar vissa klienter skrivarens egenskaper. Ta bort skrivaren och lägg till den igen,
eller slå av och på WiFi på telefonen.

## Skanning

| Klient | Gör så här |
|---|---|
| iPhone / iPad | Ingen inbyggd skanning via AirScan; använd en eSCL-app, eller webbgränssnittet `http://<SERVER-IP>:8080/` i Safari |
| macOS | Digitala bilder / Förhandsvisning; skannern visas som *Bonjour-skanner* |
| Android | Mopria Scan, eller webbgränssnittet |
| Windows 10/11 | Inställningar → Skrivare och skannrar → Lägg till enhet → *Öppna skanner* (Windows Scan-appen) |
| Linux | Installera `sane-airscan`. Använd backenden **airscan**, inte **escl** |

### Linux: dubbletter (airscan + escl)

Både `airscan` och den inbyggda `escl` hittar samma AirSane-skanner. Enligt AirSanes dokumentation är det bara
`airscan` som är kompatibel. Stäng av `escl` på klienten:

```bash
sudo sed -i -E 's/^escl$/#escl/' /etc/sane.d/dll.conf
```

### Webbgränssnitt

- scanservjs: `http://<SERVER-IP>:8080/` (fungerar i alla webbläsare, även på telefon)
- AirSane: `http://<SERVER-IP>:8090/`
