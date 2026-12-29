"""Installe le moteur d'images CUDA avec le programme Linux construit, et verifie qu'il demarre.
Les machines de GitHub n'ont pas de carte NVIDIA : la creation d'une image n'est pas essayee, mais les liens de l'archive,
le demarrage de sd-cli et les bibliotheques du module CUDA le sont (seul libcuda.so.1, fourni par le pilote, peut manquer)."""
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ADRESSE = 'http://127.0.0.1:7861'
racine = Path(os.environ['PRISME_RACINE'])


def demander(chemin, corps=None):
    demande = urllib.request.Request(ADRESSE + chemin, data=None if corps is None else json.dumps(corps).encode(),
                                     headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(demande, timeout=10) as reponse:
        return json.load(reponse)


processus = subprocess.Popen([os.path.abspath(sys.argv[1]), '--sans-fenetre'], env={**os.environ, 'PRISME_ACCELERATION': 'cuda'})
try:
    for _ in range(60):
        try:
            moteur = demander('/api/etat')['moteurs']['image']
            break
        except OSError:
            time.sleep(1)
    else:
        raise SystemExit('Le programme ne repond pas')
    assert moteur['acceleration'] == 'CUDA' and not moteur['installe'], moteur
    demander('/api/installer-moteur', {'moteur': 'image'})
    for _ in range(600):
        moteur = demander('/api/etat')['moteurs']['image']
        if (moteur['installation'] or {}).get('phase') in ('termine', 'erreur'):
            break
        time.sleep(1)
    assert moteur['installe'] and moteur['installation']['phase'] == 'termine', moteur
    demander('/api/quitter', {})
    processus.wait(timeout=30)
finally:
    processus.kill()

dossier = racine / 'sd'
print('liens', sorted(f'{f.name} -> {os.readlink(f)}' for f in dossier.iterdir() if f.is_symlink()))
aide = subprocess.run([str(dossier / 'sd-cli'), '--help'], capture_output=True, text=True, timeout=60)
assert '--diffusion-model' in aide.stdout + aide.stderr, (aide.returncode, aide.stderr[-2000:])
bibliotheques = subprocess.run(['ldd', str(dossier / 'libggml-cuda.so')], capture_output=True, text=True, check=True).stdout
print(bibliotheques)
manquantes = {l.split()[0] for l in bibliotheques.splitlines() if 'not found' in l}
assert manquantes <= {'libcuda.so.1'}, manquantes
print('moteur CUDA installe', moteur['version'], '| sd-cli demarre')
