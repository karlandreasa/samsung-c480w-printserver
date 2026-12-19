# Installation på Fedora (och RHEL, Alma, Rocky)

> **Status:** samma uppsättning som i [ubuntu.md](ubuntu.md), med paketnamn och tjänster anpassade för Fedora.
> Den är **inte** testad på riktig hårdvara. Rapportera gärna i en issue om något skiljer sig.

Alla kommandon körs som root (`sudo -i`). Byt ut `<SERVER-IP>` mot serverns adress.

## 1. Grundpaket

```bash
dnf install -y cups cups-filters ghostscript avahi nss-mdns \
               sane-backends sane-backends-drivers-scanners usbutils curl git
systemctl enable --now cups avahi-daemon
systemctl disable --now cups-browsed 2>/dev/null || true
```

Tid och papper:

```bash
timedatectl set-timezone Europe/Stockholm
localectl set-locale LANG=en_US.UTF-8 LC_PAPER=sv_SE.UTF-8 LC_TIME=sv_SE.UTF-8
echo a4 > /etc/papersize
```

## 2. Utskrift (CUPS + AirPrint)

Samma steg som i Ubuntu-guiden:

```bash
curl -L -o /root/Samsung_C48x_Series.ppd \
  https://raw.githubusercontent.com/OpenPrinting/foomatic-db/master/db/source/PPD/Samsung/PS/Samsung_C48x_Series.ppd

lpinfo -v | grep -i samsung
URI='usb://Samsung/C48x%20Series?serial=XXXXXXXXXXXXXXX&interface=1'

lpadmin -p Samsung_C480W -E -v "$URI" -P /root/Samsung_C48x_Series.ppd \
  -D "Samsung C480W" -L "Utskriftsserver" \
  -o printer-is-shared=true -o printer-error-policy=retry-job -o PageSize=A4
lpadmin -d Samsung_C480W

cupsctl --share-printers
sed -i '1i DefaultPaperSize A4' /etc/cups/cupsd.conf
grep -q '^BrowseLocalProtocols' /etc/cups/cupsd.conf || echo 'BrowseLocalProtocols dnssd' >> /etc/cups/cupsd.conf
cupsd -t && systemctl restart cups
```

Valfritt: `python3 -I scripts/reorder-ppd-a4-first.py /etc/cups/ppd/Samsung_C480W.ppd`.

Kontrollera på samma sätt som i [ubuntu.md, avsnitt 2.5](ubuntu.md#25-kontrollera).

## 3. Skanning

### 3.1 Användaren saned och USB-behörighet

Fedora ger normalt bara den inloggade användaren tillgång till skannern (`uaccess`). AirSane kör som en
systemtjänst och behöver därför egen behörighet:

```bash
getent passwd saned || useradd -r -s /sbin/nologin -d /var/empty saned
usermod -aG lp saned

cat > /etc/udev/rules.d/60-samsung-c480w-lp.rules <<'EOF'
# Give group lp (and so the saned user) access to the Samsung C480W scanner
SUBSYSTEM=="usb", ENV{DEVTYPE}=="usb_device", ATTR{idVendor}=="04e8", ATTR{idProduct}=="347e", MODE="0664", GROUP="lp"
EOF
udevadm control --reload
udevadm trigger --action=add --attr-match=idVendor=04e8 --attr-match=idProduct=347e

sudo -u saned scanimage -L    # ska visa xerox_mfp:libusb:…
```

Stäng av nätverksbackendarna på servern:

```bash
sed -i -E 's/^escl$/#escl/' /etc/sane.d/dll.conf
sed -i -E 's/^airscan$/#airscan/' /etc/sane.d/dll.d/airscan 2>/dev/null || true
```

### 3.2 AirSane

```bash
dnf install -y gcc-c++ cmake make sane-backends-devel libjpeg-turbo-devel \
               libpng-devel avahi-devel libusb1-devel
cd /usr/local/src
git clone --branch v0.4.16 https://github.com/SimulPiscator/AirSane.git
cd AirSane
git apply /path/till/repot/patches/airsane-no-adf.patch
mkdir build && cd build
cmake .. && make -j"$(nproc)"
make install
restorecon -Rv /usr/local/bin/airsaned /etc/airsane 2>/dev/null || true   # SELinux-etiketter

cp /path/till/repot/config/airsane/ignore.conf /etc/airsane/ignore.conf
cat /path/till/repot/config/airsane/airsane.env-additions >> /etc/default/airsane

systemctl daemon-reload
systemctl enable --now airsaned
curl -s http://localhost:8090/eSCL/ScannerCapabilities | grep -oE '<scan:(Platen|Adf)>'
```

Tjänstefilen installeras i `/lib/systemd/system`, vilket på Fedora är samma katalog som `/usr/lib/systemd/system`.

### 3.3 Webbgränssnitt

Det finns inget färdigt Fedora-paket för scanservjs. Två alternativ:

- **Det enklaste:** använd AirSanes inbyggda webbsida på `http://<SERVER-IP>:8090/`. Den har förhandsvisning och skanning.
- **scanservjs i container (Podman):** följ [scanservjs dokumentation](https://github.com/sbs20/scanservjs).
  Montera `config/scanservjs/config.local.js` som `/app/config/config.local.js` så att ADF döljs.
  Kör inte scanservjs direkt mot USB samtidigt som AirSane använder samma skanner.

## 4. Brandvägg (firewalld)

```bash
firewall-cmd --permanent --add-service=ipp --add-service=mdns
firewall-cmd --permanent --add-port=8090/tcp     # AirSane
firewall-cmd --permanent --add-port=8080/tcp     # scanservjs (om den används)
firewall-cmd --reload
```

## 5. Klart

Gå vidare till [klienter.md](klienter.md).
