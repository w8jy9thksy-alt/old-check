import os, re, html, sys, time, urllib.request

URL = "https://www.olg-duesseldorf.nrw.de/aufgaben/referendarabteilung/09_weiter_info/index.php"
TOPIC = os.environ["NTFY_TOPIC"]


def notify(title, msg, prio="urgent"):
    req = urllib.request.Request(
        "https://ntfy.sh/" + TOPIC,
        data=msg.encode("utf-8"),
        headers={"Title": title, "Priority": prio, "Click": URL, "Tags": "rotating_light"},
    )
    urllib.request.urlopen(req, timeout=30)


def laden():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    text = html.unescape(re.sub(r"<[^>]+>", " ", page))
    return re.sub(r"\s+", " ", text).lower()


def pruefen():
    text = laden()
    a = text.find("kurzfristig zu besetzende ausbildungsplätze")
    b = text.find("bei interesse an einem der angebotenen")
    if a == -1 or b == -1 or b < a:
        return "struktur"
    abschnitt = text[a:b]
    ueberschrift = re.search(r"es stehen derzeit keine (freien )?plätze zur verfügung", abschnitt)
    zeilen = abschnitt.count("zur zeit stehen keine freien plätze zur verfügung")
    if not ueberschrift or zeilen < 6:
        return "platz"
    return None


def main():
    if os.environ.get("TEST") == "true":
        notify("Test OK", "Die Benachrichtigung funktioniert.", "default")
        return
    try:
        ergebnis = pruefen()
        if ergebnis:
            time.sleep(30)
            ergebnis = pruefen()
    except Exception as e:
        print("Abruf fehlgeschlagen:", e)
        sys.exit(0)
    if ergebnis == "struktur":
        notify("Referendariat: Seite geaendert", "Struktur der OLG-Seite hat sich geaendert. Bitte pruefen!")
    elif ergebnis == "platz":
        notify("Referendariat: Platz frei?", "Auf der OLG-Seite hat sich bei den Restplaetzen etwas geaendert. Sofort pruefen und mailen!")


main()
