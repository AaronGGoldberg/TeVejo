#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export DEMO_OUT="$work/front/public" DJANGO_DEBUG=True DJANGO_MEDIA_ROOT="$work/images"
unset POSTGRES_DB POSTGRES_HOST DATABASE_URL
mkdir "$work/front" "$work/back"
tar -C src/frontend-angular --exclude=node_modules --exclude=dist --exclude=.angular --exclude=certs --exclude='.env*' -cf - . | tar -xf - -C "$work/front"
tar -C src/backend_django --exclude=.venv --exclude=media --exclude='*.sqlite3' --exclude='.env*' --exclude=__pycache__ -cf - . | tar -xf - -C "$work/back"
(
  cd "$work/back"
  python manage.py migrate --noinput
  python manage.py popular_banco
  python manage.py shell < "$root/pages/exportar.py"
)
cd "$work/front"
python "$root/pages/preparar.py"
cp "$root/pages/demo.js" "$root/pages/404.html" "$work/back/principal/bastidores.json" public/
if [[ -d "$root/src/frontend-angular/node_modules" ]]; then
  ln -s "$root/src/frontend-angular/node_modules" node_modules
else
  npm ci
fi
npm run build -- --configuration production --base-href /TeVejo/
mkdir -p "$root/out"
test ! -e "$root/out/TeVejo" || { echo 'Use uma pasta de saída nova'; exit 1; }
cp -R dist/frontend-angular/browser "$root/out/TeVejo"
touch "$root/out/TeVejo/.nojekyll"
