for s in "$@"; do
  j=$(curl -s -m 30 -A "Mozilla/5.0" "https://api.polyhaven.com/files/$s")
  for pair in Diffuse:color nor_gl:normal Rough:rough; do k=${pair%%:*}; suf=${pair##*:}
    url=$(echo "$j" | python3 -c "import json,sys;print(json.load(sys.stdin)['$k']['1k']['jpg']['url'])")
    [ -f /tmp/phcache/${s}_$suf.jpg ] || curl -s -m 60 -A "Mozilla/5.0" -o /tmp/phcache/${s}_$suf.jpg "$url"
  done; echo "$s ok"
done
