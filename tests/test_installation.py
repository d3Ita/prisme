"""Tests de l'installation en un clic et du rangement de Prisme.exe sous Windows.

Lancement : py -3 -m unittest tests.test_installation -v
"""

import os
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

DOSSIER = tempfile.TemporaryDirectory(prefix='prisme_tests_installation_', ignore_cleanup_errors=True)
if 'serveur' not in sys.modules:
    os.environ['PRISME_RACINE'] = DOSSIER.name
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'app'))

import installation  # noqa: E402
import serveur  # noqa: E402


def tearDownModule():
    DOSSIER.cleanup()


class RangementTest(unittest.TestCase):
    """Dossier des donnees de Prisme.exe, selon l'endroit ou il se trouve."""

    def setUp(self):
        dossier = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(dossier.cleanup)
        self.racine = Path(dossier.name).resolve()
        self.maison = self.racine / 'maison'
        self.telechargements = self.maison / 'Downloads'
        self.telechargements.mkdir(parents=True)
        for patch in (mock.patch.object(installation.Path, 'home', return_value=self.maison),
                      mock.patch.object(installation, 'dossier_connu', return_value=None),
                      # Les dossiers de ces tests sont eux-memes dans le dossier temporaire
                      mock.patch.object(installation, 'de_passage', self.de_passage),
                      mock.patch.dict(os.environ, {'LOCALAPPDATA': str(self.racine / 'local')})):
            patch.start()
            self.addCleanup(patch.stop)

    def de_passage(self, programme):
        dossier = Path(programme).resolve().parent
        return dossier in installation.dossiers_de_passage() or dossier.is_relative_to(self.racine / 'temp')

    def donnees(self, programme):
        with mock.patch.object(installation, 'inscriptible', return_value=True):
            return installation.dossier_des_donnees(programme)

    def test_telechargements_ne_recoit_pas_les_donnees(self):
        self.assertEqual(self.donnees(self.telechargements / 'Prisme.exe'), self.maison / 'Prisme')
        self.assertEqual(self.donnees(self.racine / 'temp' / 'zip' / 'Prisme.exe'), self.maison / 'Prisme')

    def test_un_dossier_a_lui_reste_portable(self):
        dossier = self.racine / 'Jeux' / 'Prisme'
        dossier.mkdir(parents=True)
        self.assertEqual(self.donnees(dossier / 'Prisme.exe'), dossier)

    def test_les_donnees_existantes_ne_bougent_jamais(self):
        for nom in ('app/reglages.json', 'app/code-acces.txt', 'sd/sd-cli.exe', 'models/perso.gguf'):
            with self.subTest(nom):
                dossier = self.maison / nom.replace('/', '-') / 'Downloads'
                fichier = dossier / nom
                fichier.parent.mkdir(parents=True)
                fichier.write_bytes(b'x')
                with mock.patch.object(installation, 'dossiers_de_passage', return_value={dossier}):
                    self.assertEqual(self.donnees(dossier / 'Prisme.exe'), dossier)

    def test_dossier_sans_droit_d_ecriture(self):
        dossier = self.racine / 'Program Files'
        dossier.mkdir()
        with mock.patch.object(installation, 'inscriptible', return_value=False):
            self.assertEqual(installation.dossier_des_donnees(dossier / 'Prisme.exe'), self.maison / 'Prisme')

    def test_un_programme_retelecharge_retrouve_le_dossier_choisi(self):
        ailleurs = self.racine / 'D' / 'Prisme'
        ailleurs.mkdir(parents=True)
        installation.noter_dossier(ailleurs)
        self.assertEqual(self.donnees(self.telechargements / 'Prisme.exe'), ailleurs)
        # Le dossier a disparu : retour au dossier conseille
        ailleurs.rmdir()
        self.assertEqual(self.donnees(self.telechargements / 'Prisme.exe'), self.maison / 'Prisme')

    def test_dossier_choisi_sans_melange(self):
        plein = self.racine / 'Documents'
        plein.mkdir()
        (plein / 'lettre.txt').write_text('x')
        self.assertEqual(installation.dossier_choisi(plein), plein / 'Prisme')
        self.assertEqual(installation.dossier_choisi(Path(self.racine.anchor)), Path(self.racine.anchor) / 'Prisme')
        vide = self.racine / 'vide'
        vide.mkdir()
        self.assertEqual(installation.dossier_choisi(vide), vide)
        with self.assertRaises(ValueError):
            installation.dossier_choisi('relatif')

    def test_copie_du_programme(self):
        programme = self.telechargements / 'Prisme (1).exe'
        programme.write_bytes(b'nouveau')
        cible = self.maison / 'Prisme'
        cible.mkdir()
        (cible / 'Prisme.exe').write_bytes(b'ancien')
        self.assertEqual(installation.copier_programme(programme, cible).read_bytes(), b'nouveau')
        self.assertEqual([f.name for f in cible.iterdir()], ['Prisme.exe'])
        # L'original reste : l'utilisateur le supprime s'il le veut
        self.assertTrue(programme.exists())

    @unittest.skipUnless(sys.platform == 'win32', 'Windows seulement')
    def test_raccourcis(self):
        programme = self.racine / "L'été & co" / 'Prisme.exe'
        programme.parent.mkdir()
        programme.write_bytes(b'x')
        bureau = self.racine / 'Bureau'
        bureau.mkdir()
        self.assertEqual(installation.creer_raccourcis(programme, [bureau]), [bureau / 'Prisme.lnk'])
        # Un dossier impossible n'arrete pas l'installation
        self.assertEqual(installation.creer_raccourcis(programme, [self.racine / 'absent' / 'absent']), [])


