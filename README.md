# Algebra, Geometria, Analisi

**Un libro di matematica scritto da ragazzo, ritrovato e riaperto quasi trent'anni dopo.**

<p align="center">
  <img src="immagini/copertina.png" alt="La copertina del libro: Algebra, Geometria, Analisi, di Cristian Lorenzetto. Prima stesura, 1998" width="380">
</p>

Questo libro l'ho scritto da ragazzo, al computer, con **GeoWrite**, il programma di scrittura di **GEOS**. Dentro ci sono algebra, geometria e analisi, con le formule e le figure composte direttamente nella pagina. La copertina dice: *Prima stesura, (c) 1998*.

GEOS è un programma di un'altra epoca, e i suoi file non si aprono con i programmi di oggi. A Natale del 2026 il libro è tornato leggibile, per intero.

È un vecchio ricordo, e questo repository è il posto dove tenerlo.

## Il libro

Definizioni, teoremi, formule e casi particolari, in 43 capitoli.

| Parte | Capitoli | Pagine | Di che cosa parla |
|---|---|---|---|
| **Algebra** | 19 | 36 | numeri, logica, insiemi, strutture algebriche, matrici, equazioni, geometria analitica, numeri complessi, probabilità |
| **Geometria** | 14 | 9 | geometria piana e solida |
| **Analisi** | 10 | 11 | limiti, serie, derivate, integrali, calcolo approssimato |

In fondo c'è una tavola dell'alfabeto greco, con qualche punto interrogativo rimasto accanto ai nomi delle lettere.

## Da leggere

- **[Edizione del 1998](Algebra%20Geometria%20Analisi%20-%201998.pdf)**: il libro com'era, errori compresi. È la copia storica.
- **[Edizione corretta, 2026](Algebra%20Geometria%20Analisi%20-%20edizione%20corretta.pdf)**: lo stesso libro, con i refusi e le formule sbagliate corretti. In appendice c'è l'elenco delle correzioni di contenuto, con il testo del 1998 accanto a quello nuovo.

| Com'era in GeoWrite | La stessa pagina nel PDF |
|---|---|
| ![Una pagina sull'iperbole aperta in GeoWrite](immagini/geowrite.png) | ![La stessa pagina nel nuovo PDF](immagini/pagina-1998.png) |

## Gli originali

La cartella [`originale`](originale) contiene il materiale di partenza, non modificato:

- [`geowrite`](originale/geowrite): i cinque documenti GeoWrite (`algebra`, `geometri`, `analisi`, `indice`, `alfabeto`). Sono il vero originale;
- [`schermate`](originale/schermate): 63 schermate di Algebra aperta in GeoWrite dentro DOSBox, fatte nel 2019;
- [`Algebra-2019.pdf`](originale/Algebra-2019.pdf): un primo tentativo di conversione, in cui erano spariti molti simboli;
- [`zip`](originale/zip): i due archivi di partenza, completi.

## Come sono stati riaperti

GEOS oggi è open source, con il nome di [FreeGEOS](https://github.com/bluewaysw/pcgeos). Il suo codice descrive il formato dei documenti, e così è stato possibile scrivere un convertitore che li legge direttamente. I file conservano la posizione di ogni riga e i comandi di disegno delle figure: per questo il PDF del 1998 ha la stessa impaginazione dell'originale.

Rispetto all'originale cambiano due cose: i font sono gli equivalenti liberi, e in fondo alle pagine ci sono i numeri, che l'indice citava ma che nei file non comparivano.

La conversione, la rilettura e le correzioni sono state fatte con Claude, l'assistente di Anthropic. Le correzioni non sono state riviste da un matematico: se trovi un errore, segnalalo pure.

<details>
<summary>Rigenerare i PDF</summary>

Servono Python 3 con `reportlab` e `fonttools`, git e i font URW base35 (su Debian e Ubuntu il pacchetto `fonts-urw-base35`).

```sh
sh strumenti/prepara_font.sh          # scarica i font da FreeGEOS
python3 strumenti/crea_1998.py        # edizione del 1998
python3 strumenti/crea_corretta.py    # edizione corretta
```

Le correzioni sono tutte in [`strumenti/edits.py`](strumenti/edits.py).

</details>

---

© 1998 Cristian Lorenzetto
