"""Tests de app/messages.py : chaque message que le serveur peut montrer a sa version anglaise.

Le code est lu, pas execute : un nouveau message sans traduction fait echouer test_tous_les_messages_sont_traduits.
Lancement : py -3 -m unittest tests.test_messages -v
"""

import ast
import itertools
import re
import sys
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parent.parent / 'app'
sys.path.insert(0, str(APP))

import messages  # noqa: E402

FICHIERS = ('serveur.py', 'personnages.py', 'planches.py', 'agrandir.py', 'installation.py', 'fenetre_qt.py')
# Messages gardes dans une constante avant d'etre envoyes
CONSTANTES = {'DEPLACER_MAC', 'ECHEC_ATTENTE', 'ECHEC_REMPLACEMENT', 'CODES_MOTEUR'}
FONCTIONS = {'code_lisible', 'message_echec_moteur', 'resumer_appareil'}
# Jamais montres : attrapes par le code qui les lance, ou noms d'appareils identiques dans les deux langues
INTERNES = {'requete trop grande', 'iPhone', 'iPad', 'Android', 'Mac', 'Linux'}
VALEUR = '7'


def textes(noeud):
    """Tous les textes que peut donner cette expression ; une valeur calculee devient VALEUR. None si ce n'est pas un texte."""
    if isinstance(noeud, ast.Constant):
        return [noeud.value] if isinstance(noeud.value, str) else None
    if isinstance(noeud, ast.JoinedStr):
        return [''.join(v.value if isinstance(v, ast.Constant) else VALEUR for v in noeud.values)]
    if isinstance(noeud, ast.IfExp):
        return (textes(noeud.body) or []) + (textes(noeud.orelse) or []) or None
    if isinstance(noeud, ast.BoolOp):
        return [t for v in noeud.values for t in textes(v) or []] or None
    if isinstance(noeud, ast.BinOp) and isinstance(noeud.op, ast.Add):
        gauche, droite = textes(noeud.left), textes(noeud.right)
        if gauche or droite:
            return [a + b for a, b in itertools.product(gauche or [VALEUR], droite or [VALEUR])]
    return None


def messages_du_code(arbre):
    """(ligne, texte) de chaque message : champ « erreur » d'une reponse, exception, erreur renvoyee, constante."""
    def garder(noeud):
        for t in textes(noeud) or []:
            yield noeud.lineno, t

    for n in ast.walk(arbre):
        if isinstance(n, ast.Dict):
            for cle, valeur in zip(n.keys, n.values):
                if isinstance(cle, ast.Constant) and cle.value in messages.CHAMPS:
                    yield from garder(valeur)
        elif isinstance(n, ast.keyword) and n.arg in messages.CHAMPS:
            yield from garder(n.value)
        elif isinstance(n, ast.Call):
            nom = n.func.id if isinstance(n.func, ast.Name) else n.func.attr if isinstance(n.func, ast.Attribute) else ''
            sur = n.func.value.id if isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) else ''
            if nom.endswith('Error') or (nom == 'append' and sur in messages.CHAMPS):
                for a in n.args:
                    yield from garder(a)
        elif isinstance(n, ast.Return) and isinstance(n.value, ast.Tuple) and len(n.value.elts) == 2:
            yield from garder(n.value.elts[1])
        elif isinstance(n, ast.Assign) and any(isinstance(c, ast.Name) and c.id in CONSTANTES for c in n.targets):
            for v in n.value.values if isinstance(n.value, ast.Dict) else [n.value]:
                yield from garder(v)
        elif isinstance(n, ast.FunctionDef) and n.name in FONCTIONS:
            for r in ast.walk(n):
                if isinstance(r, ast.Return) and r.value is not None:
                    yield from garder(r.value)
                elif isinstance(r, ast.For) and isinstance(r.iter, ast.Tuple):
                    for paire in r.iter.elts:
                        yield from garder(paire.elts[-1])


