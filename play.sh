#!/bin/sh
set -e
cd "$(dirname "$0")"
installer=https://astral.sh/uv/install.sh
uv_dir="$PWD/.local/uv"

if command -v uv >/dev/null 2>&1; then
    uv=uv
elif [ -x "$uv_dir/uv" ]; then
    uv="$uv_dir/uv"
else
    echo "Az uv letöltése ide: $uv_dir"
    if command -v curl >/dev/null 2>&1; then
        curl -LsSf "$installer" | env UV_UNMANAGED_INSTALL="$uv_dir" sh || :
    elif command -v wget >/dev/null 2>&1; then
        wget -qO- "$installer" | env UV_UNMANAGED_INSTALL="$uv_dir" sh || :
    else
        echo "Az uv letöltéséhez curl vagy wget szükséges." >&2
        exit 1
    fi
    uv="$uv_dir/uv"
    if [ ! -x "$uv" ]; then
        echo "Az uv telepítése nem sikerült." >&2
        exit 1
    fi
fi

if [ ! -d .venv ]; then
    echo "Első indítás: a Python és a csomagok letöltése, ez eltarthat egy percig."
fi
extras=
for sdk in "${STEAMWORKS_SDK:-}" "$HOME"/Downloads/steamworks_sdk_*.zip; do
    if [ -n "$sdk" ] && [ -e "$sdk" ]; then
        extras="--extra steam"
        break
    fi
done
exec "$uv" run --no-dev --locked $extras death-labyrinth "$@"
