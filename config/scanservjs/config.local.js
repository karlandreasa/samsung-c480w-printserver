/* scanservjs local config for Samsung C480W.
   The SANE xerox_mfp backend offers Flatbed/ADF/Auto, but the C480W has no
   document feeder. Choosing ADF hangs the scanner until the printer is power
   cycled, so only offer the flatbed.
   Install to: /usr/lib/scanservjs/config/config.local.js  (Debian/Ubuntu package)
               /app/config/config.local.js                 (container image) */
module.exports = {
  afterDevices(devices) {
    devices.filter(d => d.id.startsWith("xerox_mfp")).forEach(d => {
      const src = d.features["--source"];
      if (src) {
        src.options = ["Flatbed"];
        src.default = "Flatbed";
      }
    });
  }
};
