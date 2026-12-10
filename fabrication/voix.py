#!/usr/bin/env python3
"""Fabrique la voix off de la visite guidée avec ElevenLabs.

Lit les phrases de visite.js (champ txt) et écrit, pour chaque étape, audio/etape-01.mp3,
audio/etape-02.mp3, etc., ainsi que audio/reperes.js : la durée de chaque piste et
l'instant où commence chaque phrase.

    export ELEVENLABS_API_KEY=...
    python3 fabrication/voix.py --voix            # liste les voix du compte
    python3 fabrication/voix.py ID_DE_LA_VOIX     # fabrique toutes les étapes
    python3 fabrication/voix.py ID_DE_LA_VOIX 3 7 # refait seulement les étapes 3 et 7

Aucune dépendance hors de la bibliothèque standard.
"""
import base64, json, os, re, sys, urllib.request

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.elevenlabs.io/v1"
MODELE = "eleven_v4"   # le modèle Multilingual v2 disait mal les dates
REGLAGES = {"stability": 0.55, "similarity_boost": 0.75, "style": 0.15, "use_speaker_boost": True}
REPERES = os.path.join(RACINE, "audio", "reperes.js")
# Ce qui s'écrit d'une façon et se dit d'une autre : la voix lit mal les chiffres, on lui donne tout en lettres.
DIT = [("XIIe siècle", "douzième siècle"), ("V1", "V un"), ("IGN", "I G N"), ("EDF", "E D F"), ("SNCF", "S N C F")]
UNITES = "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize".split()
DIZAINES = {20: "vingt", 30: "trente", 40: "quarante", 50: "cinquante", 60: "soixante"}


def lettres(n):
    """Un entier de 0 à 999 999 en toutes lettres."""
    if n < 17:
        return UNITES[n]
    if n < 20:
        return "dix-" + UNITES[n - 10]
    if n < 70:
        d, u = n // 10 * 10, n % 10
        return DIZAINES[d] + ("" if u == 0 else " et un" if u == 1 else "-" + UNITES[u])
    if n < 80:
        return "soixante" + (" et onze" if n == 71 else "-" + lettres(n - 60))
    if n < 100:
        return "quatre-vingts" if n == 80 else "quatre-vingt-" + lettres(n - 80)
    if n < 1000:
        c, r = divmod(n, 100)
        tete = "cent" if c == 1 else UNITES[c] + " cent"
        return tete + ("s" if r == 0 and c > 1 else "") + ("" if r == 0 else " " + lettres(r))
    m, r = divmod(n, 1000)
    tete = "mille" if m == 1 else lettres(m).replace("cents", "cent").replace("vingts", "vingt") + " mille"
    return tete + ("" if r == 0 else " " + lettres(r))


def dire(p):
    """La phrase telle qu'elle doit être prononcée."""
    p = p.replace("\u202f", " ").replace("\u00a0", " ")
    for a, b in DIT:
        p = p.replace(a, b)
    p = re.sub(r"\b1er\b", "premier", p)
    p = re.sub(r"\b(\d{1,3}) (\d{3})\b", r"\1\2", p)          # 1 794 -> 1794
    p = re.sub(r"\d+", lambda m: lettres(int(m.group())), p)
    return re.sub(r"\s+", " ", p)


def etapes():
    js = open(os.path.join(RACINE, "visite.js"), encoding="utf-8").read()
    js = js[js.index("window.VISITE=") + len("window.VISITE="):].rstrip().rstrip(";")
    return [[dire(p) for p in e["txt"]] for e in json.loads(js)]


def appel(chemin, cle, corps=None):
    req = urllib.request.Request(API + chemin, headers={"xi-api-key": cle, "Content-Type": "application/json"},
                                 data=json.dumps(corps).encode() if corps else None)
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def main():
    cle = os.environ.get("ELEVENLABS_API_KEY")
    if not cle or len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--voix":
        for v in json.loads(appel("/voices", cle))["voices"]:
            print(v["voice_id"], v["name"], v.get("labels", {}))
        return
    voix, choix = sys.argv[1], [int(n) for n in sys.argv[2:]]
    tous = etapes()
    os.makedirs(os.path.join(RACINE, "audio"), exist_ok=True)
    reperes = [None] * len(tous)
    if os.path.exists(REPERES):
        anciens = json.loads(open(REPERES, encoding="utf-8").read().split("=", 1)[1].rstrip(";\n"))
        reperes = (anciens + reperes)[:len(tous)]
    for i, phrases in enumerate(tous, 1):
        if choix and i not in choix:
            continue
        texte = " ".join(phrases)
        corps = {"text": texte, "model_id": MODELE, "language_code": "fr"}
        if i > 1:
            corps["previous_text"] = " ".join(tous[i - 2])
        if i < len(tous):
            corps["next_text"] = " ".join(tous[i])
        rep = json.loads(appel("/text-to-speech/%s/with-timestamps?output_format=mp3_44100_128" % voix, cle, corps))
        mp3 = base64.b64decode(rep["audio_base64"])
        nom = os.path.join(RACINE, "audio", "etape-%02d.mp3" % i)
        open(nom, "wb").write(mp3)
        al = rep["alignment"]
        debuts, fins = al["character_start_times_seconds"], al["character_end_times_seconds"]
        t, pos = [], 0
        for p in phrases:
            t.append(round(debuts[min(pos, len(debuts) - 1)], 2))
            pos += len(p) + 1
        t[0] = 0
        reperes[i - 1] = {"d": round(fins[-1], 2), "t": t}
        print("%s  %d caractères  %d ko  %.1f s  %d phrases" % (os.path.relpath(nom, RACINE), len(texte), len(mp3) // 1024, fins[-1], len(t)), flush=True)
    open(REPERES, "w", encoding="utf-8").write("window.REPERES=" + json.dumps(reperes, separators=(",", ":")) + ";\n")


if __name__ == "__main__":
    main()
