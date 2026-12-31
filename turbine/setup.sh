#!/bin/bash
# setup.sh WORKDIR : copy the example into a work folder and fetch the free parts (three.js, CC0 sky and textures)
set -e; H="$(cd "$(dirname "$0")" && pwd)"; W=${1:?work folder}; mkdir -p "$W"; cp -r "$H/." "$W/"; cd "$W"; chmod -R u+w .; mkdir -p view kg ovf w/lib w/hdr w/ovd w/fonts
P="$H/../../profile"; cp "$P/font.ttf" w/fonts/asal.ttf; cp "$P/logo.png" w/ovd/me.png; python3 - "$P/profile.json" <<'Q'
import json,sys;p=json.load(open(sys.argv[1]));json.dump({"name":p["name"],"user":p["user"],"photo":"ovd/me.png"},open("w/ovd/me.json","w"),ensure_ascii=False)
Q
[ -f w/lib/three.module.js ] || { t=$(mktemp -d); (cd $t; npm pack --silent three@0.170.0 >/dev/null; tar xzf three-0.170.0.tgz); cp $t/package/build/three.module.js w/lib/; cp -r $t/package/examples/jsm w/lib/; }
python3 -I ph.py t:aerial_grass_rock t:forrest_ground_01 t:gravel_ground_01 t:rock_face_03 h:kloofendal_48d_partly_cloudy_puresky@4k h:studio_small_09
mv -f w/ph/studio_small_09.hdr w/hdr/ 2>/dev/null || true
echo "ready. start: python3 -m http.server 8123 --bind 127.0.0.1 --directory w &   then: NODE_PATH=\$(npm root -g) node check.js"
