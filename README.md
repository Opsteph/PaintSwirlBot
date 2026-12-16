

\# 🎨 PaintSwirl Discord Bot



Bot Discord per gestire una competizione giornaliera

basata sui risultati di PaintSwirl.



\## Funzionalità



\- Importazione automatica dei risultati da Discord.

\- Classifica giornaliera alle 21:00.

\- Classifica dei tre colori.

\- Classifica del miglior risultato generale.

\- Classifica dei peggiori risultati.

\- Sistema di punti giornalieri.

\- Classifica generale permanente.

\- Database SQLite.

\- Importazione dello storico.



\## Sistema di punteggio



| Categoria | Punti |

|---|---:|

| Miglior primo colore | 1 |

| Miglior secondo colore | 1 |

| Miglior terzo colore | 1 |

| Miglior risultato generale | 3 |



Totale: 6 punti al giorno.



In caso di parità tutti i vincitori ricevono i punti.



\## Requisiti



\- Python 3.10 o superiore.

\- Un bot Discord.

\- Accesso al canale PaintSwirl.



\## Installazione



Clona o scarica il progetto.



Installa le dipendenze:



```bash

pip install -r requirements.txt

```



Crea il file `.env` copiando `.env.example`.



Inserisci:



```env

DISCORD\_TOKEN=IL\_TUO\_TOKEN

CHANNEL\_ID=ID\_DEL\_CANALE

```



\## Permessi Discord



Il bot necessita di:



\- View Channels

\- Read Message History

\- Send Messages



Nel Discord Developer Portal attiva:



\- Message Content Intent



\## Avvio



Esegui:



```bash

python bot.py

```



\## Comandi



| Comando | Descrizione |

|---|---|

| !importa | Importa tutti i risultati storici e ricostruisce i punti |

| !classifica | Pubblica la classifica giornaliera |

| !generale | Mostra la classifica generale |



\## Orario automatico



Ogni giorno alle 21:00 (Europe/Rome)

il bot importa i risultati del giorno e pubblica

la classifica giornaliera.



Il server deve rimanere acceso.



\## Database



Il database utilizzato è:



`paintswirl.sqlite3`



Contiene due tabelle:



\### results



Conserva i risultati dei giocatori.



\### daily\_points



Conserva i punti assegnati ogni giorno.



La classifica generale viene calcolata sommando

i punti di tutte le giornate.



\## Backup



Per conservare lo storico, esegui periodicamente

una copia del file:



`paintswirl.sqlite3`



Non cancellare il database durante gli aggiornamenti.



\## Privacy e sicurezza



Non pubblicare mai il token Discord.



Non caricare `.env` su GitHub.



Il database contiene gli ID Discord e i nomi

visualizzati dei partecipanti.

