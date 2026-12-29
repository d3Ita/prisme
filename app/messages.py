"""Messages du serveur en anglais, pour l'application, la version web et le telephone.

Le code ecrit ses messages en francais. Une interface en anglais le dit dans l'en-tete X-Prisme-Langue de ses requetes,
et le serveur traduit alors les messages de sa reponse (traduire_reponse). Sans cet en-tete, rien ne change.
tests/test_messages.py verifie que chaque message du code a sa traduction ici."""
import re

# Champs des reponses de l'API qui contiennent des messages ; les autres (descriptions, noms) ne sont jamais touches
CHAMPS = {'erreur', 'erreurs', 'problemes', 'problemes_systeme', 'message', 'raison', 'appareil'}

EN = {
    # Acces et requetes
    'Accès refusé : reconnecte-toi depuis l\'adresse de Prisme.': 'Access refused: reconnect from Prisme\'s address.',
    'Adresse non autorisée.': 'Address not allowed.',
    'Appareil inconnu': 'Unknown device',
    'Cette demande a expiré.': 'This request has expired.',
    'Demande inconnue.': 'Unknown request.',
    'Disponible seulement dans la fenêtre de Prisme sur le PC.': 'Only available in the Prisme window on the PC.',
    'Disponible seulement dans la fenêtre de Prisme.': 'Only available in the Prisme window.',
    'Disponible seulement sur le PC.': 'Only available on the PC.',
    'Données invalides.': 'Invalid data.',
    'Introuvable': 'Not found',
    'Les requêtes doivent être en JSON.': 'Requests must be JSON.',
    'PC Windows': 'Windows PC',
    'Paramètres invalides.': 'Invalid parameters.',
    'Requête venant d\'un autre site refusée.': 'Request from another site refused.',
    'Trop de codes faux : réessaie dans quelques minutes.': 'Too many wrong codes: try again in a few minutes.',
    'Trop de demandes en attente : accepte-les ou attends deux minutes.': 'Too many pending requests: approve them or wait two minutes.',
    'Trop de demandes en attente dans la fenêtre de Prisme.': 'Too many pending requests in the Prisme window.',
    # Reglages
    'Adresse d\'Ollama invalide (exemple : http://127.0.0.1:11434).': 'Invalid Ollama address (example: http://127.0.0.1:11434).',
    'Choisis au moins le modèle de dessin, le modèle de texte et le VAE.': 'Choose at least the drawing model, the text model and the VAE.',
    'L\'arrêt automatique doit être entre 1 et 1440 minutes.': 'The automatic stop must be between 1 and 1440 minutes.',
    'La force d\'un LoRA doit être entre -2 et 2.': 'A LoRA strength must be between -2 and 2.',
    'Le CFG doit être entre 0 et 30.': 'CFG must be between 0 and 30.',
    'Le nombre d\'étapes doit être entre 1 et 150.': 'The number of steps must be between 1 and 150.',
    'Les modèles doivent être dans le dossier models.': 'Models must be in the models folder.',
    'Les réglages ont changé pendant que la fenêtre était ouverte (un modèle a été choisi ou supprimé) : rouvre les Réglages.':
        'The settings changed while this window was open (a model was chosen or deleted): open the Settings again.',
    'Mode d\'application des LoRA inconnu.': 'Unknown LoRA mode.',
    'Moteur d\'amélioration inconnu.': 'Unknown enhancement engine.',
    'Méthode d\'échantillonnage inconnue.': 'Unknown sampling method.',
    'Une valeur est invalide.': 'A value is invalid.',
    # Ce qui manque pour creer, dans le bandeau
    'Modèle de dessin': 'Drawing model', 'Modèle de texte': 'Text model', 'VAE': 'VAE', 'Vision': 'Vision',
    'Moteur d\'images non installé': 'Image engine not installed',
    'Prisme pour Mac nécessite une puce Apple (M1 ou plus récente)': 'Prisme for Mac needs an Apple chip (M1 or newer)',
    # Creation, comparaison, agrandissement
    'Attends la fin de l\'amélioration de la description.': 'Wait for the description enhancement to finish.',
    'Attends la fin du calcul en cours.': 'Wait for the current task to finish.',
    'Ce fichier n\'est pas une image PNG.': 'This file is not a PNG image.',
    'Ces modèles ne savent pas modifier une image : choisis un profil qui sait le faire (FLUX.2 klein ou Qwen-Image) dans la fenêtre des modèles.':
        'These models cannot edit an image: choose a profile that can (FLUX.2 klein or Qwen-Image) in the models window.',
    'Ces modèles ne savent pas partir d\'un personnage : choisis un profil qui sait le faire (FLUX.2 klein ou Qwen-Image) dans la fenêtre des modèles.':
        'These models cannot start from a character: choose a profile that can (FLUX.2 klein or Qwen-Image) in the models window.',
    'Choisis de 2 à 4 profils différents à comparer.': 'Choose 2 to 4 different profiles to compare.',
    'Image de départ introuvable.': 'Starting image not found.',
    'Image introuvable': 'Image not found', 'Image introuvable.': 'Image not found.',
    'Image d\'exemple indisponible.': 'Example image unavailable.',
    'Image réservée.': 'Reserved image.',
    'Impossible de mettre l\'image à la corbeille.': 'Cannot move the image to the trash.',
    'La comparaison crée sans personnage.': 'Comparisons are created without characters.',
    'La comparaison crée à partir d\'une description, sans image de départ.': 'Comparisons are created from a description, without a starting image.',
    'Les images de Prisme ne sont pas accessibles à Claude.': 'Prisme\'s images are not accessible to Claude.',
    'Les personnages de Prisme ne sont pas accessibles à Claude.': 'Prisme\'s characters are not accessible to Claude.',
    'Taille invalide : multiples de 16, entre 256 et 2048.': 'Invalid size: multiples of 16, between 256 and 2048.',
    'Télécharge d\'abord le modèle d\'agrandissement.': 'Download the upscaling model first.',
    'Télécharge d\'abord les modèles de chaque profil à comparer.': 'Download the models of each profile to compare first.',
    'Une génération est déjà en cours.': 'A creation is already running.',
    'Écris d\'abord ce que tu veux obtenir.': 'Write what you want first.',
    # Arret d'un moteur : sens du code de sortie
    'accès mémoire invalide (plantage)': 'invalid memory access (crash)',
    'arrêt interne du moteur (abort)': 'the engine stopped itself (abort)',
    'arrêt interne du moteur : une vérification a échoué': 'the engine stopped itself: a check failed',
    'arrêté de force, ou erreur générale': 'forced stop, or general error',
    'arrêté par le système, peut-être faute de mémoire': 'stopped by the system, perhaps out of memory',
    'code inconnu': 'unknown code',
    'interrompu (Ctrl+C)': 'interrupted (Ctrl+C)',
    'mémoire corrompue (plantage)': 'corrupted memory (crash)',
    'pile dépassée (plantage)': 'stack overflow (crash)',
    'plus assez de mémoire': 'out of memory',
    'une DLL du moteur est introuvable': 'an engine DLL is missing',
    # Amelioration de la description
    'Choisis un modèle d\'amélioration dans les Réglages.': 'Choose an enhancement model in Settings.',
    'Le modèle n\'a rien renvoyé.': 'The model returned nothing.',
    'Le moteur de texte a mis trop longtemps à démarrer.': 'The text engine took too long to start.',
    'Le moteur de texte n\'est pas installé : installe-le dans les Réglages.': 'The text engine is not installed: install it in Settings.',
    'Ollama ne répond pas : lance Ollama ou vérifie son adresse dans les Réglages.':
        'Ollama is not responding: start Ollama or check its address in Settings.',
    'Écris d\'abord une description à améliorer.': 'Write a description to enhance first.',
    # Modeles, LoRA et telechargements
    'Accepte d\'abord la licence de ce profil.': 'Accept this profile\'s license first.',
    'Adresse invalide : il faut un lien https vers le fichier.': 'Invalid address: it must be an https link to the file.',
    'Attends la fin de la création ou du téléchargement en cours.': 'Wait for the current creation or download to finish.',
    'Attends la fin du calcul en cours avant de supprimer un modèle.': 'Wait for the current task to finish before deleting a model.',
    'Ce modèle est en cours de téléchargement : arrête d\'abord le téléchargement.': 'This model is being downloaded: stop the download first.',
    'Ce profil n\'a pas de licence à accepter : télécharge ses fichiers directement.':
        'This profile has no license to accept: download its files directly.',
    'Hugging Face ne donne pas l\'empreinte de ce fichier : téléchargement refusé.':
        'Hugging Face does not give this file\'s checksum: download refused.',
    'Hugging Face ne répond pas. Vérifie ta connexion, puis réessaie.': 'Hugging Face is not answering. Check your connection, then try again.',
    'La taille du fichier est inconnue : téléchargement refusé.': 'The file size is unknown: download refused.',
    'Le fichier reçu ne correspond pas au modèle attendu (empreinte différente). Réessaie.':
        'The file received does not match the expected model (different checksum). Try again.',
    'Le fichier téléchargé ne correspond pas à la version attendue (empreinte différente).':
        'The downloaded file does not match the expected version (different checksum).',
    'LoRA invalide.': 'Invalid LoRA.',
    'Modèle inconnu.': 'Unknown model.',
    'Modèle introuvable dans le dossier models.': 'Model not found in the models folder.',
    'Profil inconnu.': 'Unknown profile.',
    'Rôle inconnu : image, texte, edition, vae ou lora.': 'Unknown role: image, texte, edition, vae or lora.',
    'Rôle inconnu.': 'Unknown role.',
    'Seuls les fichiers .gguf et .safetensors peuvent être téléchargés.': 'Only .gguf and .safetensors files can be downloaded.',
    # Installation et mises a jour
    'Attends la fin de la création en cours.': 'Wait for the current creation to finish.',
    'Aucune mise à jour automatique disponible.': 'No automatic update available.',
    'Dossier invalide.': 'Invalid folder.',
    'GitHub ne répond pas. Vérifie ta connexion, puis réessaie.': 'GitHub is not answering. Check your connection, then try again.',
    'Installation déjà en cours.': 'Installation already running.',
    'Installe d\'abord Prisme avec un autre profil, puis choisis celui-ci dans la fenêtre des modèles.':
        'Install Prisme with another profile first, then choose this one in the models window.',
    'Installe d\'abord le moteur d\'images.': 'Install the image engine first.',
    'La mise à jour a échoué.': 'The update failed.',
    'La nouvelle version est incomplète.': 'The new version is incomplete.',
    'Le nouveau programme n\'a pas pu remplacer l\'ancien : un antivirus ou un autre programme l\'utilise peut-être.':
        'The new program could not replace the old one: an antivirus or another program may be using it.',
    'Mise à jour déjà en cours.': 'Update already running.',
    'Moteur inconnu.': 'Unknown engine.',
    'Prisme ne peut pas se remplacer à cet endroit : télécharge la nouvelle version à la main.':
        'Prisme cannot replace itself in this location: download the new version by hand.',
    'Prisme ne s\'est pas arrêté à temps pour être mis à jour.': 'Prisme did not stop in time to be updated.',
    'macOS fait tourner Prisme depuis une copie temporaire : quitte Prisme, glisse Prisme.app dans le dossier Applications, puis relance-le.':
        'macOS is running Prisme from a temporary copy: quit Prisme, drag Prisme.app into the Applications folder, then open it again.',
    # Personnages et planches
    'Choisis d\'abord un projet : ses images forment la planche.': 'Choose a project first: its images make up the strip.',
    'Donne un nom au personnage.': 'Give the character a name.',
    'Image de référence invalide : PNG ou JPEG, 20 Mo au plus.': 'Invalid reference image: PNG or JPEG, 20 MB at most.',
    'La planche est vide : range des images dans ce projet.': 'The strip is empty: put some images in this project.',
    'Personnage introuvable : il a peut-être été supprimé.': 'Character not found: it may have been deleted.',
    'Personnage introuvable.': 'Character not found.',
    'Personnages invalides.': 'Invalid characters.',
    'Planche invalide.': 'Invalid strip.',
    # Claude
    'Claude Code est introuvable (commande claude).': 'Claude Code was not found (claude command).',
    'Claude n\'est pas installé sur cet ordinateur.': 'Claude is not installed on this computer.',
}

