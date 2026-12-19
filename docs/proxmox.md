# Proxmox: skrivaren via USB till en VM

Testat på Proxmox VE 9.

## 1. Hindra värden från att ta skrivaren

Om värdens `usblp`-drivrutin tar enheten kan VM:en få problem: första utskriften fungerar och sedan
låser sig kön.

```bash
cp config/proxmox/blacklist-usblp.conf /etc/modprobe.d/
update-initramfs -u      # gäller efter omstart; eller nu: rmmod usblp
```

## 2. Vidarekoppla med tillverkar- och produkt-ID, inte med port

```bash
lsusb | grep -i samsung          # ID 04e8:347e Samsung … C48x Series
qm set <VMID> -usb2 host=04e8:347e
```

Med `host=04e8:347e` följer skrivaren med till VM:en, oavsett vilken USB-port den sitter i och om
USB-adressen ändras efter en omstart. Att vidarekoppla med port (`host=3-3`) är känsligare.

En USB-enhet kan bara vidarekopplas till **en** VM som är igång åt gången. Kontrollera att inga
andra VM:ar på samma värd har samma ID i sin konfiguration.

## 3. Tips

- Om en skrivare eller dongel kopplades in efter att VM:en startade, starta om VM:en.
- Kontrollera i VM:en: `lsusb | grep -i samsung`.
- USB-felet `-71` i `dmesg` på värden betyder oftast en dålig kabel eller port. Byt port.
