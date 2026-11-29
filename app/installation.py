"""Ou Prisme se range sous Windows : dossier des donnees, copie du programme a sa place et raccourcis.

Prisme.exe est un seul fichier. Lance depuis Telechargements, le Bureau ou un dossier temporaire, il ne doit pas y
semer ses dossiers (models, sd, images...) : ses donnees vont alors dans le dossier Prisme de l'utilisateur, comme
sur Mac. Dans un dossier a lui, ou s'il y a deja ses donnees, rien ne change : elles restent a cote du programme.
Ce module ne depend pas du serveur ; il sert aussi avant que le serveur ne connaisse son dossier."""
import ctypes
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

WINDOWS = sys.platform == 'win32'
PROGRAMME = 'Prisme.exe'
# Dossiers connus de Windows, que l'utilisateur (ou OneDrive) peut avoir deplaces
TELECHARGEMENTS = '{374DE290-123F-4565-9164-39C4925E467B}'
BUREAU = '{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}'
MENU_DEMARRER = '{A77F5D77-2E2B-44C3-A6A2-ABA601054A51}'
MODELES = ('.gguf', '.safetensors')


def dossier_connu(identifiant):
    """Chemin d'un dossier connu de Windows, ou None."""
    if not WINDOWS:
        return None
    chemin = ctypes.c_void_p()
    guid = (ctypes.c_ubyte * 16).from_buffer_copy(uuid.UUID(identifiant).bytes_le)
    try:
        if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(chemin)) == 0 and chemin.value:
            return Path(ctypes.wstring_at(chemin.value))
    except (AttributeError, OSError):
        pass
    finally:
        # La memoire du chemin appartient a Windows
        ctypes.windll.ole32.CoTaskMemFree(chemin)
    return None


def dossiers_de_passage():
    """La ou un programme telecharge se trouve avant d'avoir une place : pas d'endroit pour 10 Go de donnees."""
    maison = Path.home()
    return {d.resolve() for d in (dossier_connu(TELECHARGEMENTS), dossier_connu(BUREAU), maison / 'Downloads',
                                  maison / 'Desktop', maison) if d}


def a_des_donnees(dossier):
    """Un Prisme s'est deja servi de ce dossier, ou l'utilisateur y a prepare ses modeles."""
    if any((dossier / f).is_file() for f in ('app/reglages.json', 'app/code-acces.txt', 'sd/sd-cli.exe')):
        return True
    try:
        return any(f.suffix.lower() in MODELES for f in (dossier / 'models').iterdir())
    except OSError:
        return False


def inscriptible(dossier):
    """os.access se trompe sous Windows (Program Files) : seul un essai repond."""
    try:
        with tempfile.TemporaryFile(dir=dossier):
            return True
    except OSError:
        return False


def fichier_pointeur():
    """Note le dossier choisi a l'installation, pour qu'un Prisme.exe retelecharge retrouve les donnees."""
    return Path(os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData' / 'Local') / 'Prisme' / 'dossier.txt'


def dossier_installe():
    try:
        dossier = Path(fichier_pointeur().read_text(encoding='utf-8').strip())
    except (OSError, ValueError):
        return None
    return dossier if dossier.is_absolute() and dossier.is_dir() else None


def noter_dossier(dossier):
    fichier = fichier_pointeur()
    fichier.parent.mkdir(parents=True, exist_ok=True)
    fichier.write_text(str(dossier), encoding='utf-8')


def de_passage(programme):
    """Vrai si le programme est dans Telechargements, sur le Bureau ou dans un dossier temporaire (zip ouvert)."""
    dossier = Path(programme).resolve().parent
    temporaire = Path(tempfile.gettempdir()).resolve()
    return dossier in dossiers_de_passage() or dossier.is_relative_to(temporaire)


def dossier_conseille():
    return dossier_installe() or Path.home() / 'Prisme'


def dossier_des_donnees(programme):
    """Dossier des donnees de Prisme.exe : a cote de lui, sauf s'il n'est que de passage ou ne peut pas y ecrire."""
    dossier = Path(programme).resolve().parent
    if a_des_donnees(dossier) or (not de_passage(programme) and inscriptible(dossier)):
        return dossier
    return dossier_conseille()


def dossier_choisi(dossier):
    """Le dossier ou installer d'apres le choix de l'utilisateur : un sous-dossier Prisme s'il contient deja autre chose
    (un disque, Documents...), pour ne rien melanger."""
    dossier = Path(dossier)
    if not dossier.is_absolute():
        raise ValueError('Dossier invalide.')
    try:
        occupe = dossier.is_dir() and any(dossier.iterdir()) and not a_des_donnees(dossier)
    except OSError:
        occupe = True
    if dossier == Path(dossier.anchor) or (occupe and dossier.name.lower() != 'prisme'):
        dossier = dossier / 'Prisme'
    return dossier


def copier_programme(programme, dossier):
    """Copie Prisme.exe a sa place. La copie est complete avant de prendre son nom."""
    programme, cible = Path(programme).resolve(), Path(dossier) / PROGRAMME
    try:
        cible.parent.mkdir(parents=True, exist_ok=True)
        if cible.exists() and cible.samefile(programme):
            return cible
        provisoire = cible.with_name('.prisme-installation.exe')
        shutil.copy2(programme, provisoire)
        os.replace(provisoire, cible)
    except OSError as e:
        raise RuntimeError(f'Impossible de copier Prisme dans {dossier} : choisis un autre dossier.') from e
    return cible


def creer_raccourcis(programme, dossiers=None):
    """Raccourcis « Prisme » dans le menu Demarrer et sur le Bureau. Renvoie ceux qui ont pu etre crees : il en manque un
    si un antivirus s'y oppose, sans que cela gene l'installation."""
    if dossiers is None:
        dossiers = [dossier_connu(MENU_DEMARRER), dossier_connu(BUREAU)]
    faits = []
    for dossier in filter(None, dossiers):
        raccourci = Path(dossier) / 'Prisme.lnk'
        # Les chemins passent par l'environnement : aucun caractere n'y est interprete
        script = ('$r = (New-Object -ComObject WScript.Shell).CreateShortcut($env:PRISME_RACCOURCI); '
                  '$r.TargetPath = $env:PRISME_CIBLE; $r.WorkingDirectory = $env:PRISME_DOSSIER; $r.Save()')
        try:
            subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', script], check=True, timeout=60,
                           capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW,
                           env={**os.environ, 'PRISME_RACCOURCI': str(raccourci), 'PRISME_CIBLE': str(programme),
                                'PRISME_DOSSIER': str(Path(programme).parent)})
            if raccourci.is_file():
                faits.append(raccourci)
        except (OSError, subprocess.SubprocessError):
            pass
    return faits


def attendre_processus(pid, secondes=60):
    """Attend la fin d'un autre Prisme (celui qui vient de s'installer ailleurs), qui tient encore le port."""
    if not WINDOWS:
        return
    noyau = ctypes.WinDLL('kernel32')
    noyau.OpenProcess.restype = ctypes.c_void_p
    poignee = noyau.OpenProcess(0x00100000, False, int(pid))  # SYNCHRONIZE
    if poignee:
        noyau.WaitForSingleObject(ctypes.c_void_p(poignee), int(secondes * 1000))
        noyau.CloseHandle(ctypes.c_void_p(poignee))
