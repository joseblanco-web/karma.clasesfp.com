#!/usr/bin/env bash
# Preparación de Ubuntu 24.04 LTS para evaluar Karma FPGB.
set -Eeuo pipefail
umask 077
trap 'printf "Error en la línea %s. Instalación interrumpida.\n" "$LINENO" >&2' ERR
fail() { printf '%s\n' "$*" >&2; exit 1; }
[[ $EUID -ne 0 ]] || fail 'Ejecutar como usuario normal, sin sudo delante del script.'
source /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 ]] || fail 'Se requiere Ubuntu 24.04 LTS.'
repo=https://github.com/joseblanco-web/karma.clasesfp.com.git
branch=main
project="$HOME/karma-fpgb"
export NVM_DIR="$HOME/.nvm"
# No sobrescribir instalaciones existentes ni descargar sobre archivos locales.
[[ ! -e "$project" && ! -L "$project" ]] || fail "Ya existe $project. Conservarlo y revisar antes de continuar."
evidence=$(mktemp -d "$HOME/evidencias-reproducibilidad.XXXXXXXX")
printf 'Evidencias: %s\n' "$evidence"
dpkg-query -W > "$evidence/01_paquetes-iniciales.txt"
{ date -Is; cat /etc/os-release; uname -a; } > "$evidence/00_entorno.txt"
# Solo las operaciones del sistema requieren privilegios.
sudo -v
sudo apt-get update
sudo apt-get upgrade -y
sudo apt-get install -y git curl ca-certificates python3 python3.12-venv python3-pip python3-dev build-essential sqlite3 unzip
# NVM y Node se instalan en el espacio del usuario, no mediante APT.
if [[ ! -s "$NVM_DIR/nvm.sh" ]]; then
    installer=$(mktemp)
    trap 'rm -f -- "$installer"' EXIT
    curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.41.0/install.sh -o "$installer"
    PROFILE="$HOME/.bashrc" bash "$installer"
    rm -f -- "$installer"
    trap - EXIT
fi
set +u
source "$NVM_DIR/nvm.sh"
nvm install 22
nvm alias default 22
nvm use 22
set -u
# Garantizar que las nuevas sesiones interactivas carguen NVM.
if ! grep -Fq 'nvm.sh' "$HOME/.bashrc" 2>/dev/null; then
    printf '\nexport NVM_DIR="$HOME/.nvm"\n[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"\n' >> "$HOME/.bashrc"
fi
python3 -c 'import sys; assert sys.version_info[:2] == (3,12)'
node -e 'if (process.versions.node.split(".")[0] !== "22") process.exit(1)'
# Clonar sin credenciales interactivas.
GIT_TERMINAL_PROMPT=0 git clone --branch "$branch" --single-branch "$repo" "$project"
cd "$project"
[[ -f instalar.sh && -f arrancar.sh && -f backend/requirements.txt && -f frontend/package-lock.json ]] || fail 'El repositorio no contiene los archivos esperados.'
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip --version
# Registrar versiones y revisión realmente instaladas.
dpkg-query -W > "$evidence/02_paquetes-finales.txt"
{ git --version; python3 --version; python3 -m pip --version; node --version; npm --version; sqlite3 --version; git rev-parse HEAD; } | tee "$evidence/03_versiones.txt"
printf '\nRequisitos preparados. Para instalar la aplicación:\n  cd "%s"\n  source "$HOME/.nvm/nvm.sh"\n  nvm use 22\n  bash instalar.sh\n  bash arrancar.sh\n' "$project"
