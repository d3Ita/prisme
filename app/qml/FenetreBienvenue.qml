// Premier lancement : un bouton installe les moteurs et les modeles de la machine, et montre l'avancement.
// Sous Windows, Prisme.exe encore dans Telechargements s'y installe aussi dans son dossier, avec des raccourcis.
import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Dialogs
import QtQuick.Layouts

Panneau {
    id: fenetre
    height: Math.min(parent ? parent.height - 48 : 540, 540)
    titre: relance ? Theme.tx("Installation de Prisme", "Installing Prisme") : termine ? Theme.tx("Prisme est prêt", "Prisme is ready")
           : enCours ? Theme.tx("Installation en cours", "Installing") : Theme.tx("Bienvenue dans Prisme", "Welcome to Prisme")
    sousTitre: relance ? "" : termine ? Theme.tx("Tout est installé sur cet ordinateur. Décris une image et clique sur Créer.",
                                                 "Everything is installed on this computer. Describe an image and click Create.")
               : enCours ? Theme.tx("Tu peux fermer cette fenêtre : l'installation continue.", "You can close this window: the installation goes on.")
               : Theme.tx("Un clic, et Prisme installe tout ce qu'il faut pour créer des images sur cet ordinateur.",
                          "One click, and Prisme installs everything needed to create images on this computer.")

    property var infos: null
    // Profil montre avant le clic ("" : celui propose), dossier choisi, et copie de Prisme en train de se lancer
    property string profilChoisi: ""
    property string dossierChoisi: ""
    property bool raccourcis: true
    property bool relance: false
    property bool demande: false
    property string erreur: ""
    // Derniers releves (heure, octets recus), pour le temps restant
    property var releves: []
    readonly property bool enCours: !!infos && infos.en_cours
    readonly property bool termine: !!infos && infos.pret
    readonly property real part: infos && infos.total ? infos.fait / infos.total : 0
    // Le bandeau de Prisme ouvre cet ecran tant que rien n'est installe ; ensuite, la fenetre des modeles
    readonly property bool aMontrer: !!infos && (infos.premier || infos.lancee || infos.en_cours) && !infos.pret
    readonly property string dossier: dossierChoisi || (infos ? infos.dossier : "")
    readonly property real restant: infos ? Math.max(0, infos.total - infos.fait) : 0
    signal ouvrirModeles()
    signal changement()

    onOpened: lire()

    function lire(suite) {
        const choix = !enCours && profilChoisi ? "?profil=" + encodeURIComponent(profilChoisi) : ""
        Theme.api("/api/installation" + choix, undefined, function (i) {
            const avant = infos
            infos = i
            if (i.en_cours) releves = releves.concat([{ heure: Date.now(), fait: i.fait }]).slice(-20)
            else releves = []
            if (i.erreur) erreur = i.erreur
            if (avant && avant.en_cours && !i.en_cours) {
                changement()
                if (i.pret && !opened) Theme.note(Theme.tx("Prisme est prêt : décris une image.", "Prisme is ready: describe an image."))
            }
            if (suite) suite(i)
        }, function (message) { if (!relance && opened) erreur = message })
    }

    Timer {
        // Suivi meme fenetre fermee : le bandeau de Prisme montre l'avancement
        interval: 1000
        repeat: true
        running: fenetre.enCours && !fenetre.relance
        onTriggered: fenetre.lire()
    }

    function toutInstaller() {
        erreur = ""
        demande = true
        const corps = { raccourcis: infos.raccourcis && raccourcis }
        if (profilChoisi) corps.profil = profilChoisi
        if (infos.deplacable) corps.dossier = dossier
        Theme.api("/api/tout-installer", corps, function (r) {
            demande = false
            if (r.relance) {
                dossierChoisi = r.dossier
                relance = true
            } else {
                lire()
            }
        }, function (message) {
            demande = false
            erreur = message
        })
    }

    function nomMachine() {
        if (!infos || !infos.machine) return ""
        const m = infos.machine, go = o => Math.round(o / Math.pow(2, 30)) + Theme.tx(" Go", " GB")
        if (m.mac) return Theme.tx("Mac avec ", "Mac with ") + go(m.memoire) + Theme.tx(" de mémoire", " of memory")
        return [m.carte && m.carte.nom ? m.carte.nom + (m.video ? " (" + go(m.video) + ")" : "")
                                       : Theme.tx("Pas de carte graphique dédiée détectée", "No dedicated graphics card found"),
                m.memoire ? go(m.memoire) + Theme.tx(" de mémoire vive", " of RAM") : ""].filter(Boolean).join(", ")
    }

    function choixProfils() {
        if (!infos) return []
        const mac = !!infos.machine.mac
        return infos.profils.filter(p => p.categorie !== "option" && (p.cible.type === "tous" || (p.cible.type === "mac") === mac))
            .map(p => ({ valeur: p.id, texte: Theme.enLangue(p.nom) + " · " + Theme.taille(p.taille_totale)
                                              + (p.id === infos.conseille ? Theme.tx(" (conseillé)", " (recommended)") : "") }))
    }

    function vitesse() {
        if (releves.length < 4) return 0
        const premier = releves[0], dernier = releves[releves.length - 1]
        return dernier.heure > premier.heure ? Math.max(0, (dernier.fait - premier.fait) * 1000 / (dernier.heure - premier.heure)) : 0
    }

    function tempsRestant() {
        const v = vitesse()
        if (v < 50000 || restant === 0) return ""
        const minutes = Math.ceil(restant / v / 60)
        return minutes < 2 ? Theme.tx("moins de 2 minutes", "less than 2 minutes")
             : minutes < 90 ? Theme.tx("environ " + minutes + " minutes", "about " + minutes + " minutes")
             : Theme.tx("environ " + Math.round(minutes / 60) + " heures", "about " + Math.round(minutes / 60) + " hours")
    }

    function nomEtape(e) {
        if (e.genre === "moteur") return e.id === "image" ? Theme.tx("Moteur d'images", "Image engine") : Theme.tx("Moteur de texte (Améliorer)", "Text engine (Improve)")
        return e.nom
    }

    function etatEtape(e) {
        if (e.fini) return "✓"
        if (e.erreur) return Theme.tx("Erreur", "Error")
        if (e.phase === "extraction") return Theme.tx("Installation…", "Installing…")
        if (e.phase === "verification") return Theme.tx("Vérification…", "Checking…")
        if (e.phase === "telechargement") return Math.floor(e.fait / Math.max(1, e.taille) * 100) + " %"
        return Theme.taille(e.taille)
    }

    FolderDialog {
        id: choixDossier
        title: Theme.tx("Dossier où installer Prisme", "Folder to install Prisme in")
        onAccepted: if (typeof fichiers !== "undefined") fenetre.dossierChoisi = fichiers.cheminLocal(selectedFolder.toString())
    }

    Text {
        visible: !fenetre.infos && !fenetre.erreur
        text: Theme.tx("Lecture de ton ordinateur…", "Reading your computer…")
        color: Theme.texte2
        font.pixelSize: 13
    }

    Text {
        visible: fenetre.relance
        text: Theme.tx("Prisme s'installe dans ", "Prisme is being installed in ") + fenetre.dossierChoisi
              + Theme.tx(". Cette fenêtre se ferme, puis Prisme se rouvre et continue tout seul.", ". This window closes, then Prisme reopens and carries on by itself.")
        color: Theme.texte
        font.pixelSize: 14
        wrapMode: Text.WordWrap
        Layout.fillWidth: true
    }

    // --- Avant le clic : la machine, ce qui sera telecharge et ou
    Section {
        visible: !!fenetre.infos && !fenetre.enCours && !fenetre.termine && !fenetre.relance
        titre: Theme.tx("Ton ordinateur", "Your computer")
        description: fenetre.nomMachine()
        Ligne {
            visible: !!fenetre.infos && (fenetre.infos.profil !== "" || fenetre.profilChoisi !== "")
            nom: Theme.tx("Modèles", "Models")
            aide: Theme.tx("Choisis pour ta machine ; tu pourras en changer", "Picked for your machine; you can change them later")
            ListeDeroulante {
                objectName: "bienvenue-profil"
                model: fenetre.choixProfils()
                valeur: fenetre.profilChoisi || (fenetre.infos ? fenetre.infos.profil : "")
                onActivated: {
                    fenetre.profilChoisi = currentValue
                    fenetre.lire()
                }
            }
        }
        Text {
            readonly property bool juste: !!fenetre.infos && fenetre.infos.libre < fenetre.restant * 1.15 + 1e9 && !fenetre.infos.deplacable
            text: !fenetre.infos ? "" : fenetre.restant === 0 ? Theme.tx("Tout est déjà téléchargé.", "Everything is already downloaded.")
                  : Theme.tx("À télécharger : ", "To download: ") + Theme.taille(fenetre.restant)
                    + (fenetre.infos.fait > 0 ? Theme.tx(" (le reste est déjà là)", " (the rest is already here)") : "")
                    // Place du disque actuel : celle d'un autre dossier choisi est verifiee au clic
                    + (fenetre.dossierChoisi ? "" : " · " + Theme.taille(fenetre.infos.libre) + Theme.tx(" libres sur le disque", " free on the disk"))
            color: juste ? Theme.danger : Theme.texte2
            font.pixelSize: 13
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
        }
    }

    Section {
        visible: !!fenetre.infos && fenetre.infos.raccourcis && !fenetre.enCours && !fenetre.termine && !fenetre.relance
        titre: Theme.tx("Sur ce PC", "On this PC")
        Ligne {
            nom: Theme.tx("Dossier de Prisme", "Prisme folder")
            aide: fenetre.dossier + (fenetre.infos && fenetre.infos.deplacable
                  ? Theme.tx("\nLe programme, les modèles et tes images y seront rangés", "\nThe program, the models and your images will be kept there") : "")
            BoutonPrincipal {
                visible: !!fenetre.infos && fenetre.infos.deplacable
                secondaire: true
                text: Theme.tx("Changer…", "Change…")
                onClicked: choixDossier.open()
            }
        }
        Ligne {
            nom: Theme.tx("Raccourcis", "Shortcuts")
            aide: Theme.tx("Ajoute Prisme au menu Démarrer et au Bureau", "Adds Prisme to the Start menu and the desktop")
            Interrupteur { checked: fenetre.raccourcis; onToggled: fenetre.raccourcis = checked }
        }
    }

    // --- Pendant : une seule barre, et le detail
    ColumnLayout {
        visible: fenetre.enCours && !fenetre.relance
        Layout.fillWidth: true
        spacing: 10
        BarreProgression {
            Layout.fillWidth: true
            implicitHeight: 10
            part: fenetre.part
        }
        Text {
            text: !fenetre.infos ? "" : [Theme.taille(fenetre.infos.fait) + Theme.tx(" sur ", " of ") + Theme.taille(fenetre.infos.total),
                   fenetre.vitesse() > 50000 ? Theme.taille(fenetre.vitesse()) + "/s" : "", fenetre.tempsRestant()].filter(Boolean).join(" · ")
            color: Theme.texte2
            font.pixelSize: 13
        }
    }
    ColumnLayout {
        visible: (fenetre.enCours || fenetre.erreur !== "") && !fenetre.relance && !!fenetre.infos && !fenetre.termine
        Layout.fillWidth: true
        spacing: 8
        Repeater {
            model: fenetre.infos ? fenetre.infos.etapes : []
            delegate: RowLayout {
                id: etape
                required property var modelData
                Layout.fillWidth: true
                Text {
                    text: fenetre.nomEtape(etape.modelData)
                    color: Theme.texte
                    font.pixelSize: 13
                    elide: Text.ElideRight
                    Layout.fillWidth: true
                }
                Text {
                    text: fenetre.etatEtape(etape.modelData)
                    color: etape.modelData.fini ? Theme.succes : etape.modelData.erreur ? Theme.danger : Theme.texte2
                    font.pixelSize: 13
                }
            }
        }
    }

    Text {
        visible: fenetre.erreur !== "" && !fenetre.termine && !fenetre.relance
        text: fenetre.erreur
        color: Theme.danger
        font.pixelSize: 13
        wrapMode: Text.WordWrap
        Layout.fillWidth: true
    }
    // Ce que l'installation ne peut pas regler elle-meme (bibliotheques de Linux, Mac Intel)
    Text {
        visible: !!fenetre.infos && !fenetre.termine && text !== ""
        text: fenetre.infos ? fenetre.infos.problemes.filter(p => p.startsWith("Biblio") || p.startsWith("Prisme")).join("\n") : ""
        color: Theme.danger
        font.pixelSize: 13
        wrapMode: Text.WordWrap
        Layout.fillWidth: true
    }

    boutons: [
        BoutonPrincipal {
            visible: !fenetre.enCours && !fenetre.termine && !fenetre.relance
            secondaire: true
            text: Theme.tx("Choisir moi-même", "Choose myself")
            onClicked: { fenetre.close(); fenetre.ouvrirModeles() }
        },
        Item { Layout.fillWidth: true },
        BoutonPrincipal {
            visible: !fenetre.termine && !fenetre.relance
            secondaire: true
            text: fenetre.enCours ? Theme.tx("Fermer", "Close") : Theme.tx("Plus tard", "Later")
            onClicked: fenetre.close()
        },
        BoutonPrincipal {
            objectName: "bienvenue-installer"
            visible: !fenetre.enCours && !fenetre.relance && !!fenetre.infos
            enabled: !fenetre.demande
            text: fenetre.termine ? Theme.tx("Commencer", "Start") : fenetre.erreur ? Theme.tx("Réessayer", "Try again")
                  : Theme.tx("Tout installer", "Install everything")
            onClicked: fenetre.termine ? fenetre.close() : fenetre.toutInstaller()
        }
    ]
}
