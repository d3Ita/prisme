// Ce que partagent tous les ecrans de Prisme 2 : couleurs (celles de la version web), langue et appels a l'API locale
pragma Singleton
import QtQuick

QtObject {
    // Adresse du serveur de Prisme, donnee par la fenetre principale
    property string adresse: ""
    property bool enLigne: true
    // "auto" (celle du systeme), "clair" ou "sombre"
    property string apparence: "auto"
    readonly property bool sombre: apparence === "sombre" || (apparence === "auto" && Qt.styleHints.colorScheme === Qt.ColorScheme.Dark)
    // "fr", "en" ou "auto" (langue du systeme), choisie dans les Reglages
    property string langue: "auto"
    readonly property bool francais: langue === "fr" || (langue === "auto" && Qt.locale().name.startsWith("fr"))

    readonly property color fond: sombre ? "#1b1a18" : "#f6f4ef"
    readonly property color surface: sombre ? "#242320" : "#ffffff"
    readonly property color surface2: sombre ? "#2a2926" : "#fbfaf7"
    readonly property color surface3: sombre ? "#34322e" : "#efece5"
    readonly property color bordure: sombre ? "#383632" : "#e7e3da"
    readonly property color bordureForte: sombre ? "#4a4742" : "#d5cfc3"
    readonly property color texte: sombre ? "#f1eee8" : "#1f2430"
    readonly property color texte2: sombre ? "#bdb8ae" : "#575d6b"
    readonly property color texte3: sombre ? "#8d887f" : "#858a95"
    readonly property color accent: sombre ? "#f07a5a" : "#2f5bea"
    readonly property color accentDoux: sombre ? Qt.rgba(240 / 255, 122 / 255, 90 / 255, 0.13) : Qt.rgba(47 / 255, 91 / 255, 234 / 255, 0.09)
    readonly property color surAccent: sombre ? "#2a140d" : "#ffffff"
    readonly property color bulle: sombre ? "#3a2d27" : "#e8edfb"
    readonly property color succes: sombre ? "#4cc38a" : "#1f9d63"
    readonly property color danger: sombre ? "#f26b6b" : "#d64545"
    readonly property color fondImage: sombre ? "#1f1e1b" : "#ebe8e1"
    readonly property color voile: sombre ? Qt.rgba(0, 0, 0, 0.55) : Qt.rgba(31 / 255, 36 / 255, 48 / 255, 0.38)

    // Message court a afficher par la fenetre principale
    signal message(string texte, bool erreur)

    // Envoyee au serveur avec chaque requete : il repond avec ses messages dans cette langue
    readonly property string codeLangue: francais ? "fr" : "en"
    function tx(fr, en) { return francais ? fr : en }
    function enLangue(o) { return o ? (francais ? o.fr : o.en) : "" }
    function note(texte, erreur) { message(texte, !!erreur) }

    function taille(octets) {
        const go = octets >= 1e9
        const valeur = go ? (octets / 1e9).toFixed(1) : String(Math.round(octets / 1e6))
        return francais ? valeur.replace(".", ",") + (go ? " Go" : " Mo") : valeur + (go ? " GB" : " MB")
    }

    // Requetes par Python (fenetre_qt.Reseau), qui garde le message de toutes les erreurs ; donne par la fenetre principale
    property var reseau: null
    property int numero: 0
    property var attentes: ({})

    function recevoir(n, statut, texte) {
        const attente = attentes[n]
        delete attentes[n]
        if (attente) traiter(statut, texte, attente[0], attente[1])
    }

    function traiter(statut, texte, reussite, echec) {
        let donnees = {}
        try { donnees = JSON.parse(texte || "{}") } catch (e) {}
        if (statut >= 200 && statut < 300) {
            enLigne = true
            if (reussite) reussite(donnees)
            return
        }
        if (!statut) enLigne = false
        const message = donnees.erreur || (statut ? tx("Erreur ", "Error ") + statut : tx("Prisme ne répond pas.", "Prisme is not responding."))
        if (echec) echec(message)
        else note(message, true)
    }

    // Appel a l'API de Prisme ; echec(message) recoit le message d'erreur du serveur
    function api(chemin, corps, reussite, echec) {
        if (reseau) {
            numero++
            attentes[numero] = [reussite, echec]
            reseau.envoyer(numero, corps === undefined ? "GET" : "POST", adresse + chemin, corps === undefined ? "" : JSON.stringify(corps), codeLangue)
            return
        }
        // Sans Python (outils de developpement) : XMLHttpRequest, qui perd le message de certaines erreurs
        const requete = new XMLHttpRequest()
        requete.onreadystatechange = function () {
            if (requete.readyState === XMLHttpRequest.DONE)
                traiter(requete.status, requete.responseText, reussite, echec)
        }
        requete.open(corps === undefined ? "GET" : "POST", adresse + chemin)
        requete.setRequestHeader("X-Prisme-Langue", codeLangue)
        if (corps === undefined) {
            requete.send()
        } else {
            requete.setRequestHeader("Content-Type", "application/json")
            requete.send(JSON.stringify(corps))
        }
    }
}
