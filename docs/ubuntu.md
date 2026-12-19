# Installation på Ubuntu / Debian

Testat på Ubuntu Server 26.04.1 LTS i en Proxmox-VM, med skrivaren vidarekopplad via USB ([proxmox.md](proxmox.md)).
Alla kommandon körs som root (`sudo -i`).

Byt ut `<SERVER-IP>` mot serverns adress. Ge servern en fast IP-adress eller en DHCP-reservation.

## 1. Grundpaket

```bash
apt update
apt install -y cups cups-filters ghostscript avahi-daemon avahi-utils \
               sane-utils usbutils curl git
```

`cups-browsed` behövs inte på en server. Det kan skapa dubbletter av köer från andra skrivarservrar i nätverket.

```bash
systemctl disable --now cups-browsed
```

Valfritt, men praktiskt: svensk tid och A4 i hela systemet.

```bash
timedatectl set-timezone Europe/Stockholm
apt install -y locales
sed -i -E 's/^# *(sv_SE.UTF-8 UTF-8)/\1/; s/^# *(en_US.UTF-8 UTF-8)/\1/' /etc/locale.gen
locale-gen
update-locale LANG=en_US.UTF-8 LC_PAPER=sv_SE.UTF-8 LC_TIME=sv_SE.UTF-8 \
  LC_NUMERIC=sv_SE.UTF-8 LC_MEASUREMENT=sv_SE.UTF-8
echo a4 > /etc/papersize
```

## 2. Utskrift (CUPS + AirPrint)

### 2.1 Samsungs PPD

```bash
curl -L -o /root/Samsung_C48x_Series.ppd \
  https://raw.githubusercontent.com/OpenPrinting/foomatic-db/master/db/source/PPD/Samsung/PS/Samsung_C48x_Series.ppd
sha256sum /root/Samsung_C48x_Series.ppd
# testad version: 69a0edf0e207721a0fe433e1fc418c8f1a65759b4736594dbfcf8b4379c65a9e
```

Använd **inte** den generiska PCL-XL-drivrutinen. Med den fastnar svartvita jobb.

### 2.2 Skapa kön

Ta fram skrivarens USB-adress (den innehåller serienumret):

```bash
lpinfo -v | grep -i samsung
# usb://Samsung/C48x%20Series?serial=XXXXXXXXXXXXXXX&interface=1
```

```bash
URI='usb://Samsung/C48x%20Series?serial=XXXXXXXXXXXXXXX&interface=1'   # från lpinfo

lpadmin -p Samsung_C480W -E -v "$URI" -P /root/Samsung_C48x_Series.ppd \
  -D "Samsung C480W" -L "Utskriftsserver" \
  -o printer-is-shared=true \
  -o printer-error-policy=retry-job \
  -o PageSize=A4
lpadmin -d Samsung_C480W
```

`retry-job` gör att ett jobb väntar och försöker igen om skrivaren är avstängd eller upptagen, i stället för att kön stoppas.

### 2.3 Dela i nätverket

```bash
cupsctl --share-printers
# Lägg till överst i /etc/cups/cupsd.conf (se config/cups/cupsd-additions.conf):
sed -i '1i DefaultPaperSize A4' /etc/cups/cupsd.conf
grep -q '^BrowseLocalProtocols' /etc/cups/cupsd.conf || echo 'BrowseLocalProtocols dnssd' >> /etc/cups/cupsd.conf
cupsd -t && systemctl restart cups
```

`cupsctl --share-printers` gör att CUPS lyssnar på port 631 och tillåter `@LOCAL`, alltså datorer i samma nätverk.

### 2.4 Valfritt: A4 först i listan över format

```bash
python3 -I scripts/reorder-ppd-a4-first.py /etc/cups/ppd/Samsung_C480W.ppd
systemctl restart cups
```

### 2.5 Kontrollera

```bash
lpstat -p -d
avahi-browse -rt _ipp._tcp | grep -A8 C480W        # ska visa URF=…, Color=T
ipptool -tv ipp://localhost/printers/Samsung_C480W get-printer-attributes.test | \
  grep -E 'PASS|FAIL|media-default|media-ready'      # PASS, iso_a4 som standard
lp -d Samsung_C480W /usr/share/cups/data/testprint
lp -d Samsung_C480W -o ColorModel=Gray /usr/share/cups/data/testprint
```

Om `get-printer-attributes` ger **FAIL** visar iPhone inte skrivaren. Se [felsokning.md](felsokning.md).

## 3. Skanning

### 3.1 SANE

```bash
scanimage -L
# device `xerox_mfp:libusb:002:003' is a Samsung C48x Series multi-function peripheral
```

AirSane kör som användaren `saned`, och USB-enheten ägs av `root:lp`:

```bash
usermod -aG lp saned
sudo -u saned scanimage -L      # ska också visa xerox_mfp
```

Stäng av nätverksbackendarna **på servern**, så att AirSane inte ser sig själv:

```bash
sed -i -E 's/^escl$/#escl/' /etc/sane.d/dll.conf
sed -i -E 's/^airscan$/#airscan/' /etc/sane.d/dll.d/airscan 2>/dev/null || true
```

### 3.2 AirSane (eSCL/AirScan för iOS, macOS, Windows, Android, Linux)

```bash
apt install -y libsane-dev libjpeg-dev libpng-dev libavahi-client-dev \
               libusb-1.0-0-dev cmake g++
cd /usr/local/src
git clone --branch v0.4.16 https://github.com/SimulPiscator/AirSane.git
cd AirSane
git apply /path/till/repot/patches/airsane-no-adf.patch
mkdir build && cd build
cmake .. && make -j"$(nproc)"
make install

cp /path/till/repot/config/airsane/ignore.conf /etc/airsane/ignore.conf
cat /path/till/repot/config/airsane/airsane.env-additions >> /etc/default/airsane

systemctl daemon-reload
systemctl enable --now airsaned
systemctl disable --now saned 2>/dev/null || true
```

Kontrollera att bara glaset annonseras:

```bash
curl -s http://localhost:8090/eSCL/ScannerCapabilities | grep -oE '<scan:(Platen|Adf)>'
# <scan:Platen>     (ingen <scan:Adf>)
```

AirSane har också ett enkelt webbgränssnitt på `http://<SERVER-IP>:8090/`.

### 3.3 scanservjs (webbgränssnitt, port 8080)

```bash
curl -L -o /tmp/scanservjs.deb \
  https://github.com/sbs20/scanservjs/releases/download/v3.3.0/scanservjs_3.3.0-1_all.deb
apt install -y /tmp/scanservjs.deb

cp /path/till/repot/config/scanservjs/config.local.js /usr/lib/scanservjs/config/
cp /path/till/repot/config/udev/99-scanservjs-c480w.rules /etc/udev/rules.d/
udevadm control --reload
rm -f /var/lib/scanservjs/devices.json
systemctl restart scanservjs
```

Udev-regeln tömmer scanservjs cache över enheter varje gång skrivaren ansluts. Skannerns USB-adress
(`libusb:002:003`) ändras när skrivaren startas om, och utan regeln hittar scanservjs den inte längre.

Öppna `http://<SERVER-IP>:8080/`.

## 4. Brandvägg

Ubuntu Server har `ufw` avstängt från början. Om du använder det:

```bash
ufw allow 631/tcp     # IPP/CUPS
ufw allow 5353/udp    # mDNS/Bonjour
ufw allow 8090/tcp    # AirSane
ufw allow 8080/tcp    # scanservjs
```

## 5. Klart

Gå vidare till [klienter.md](klienter.md).
