import json
import os
import re
import smtplib
from pathlib import Path
from urllib.parse import urljoin
from email.message import EmailMessage

import requests
from bs4 import BeautifulSoup

URL = (
    "https://lazio.lnd.it/comunicati/"
    "?dep=1&competition=3&brx_pyizbx=1&brx_jzbixy=3"
)

ARCHIVIO = Path("comunicati_visti.json")
EMAIL = "simonepolinari@yahoo.it"


def recupera_comunicati():
    risposta = requests.get(
        URL,
        timeout=30,
        headers={"User-Agent": "Mozilla/5.0"},
    )
    risposta.raise_for_status()

    soup = BeautifulSoup(risposta.text, "html.parser")
    comunicati = {}

    for link in soup.select('a[href$=".pdf"]'):
        pdf = urljoin(URL, link.get("href", ""))

        if "COMUNICATO_UFFICIALE" not in pdf.upper():
            continue

        if not re.search(
            r"/Regionali/SGS/\d+/",
            pdf,
            flags=re.IGNORECASE,
        ):
            continue

        numero = re.search(
            r"/SGS/(\d+)/",
            pdf,
            flags=re.IGNORECASE,
        )

        if numero:
            comunicati[pdf] = {
                "numero": numero.group(1),
                "pdf": pdf,
            }

    return comunicati


def invia_email(nuovi):
    messaggio = EmailMessage()
    messaggio["From"] = EMAIL
    messaggio["To"] = EMAIL

    if len(nuovi) == 1:
        messaggio["Subject"] = (
            f"NUOVO COMUNICATO SGS LAZIO N. {nuovi[0]['numero']}"
        )
    else:
        messaggio["Subject"] = (
            f"NUOVI COMUNICATI SGS LAZIO: {len(nuovi)}"
        )

    testo = [
        "Ciao Simone!",
        "",
        "Sono stati pubblicati nuovi comunicati ufficiali "
        "SGS regionali del Lazio.",
        "",
    ]

    for comunicato in nuovi:
        testo.extend([
            f"COMUNICATO N. {comunicato['numero']}",
            f"PDF: {comunicato['pdf']}",
            "",
        ])

    testo.extend([
        "Pagina comunicati:",
        URL,
        "",
        "Monitor automatico Vigor Rignano Under 14",
    ])

    messaggio.set_content("\n".join(testo))

    with smtplib.SMTP_SSL(
        "smtp.mail.yahoo.com", 465, timeout=30
    ) as server:
        server.login(
            EMAIL,
            os.environ["YAHOO_APP_PASSWORD"],
        )
        server.send_message(messaggio)


def main():
    comunicati = recupera_comunicati()

    if not comunicati:
        raise RuntimeError(
            "Nessun comunicato SGS trovato."
        )

    if ARCHIVIO.exists():
        visti = set(
            json.loads(
                ARCHIVIO.read_text(encoding="utf-8")
            )
        )
    else:
        visti = set(comunicati)
        print("Archivio inizializzato.")

    nuovi = [
        comunicato
        for pdf, comunicato in comunicati.items()
        if pdf not in visti
    ]

    if nuovi:
        invia_email(nuovi)
        print(
            f"Email inviata per {len(nuovi)} nuovi comunicati."
        )
    else:
        print("Nessun nuovo comunicato.")

    visti.update(comunicati)

    ARCHIVIO.write_text(
        json.dumps(sorted(visti), indent=2),
        encoding="utf-8",
    )

    print(
        f"Controllo completato. "
        f"Comunicati trovati: {len(comunicati)}. "
        f"Nuovi: {len(nuovi)}."
    )


if __name__ == "__main__":
    main()
