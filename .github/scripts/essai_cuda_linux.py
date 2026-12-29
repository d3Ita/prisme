"""Installe le moteur d'images CUDA avec le programme Linux construit, et verifie qu'il demarre.
Les machines de GitHub n'ont pas de carte NVIDIA : la creation d'une image n'est pas essayee, mais les liens de l'archive,
le demarrage de sd-cli et ses bibliotheques le sont. Il faut la bibliotheque du pilote (libcuda.so.1)."""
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
# Bibliotheques absentes, et fonctions CUDA (cu...) que ce pilote n'aurait pas
for nom in ('sd-cli', 'libstable-diffusion.so', 'libggml-cuda.so'):
    fin = subprocess.run(['ldd', '-r', str(dossier / nom)], capture_output=True, text=True)
    lignes = (fin.stdout + fin.stderr).splitlines()
    print(nom, [l.strip() for l in lignes if 'cuda' in l or 'cublas' in l or 'gomp' in l])
    manquants = [l.strip() for l in lignes if 'not found' in l or 'undefined symbol: cu' in l]
    assert not manquants, (nom, manquants)
print('moteur CUDA installe', moteur['version'], '| sd-cli demarre')