class MessagesTest(unittest.TestCase):
    def test_tous_les_messages_sont_traduits(self):
        oublis, vus = [], 0
        for nom in FICHIERS:
            for ligne, texte in messages_du_code(ast.parse((APP / nom).read_text(encoding='utf-8'))):
                for morceau in texte.split('\n'):
                    # Un mot-cle technique ou une valeur seule n'est pas un message
                    if morceau in INTERNES or not re.search('[a-zà-ÿ]{2}', morceau) or re.fullmatch('[a-z_]+', morceau):
                        continue
                    vus += 1
                    if messages.traduire(morceau) == morceau and morceau not in messages.EN and not morceau.startswith('code '):
                        oublis.append(f'app/{nom}:{ligne} : {morceau}')
        self.assertEqual(sorted(set(oublis)), [], 'messages sans traduction dans app/messages.py')
        # Le releve lui-meme marche encore : il y a plus de cent messages dans le code
        self.assertGreater(vus, 130)

    def test_pas_de_francais_dans_les_traductions(self):
        for anglais in [*messages.EN.values(), *(en for _, en in messages.MODELES_EN)]:
            self.assertNotRegex(anglais, r'[À-ÿ«»]| (le|la|les|un|une|des|du|est|pas|dans|pour|sur|avec) ')
        for francais, anglais in messages.MODELES_EN:
            self.assertEqual(francais.count('{}'), anglais.count('{}'), francais)

    def test_valeurs_et_messages_dans_un_message(self):
        for francais, anglais in (
                ('Modèle de dessin : aucun fichier choisi dans les Réglages', 'Drawing model: no file chosen in Settings'),
                ('Modèle de texte : fichier introuvable (qwen/texte (1).gguf)', 'Text model: file not found (qwen/texte (1).gguf)'),
                ('Modèle introuvable dans le dossier models : a.gguf, Modèle de texte, VAE. Vérifie les réglages.',
                 'Model not found in the models folder: a.gguf, Text model, VAE. Check the settings.'),
                ('[E] out of memory\nLe moteur sd-cli s\'est arrêté : code 3221226505 (0xC0000409 : arrêt interne du moteur : une '
                 'vérification a échoué).\nDétails : journaux/moteur-1.log',
                 '[E] out of memory\nThe sd-cli engine stopped: code 3221226505 (0xC0000409: the engine stopped itself: a check '
                 'failed).\nDetails: journaux/moteur-1.log'),
                ('Le moteur sd-cli s\'est arrêté : code 1 (arrêté de force, ou erreur générale).',
                 'The sd-cli engine stopped: code 1 (forced stop, or general error).'),
                ('Le moteur sd-cli s\'est arrêté : code 5.', 'The sd-cli engine stopped: code 5.'),
                ('Un personnage s\'appelle déjà {Zoé}.', 'A character is already called {Zoé}.')):
            self.assertEqual(messages.traduire(francais), anglais)
        self.assertEqual(messages.traduire('[INFO] loading model'), '[INFO] loading model')

    def test_reponse_seuls_les_messages_sont_traduits(self):
        reponse = {'erreur': None, 'prompt': 'Image introuvable.', 'problemes': ['Moteur d\'images non installé'],
                   'maj_echec': {'message': 'La mise à jour a échoué.', 'url': 'x'},
                   'modeles': [{'nom': 'VAE', 'telechargement': {'erreur': 'Modèle inconnu.', 'fait': 3}}]}
        copie = repr(reponse)
        self.assertEqual(messages.traduire_reponse(reponse), {
            'erreur': None, 'prompt': 'Image introuvable.', 'problemes': ['Image engine not installed'],
            'maj_echec': {'message': 'The update failed.', 'url': 'x'},
            'modeles': [{'nom': 'VAE', 'telechargement': {'erreur': 'Unknown model.', 'fait': 3}}]})
        self.assertEqual(repr(reponse), copie)


if __name__ == '__main__':
    unittest.main()
