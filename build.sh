#!/bin/sh
set -e
FW=~/Documentos/cm9-ref/framework-res.apk
./prepare-resources
./aapt package -f -M AndroidManifest.xml -I "$FW" -F /tmp/hc-unsigned.apk -S res-final -x 10
./prepare-resources clean
rm -f HoneycombCM9.apk
jarsigner -keystore ~/theme.keystore -digestalg SHA1 -sigalg SHA1withRSA -signedjar HoneycombCM9.apk /tmp/hc-unsigned.apk appkey
echo "ok: HoneycombCM9.apk"
