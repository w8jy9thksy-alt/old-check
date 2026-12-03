import os, re, html, sys, urllib.request

TOPIC = os.environ["NTFY_TOPIC"]

HAMM = "https://www.olg-hamm.nrw.de/aufgaben/geschaeftsverteilung/verwaltung/dez05-neu/01_Einstellungsverfahren/index.php"
KOELN = "https://www.olg-koeln.nrw.de/aufgaben/referendarabteilung/002_aktuelles/003_zw_aktuelles/001_restplaetze/index.php"


def notify(title, msg, url, prio="urgent"):
    req = urllib.request.Request(
        "https://ntfy.sh/" + TOPIC,
        data=msg.encode("utf-8"),
        headers={"Title": title, "Priority": prio, "Click": url, "Tags": "rotating_light"},
    )
    urllib.request.urlopen(req, timeout=30)


def load(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    except Exception as e:
        print("Abruf fehlgeschlagen:", url, e)
        return None
    text = html.unescape(re.sub(r"<[^>]+>", " ", page))
    return re.sub(r"\s+", " ", text).lower()


def check_hamm():
    text = load(HAMM)
    if text is None:
        return
    start = "auch ohne längere wartezeit zulassen"
    end = "hierbei handelt es sich um stellen"
    a = text.find(start)
    b = text.find(end)
    if a == -1 or b == -1 or b < a:
        notify("OLG Hamm: Seite geaendert", "Struktur der Seite hat sich geaendert. Bitte pruefen!", HAMM)
        return
    inhalt = text[a + len(start):b].strip(" :")
    if inhalt:
        notify("OLG Hamm: Platz frei?", "Auf der Seite hat sich bei den Restplaetzen etwas geaendert. Sofort pruefen!", HAMM)


def check_koeln():
    text = load(KOELN)
    if text is None:
        return
    a = text.find("landgerichtsbezirk aachen")
    b = text.find("bei interesse an einem der angebotenen")
    if a == -1 or b == -1 or b < a:
        notify("OLG Koeln: Seite geaendert", "Struktur der Seite hat sich geaendert. Bitte pruefen!", KOELN)
        return
    abschnitt = text[a:b]
    if abschnitt.count("zur zeit stehen keine freien plätze zur verfügung") < 3:
        notify("OLG Koeln: Platz frei?", "Auf der Seite hat sich bei den Restplaetzen etwas geaendert. Bis 13 Uhr mailen!", KOELN)


if os.environ.get("TEST") == "true":
    notify("Test OK (Hamm/Koeln)", "Die Benachrichtigung funktioniert.", KOELN, "default")
else:
    fehler = False
    for pruefung in (check_hamm, check_koeln):
        try:
            pruefung()
        except Exception as e:
            print("Fehler:", e)
            fehler = True
    if fehler:
        sys.exit(1)