# Messages qui contiennent des valeurs, dans l'ordre d'essai : les plus precis avant les plus courts. Chaque valeur est
# traduite a son tour (nom d'un role, sens d'un code de sortie) ; un nom de fichier ou une erreur du systeme reste tel quel
MODELES_EN = [
    ('Accepte d\'abord la licence de ce modèle ({} : pas d\'usage commercial).', 'Accept this model\'s license first ({}: no commercial use).'),
    ('Archive refusée : chemin interdit ({})', 'Archive refused: forbidden path ({})'),
    ('Bibliothèques système manquantes : {}', 'Missing system libraries: {}'),
    ('Choisis {} personnages au plus.', 'Choose at most {} characters.'),
    ('Claude Code a refusé la connexion : {}', 'Claude Code refused the connection: {}'),
    ('Détails : {}', 'Details: {}'),
    ('Erreur inattendue dans Prisme : {}', 'Unexpected error in Prisme: {}'),
    ('Il faut {} sigmas pour {} étapes, ou laisser le champ vide.', '{} sigmas are needed for {} steps, or leave the field empty.'),
    ('Image illisible : {}', 'Unreadable image: {}'),
    ('Image trop grande pour être agrandie (plus de {} pixels de côté).', 'Image too large to be enlarged (more than {} pixels on a side).'),
    ('Impossible d\'enregistrer {} dans ce dossier.', 'Cannot save {} in this folder.'),
    ('Impossible de copier Prisme dans {} : choisis un autre dossier.', 'Cannot copy Prisme to {}: choose another folder.'),
    ('Installation impossible : {}', 'Installation failed: {}'),
    ('La configuration de Claude est illisible, Prisme n\'y touche pas : {}', 'Claude\'s configuration cannot be read, Prisme leaves it alone: {}'),
    ('La configuration de Claude est inattendue, Prisme n\'y touche pas : {}', 'Claude\'s configuration is unexpected, Prisme leaves it alone: {}'),
    ('Le moteur de texte n\'a pas répondu : {}', 'The text engine did not respond: {}'),
    ('Le moteur de texte s\'est arrêté : {}', 'The text engine stopped: {}'),
    ('Le moteur sd-cli s\'est arrêté : {}.', 'The sd-cli engine stopped: {}.'),
    ('Le serveur de téléchargement ({}) ne répond pas (erreur {}). Réessaie dans quelques minutes.',
     'The download server ({}) is not responding (error {}). Try again in a few minutes.'),
    ('LoRA introuvable dans models/loras : {}', 'LoRA not found in models/loras: {}'),
    ('Mise à jour impossible : {}', 'Update failed: {}'),
    ('Modèle de langage introuvable : {}', 'Language model not found: {}'),
    ('Modèle introuvable dans le dossier models : {}. Vérifie les réglages.', 'Model not found in the models folder: {}. Check the settings.'),
    ('Modèle introuvable dans le dossier models : {}', 'Model not found in the models folder: {}'),
    ('Nom de LoRA invalide : {}', 'Invalid LoRA name: {}'),
    ('Ollama a refusé la demande : {}', 'Ollama refused the request: {}'),
    ('Pas assez de place sur le disque : il faut {} Go libres.', 'Not enough disk space: {} GB free needed.'),
    ('Pas assez de place sur le disque : il manque {} Go.', 'Not enough disk space: {} GB missing.'),
    ('Planche trop haute pour une seule image ({} px) : choisis les morceaux de 1280 px.',
     'The strip is too tall for a single image ({} px): choose 1280 px pieces.'),
    ('Téléchargement impossible depuis {} : vérifie la connexion Internet, puis réessaie.',
     'Cannot download from {}: check the internet connection, then try again.'),
    ('Téléchargement impossible : {}', 'Download failed: {}'),
    ('Téléchargement refusé par {} (erreur {}).', 'Download refused by {} (error {}).'),
    ('Un personnage s\'appelle déjà {}.', 'A character is already called {}.'),
    ('{} : aucun fichier choisi dans les Réglages', '{}: no file chosen in Settings'),
    ('{} : fichier introuvable ({})', '{}: file not found ({})'),
    ('{} est absent de l\'archive.', '{} is missing from the archive.'),
    ('{} est déjà dans le dossier des modèles.', '{} is already in the models folder.'),
    # Code de sortie : « code 3221226505 (0xC0000409 : arret interne...) », « code 1 (arrete de force...) »
    ('code {} ({} : {})', 'code {} ({}: {})'),
    ('code {} ({})', 'code {} ({})'),
]
MOTIFS = [(re.compile('(.*?)'.join(re.escape(morceau) for morceau in fr.split('{}'))), en) for fr, en in MODELES_EN]


def traduire(texte):
    """Le message en anglais, ligne par ligne ; ce qui n'est pas un message de Prisme (sortie d'un moteur) reste tel quel."""
    if '\n' in texte:
        return '\n'.join(traduire(ligne) for ligne in texte.split('\n'))
    if texte in EN:
        return EN[texte]
    for motif, anglais in MOTIFS:
        m = motif.fullmatch(texte)
        if m:
            return anglais.format(*(traduire_valeur(valeur) for valeur in m.groups()))
    return texte


def traduire_valeur(valeur):
    """Une valeur dans un message : un message elle-meme, ou une liste de noms separes par des virgules."""
    entiere = traduire(valeur)
    return entiere if entiere != valeur else ', '.join(EN.get(nom, nom) for nom in valeur.split(', '))


def traduire_reponse(corps, message=False):
    """Une reponse de l'API avec ses messages en anglais (CHAMPS) ; l'originale n'est pas modifiee."""
    if isinstance(corps, dict):
        return {cle: traduire_reponse(valeur, cle in CHAMPS) for cle, valeur in corps.items()}
    if isinstance(corps, (list, tuple)):
        return [traduire_reponse(valeur, message) for valeur in corps]
    return traduire(corps) if message and isinstance(corps, str) else corps