class ToutInstallerTest(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(dossier.cleanup)
        self.racine = Path(dossier.name)
        self.modeles = self.racine / 'models'
        self.modeles.mkdir()
        (self.racine / 'app').mkdir()
        self.demandes, self.moteurs = [], []
        for patch in (mock.patch.object(serveur, 'RACINE', self.racine), mock.patch.object(serveur, 'MODELES', self.modeles),
                      mock.patch.object(serveur, 'SD_CLI', self.racine / 'sd' / serveur.SD_CLI.name),
                      mock.patch.object(serveur, 'DONNEES', self.racine / 'app'),
                      mock.patch.object(serveur, 'FICHIER_REGLAGES', self.racine / 'app' / 'reglages.json'),
                      mock.patch.object(serveur, 'installations', {}), mock.patch.object(serveur, 'telechargements_modeles', {}),
                      mock.patch.object(serveur, 'tout_installer', {'profil': None, 'fil': None}),
                      mock.patch.object(serveur, 'etat', {'occupe': False}),
                      mock.patch.object(serveur, 'paquets_manquants', return_value=[]),
                      mock.patch.object(serveur.platform, 'machine', return_value='arm64'),
                      mock.patch.object(serveur, 'profil_conseille', return_value='gpu-8go'),
                      mock.patch.object(serveur, 'demander_modele', self.demandes.append),
                      mock.patch.object(serveur, 'installer_moteur', self.installer),
                      mock.patch.object(serveur.shutil, 'disk_usage', return_value=mock.Mock(free=100 * 10**9))):
            patch.start()
            self.addCleanup(patch.stop)

    def installer(self, nom):
        self.moteurs.append(nom)
        fichier = self.racine / serveur.MOTEURS[nom]['dossier'] / serveur.MOTEURS[nom]['executable']
        fichier.parent.mkdir(parents=True, exist_ok=True)
        fichier.write_bytes(b'x')
        serveur.installations[nom]['phase'] = 'termine'

    def finir(self):
        fil = serveur.tout_installer['fil']
        fil.join(10)
        self.assertFalse(fil.is_alive())

    def installer_les_modeles(self, ident='gpu-8go'):
        for i in serveur.trouver_profil(ident)['modeles']:
            m = serveur.MODELES_PAR_ID[i]
            (self.modeles / m['fichier']).write_bytes(b'x')
            serveur.utiliser_modele(m)

    def test_un_clic_installe_moteurs_et_modeles(self):
        avant = serveur.etat_installation()
        self.assertTrue(avant['premier'] and avant['a_installer'])
        self.assertFalse(avant['pret'] or avant['lancee'])
        self.assertEqual((avant['profil'], avant['fait']), ('gpu-8go', 0))
        serveur.lancer_tout_installer('gpu-8go')
        self.finir()
        # Le moteur d'images d'abord : sous Windows, celui de texte reprend ses fichiers
        self.assertEqual(self.moteurs, ['image', 'texte'])
        self.assertEqual(self.demandes, serveur.trouver_profil('gpu-8go')['modeles'])
        self.installer_les_modeles()
        apres = serveur.etat_installation()
        self.assertTrue(apres['pret'] and apres['lancee'])
        self.assertFalse(apres['a_installer'] or apres['en_cours'])
        self.assertEqual(apres['fait'], apres['total'])

    def test_une_configuration_personnelle_est_gardee(self):
        for nom, role in (('a.gguf', 'image'), ('b.gguf', 'texte'), ('c.safetensors', 'vae')):
            (self.modeles / nom).write_bytes(b'x')
            serveur.utiliser_fichier(nom, role)
        etat = serveur.etat_installation()
        self.assertEqual(etat['profil'], '')
        self.assertEqual({e['genre'] for e in etat['etapes']}, {'moteur'})
        serveur.lancer_tout_installer(etat['profil'])
        self.finir()
        self.assertEqual((self.demandes, self.moteurs), ([], ['image', 'texte']))
        self.assertEqual(serveur.lire_reglages()['modele_diffusion'], 'a.gguf')

    def test_avancement_avec_un_telechargement_interrompu(self):
        m = serveur.MODELES_PAR_ID[serveur.trouver_profil('gpu-8go')['modeles'][0]]
        (self.modeles / (m['fichier'] + '.partiel')).write_bytes(b'x' * 1000)
        self.assertEqual(serveur.etat_installation()['fait'], 1000)

    def test_place_insuffisante(self):
        with mock.patch.object(serveur.shutil, 'disk_usage', return_value=mock.Mock(free=10**9)):
            with self.assertRaisesRegex(ValueError, 'Pas assez de place'):
                serveur.lancer_tout_installer('gpu-8go')
        self.assertEqual((self.demandes, self.moteurs), ([], []))
        self.assertIsNone(serveur.tout_installer['profil'])

    def test_rien_a_telecharger_ne_demande_pas_de_place(self):
        self.installer_les_modeles()
        for nom in serveur.MOTEURS:
            serveur.installations[nom] = {}
            self.installer(nom)
        with mock.patch.object(serveur.shutil, 'disk_usage', return_value=mock.Mock(free=0)):
            self.assertEqual(serveur.place_manquante('gpu-8go', self.racine), 0)

    def test_licence_non_commerciale_et_profil_inconnu(self):
        with self.assertRaisesRegex(ValueError, 'licence'):
            serveur.lancer_tout_installer('qwen-12go')
        with self.assertRaisesRegex(ValueError, 'inconnu'):
            serveur.lancer_tout_installer('../autre')
        # L'ecran de bienvenue ne propose que les modeles sans licence a accepter
        self.assertNotIn('qwen-12go', [p['id'] for p in serveur.etat_installation()['profils']])

    def test_echec_du_moteur_d_images(self):
        def echouer(nom):
            serveur.installations[nom].update(phase='erreur', erreur='Serveur en panne ' + nom)
        with mock.patch.object(serveur, 'installer_moteur', echouer):
            serveur.lancer_tout_installer('gpu-8go')
            self.finir()
        etat = serveur.etat_installation()
        self.assertEqual(etat['erreur'], 'Serveur en panne image')
        self.assertFalse(etat['pret'])
        # Reessayer : l'erreur disparait
        serveur.lancer_tout_installer('gpu-8go')
        self.finir()
        self.assertIsNone(serveur.etat_installation()['erreur'])

    def test_l_echec_du_moteur_de_texte_ne_bloque_pas(self):
        self.installer_les_modeles()
        normal = self.installer

        def installer(nom):
            if nom == 'image':
                return normal(nom)
            serveur.installations[nom].update(phase='erreur', erreur='Panne')
        with mock.patch.object(serveur, 'installer_moteur', installer):
            serveur.lancer_tout_installer('')
            self.finir()
        etat = serveur.etat_installation()
        self.assertIsNone(etat['erreur'])
        self.assertTrue(etat['pret'])

    def test_deux_clics_ne_lancent_pas_deux_installations(self):
        pause = threading.Event()

        def installer(nom):
            pause.wait(10)
            self.installer(nom)
        with mock.patch.object(serveur, 'installer_moteur', installer):
            serveur.lancer_tout_installer('gpu-8go')
            fil = serveur.tout_installer['fil']
            time.sleep(0.1)
            self.assertTrue(serveur.etat_installation()['en_cours'])
            serveur.lancer_tout_installer('gpu-8go')
            self.assertIs(serveur.tout_installer['fil'], fil)
            pause.set()
            self.finir()
        self.assertEqual(self.moteurs, ['image', 'texte'])

    @unittest.skipUnless(sys.platform == 'win32', 'Windows seulement')
    def test_installation_dans_un_autre_dossier(self):
        programme = self.racine / 'Downloads' / 'Prisme.exe'
        programme.parent.mkdir()
        programme.write_bytes(b'exe')
        with mock.patch.object(serveur.sys, 'executable', str(programme)), \
                mock.patch.object(installation, 'noter_dossier') as noter, \
                mock.patch.object(installation, 'creer_raccourcis') as raccourcis, \
                mock.patch.object(serveur, 'telechargement_en_cours', return_value=False), \
                mock.patch.object(serveur.subprocess, 'Popen') as lancer, \
                mock.patch.object(serveur.threading, 'Timer') as arret:
            cible = serveur.installer_ailleurs(str(self.racine / 'Prisme'), 'gpu-8go', True)
        self.assertEqual((cible / 'Prisme.exe').read_bytes(), b'exe')
        noter.assert_called_once_with(cible)
        raccourcis.assert_called_once_with(cible / 'Prisme.exe')
        self.assertEqual(lancer.call_args.args[0], [str(cible / 'Prisme.exe'), '--apres', str(os.getpid()), '--tout-installer', 'gpu-8go'])
        arret.return_value.start.assert_called_once()

    def test_pas_d_installation_ailleurs_pendant_un_telechargement(self):
        with mock.patch.object(serveur, 'telechargement_en_cours', return_value=True):
            with self.assertRaisesRegex(ValueError, 'Attends'):
                serveur.installer_ailleurs(str(self.racine / 'Prisme'), 'gpu-8go', True)

    def test_options_de_la_ligne_de_commande(self):
        with mock.patch.object(serveur.sys, 'argv', ['Prisme.exe', '--apres', '12', '--tout-installer', '-']):
            self.assertEqual((serveur.option('--apres'), serveur.option('--tout-installer'), serveur.option('--autre')), ('12', '-', None))
        with mock.patch.object(serveur.sys, 'argv', ['Prisme.exe', '--apres']):
            self.assertIsNone(serveur.option('--apres'))


if __name__ == '__main__':
    unittest.main()
