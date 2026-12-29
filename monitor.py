import json
import os
import re
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

URL = (
    "https://lazio.lnd.it/comunicati/"
    "?dep=1&competition=3&brx_pyizbx=1&brx_jzbixy=3"
)

ARCHIVIO = Path("comunicati_visti.json")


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

        # Seleziona esclusivamente i comunicati SGS regionali.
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


def main():
    comunicati = recupera_comunicati()

    if not comunicati:
        raise RuntimeError(
            "Nessun comunicato SGS trovato. "
            "Verificare i filtri e la struttura del sito."
        )

    if ARCHIVIO.exists():
        visti = set(
            json.loads(ARCHIVIO.read_text(encoding="utf-8"))
        )
    else:
        # Prima esecuzione: registra i comunicati già pubblicati.
        visti = set(comunicati)
        print("Prima esecuzione: archivio inizializzato.")

    nuovi = [
        comunicato
        for pdf, comunicato in comunicati.items()
        if pdf not in visti
    ]

    for comunicato in nuovi:
        print(
            f"NUOVO COMUNICATO SGS "
            f"{comunicato['numero']}: "
            f"{comunicato['pdf']}"
        )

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
