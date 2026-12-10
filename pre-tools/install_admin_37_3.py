#!/usr/bin/env python3
"""Aplica los archivos de patch/files tras contrastar sus huellas SHA-256 con patch/manifest.json. Guarda los originales en backups/."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, shutil, sys

ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / 'patch' / 'files'
MANIFEST = ROOT / 'patch' / 'manifest.json'

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def main() -> None:
    if not MANIFEST.is_file():
        raise SystemExit('No trobe patch/manifest.json. Extrau tot el ZIP en ~/karma-fpgb.')
    items = json.loads(MANIFEST.read_text(encoding='utf-8'))['files']
    updates = []
    conflicts = []
    for item in items:
        rel = item['path']
        target = ROOT / rel
        source = PATCH / rel
        if not source.is_file() or digest(source.read_bytes()) != item['after']:
            raise SystemExit('Paquet incomplet o modificat: ' + rel)
        found = digest(target.read_bytes()) if target.is_file() else None
        if found == item['after']:
            continue
        if found != item['before']:
            conflicts.append(rel)
        else:
            updates.append((target, source, rel))
    if conflicts:
        print('PAS 37.3 — NO S’HA MODIFICAT RES. Els fitxers actuals diferixen dels que hem auditat:')
        for rel in conflicts: print(' -', rel)
        print('Puja estos fitxers abans de forçar canvis; no esborres personalitzacions.')
        raise SystemExit(1)
    if not updates:
        print('PAS 37.3 — Ja està instal·lat. Cap canvi.')
        return
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    backup = ROOT / 'backups' / ('pas37_3_' + stamp)
    applied = []
    try:
        for target, source, rel in updates:
            if target.is_file():
                destination = backup / rel
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, destination)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
            applied.append((target, rel))
    except Exception:
        for target, rel in reversed(applied):
            old = backup / rel
            if old.exists(): shutil.copy2(old, target)
            else: target.unlink(missing_ok=True)
        raise
    print('PAS 37.3 — Fitxers instal·lats:', len(applied))
    print('Còpia dels fitxers anteriors:', backup)
    print('Cal reiniciar FastAPI, exportar OpenAPI i compilar React.')
    print('No tornes a executar instal·ladors antics de configuració o catàlegs.')

if __name__ == '__main__': main()
