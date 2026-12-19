
# 🎨 PaintSwirl Discord Bot

Bot Discord per gestire una competizione giornaliera basata sui risultati di [PaintSwirl](https://paintswirl.com/).

Il bot raccoglie automaticamente i risultati pubblicati nel canale Discord e genera classifiche giornaliere e generali.

## ✨ Funzionalità

- 📥 Importazione di tutti i risultati storici dal canale Discord.
- 🕘 Pubblicazione automatica della classifica ogni giorno alle 21:00.
- 🔥 Classifica del primo colore.
- 🔥 Classifica del secondo colore.
- 🟩 Classifica del terzo colore.
- 🏆 Classifica del miglior risultato generale.
- 💀 Classifica dei peggiori risultati.
- ⭐ Sistema di punti giornalieri.
- 🥇 Classifica generale permanente.
- 💾 Database SQLite.
- 🇮🇹 Fuso orario italiano (Europe/Rome).

## 🏆 Sistema di punteggio

Ogni giorno vengono assegnati 6 punti complessivi.

| Categoria | Punti |
|:---|:---:|
| 🔥 Miglior primo colore | +1 |
| 🔥 Miglior secondo colore | +1 |
| 🟩 Miglior terzo colore | +1 |
| 🏆 Miglior risultato generale | +3 |
| **Totale** | **6** |

### Regole

- Ogni giocatore può inviare più risultati durante la giornata.
- Viene considerato soltanto il suo miglior risultato giornaliero.
- Un giocatore può vincere più categorie nello stesso giorno.
- In caso di parità, tutti i vincitori ricevono i punti.
- I peggiori risultati vengono mostrati nella classifica giornaliera, senza assegnazione di punti.

## 📋 Requisiti

- Python 3.10 o superiore.
- Un account Discord.
- Un server Discord con un canale dedicato `#paintswirl`.
- Un'applicazione bot creata tramite [Discord Developer Portal](https://discord.com/developers/applications).

## 📁 Struttura del progetto

```text
PaintSwirlBot/
│
├── bot.py
├── database.py
├── requirements.txt
├── .env
├── .env.example
├── paintswirl.sqlite3
├── .gitignore
└── README.md
```

## ⚙️ Installazione

### 1. Clona il repository

```bash
git clone URL_DEL_REPOSITORY
cd PaintSwirlBot
```

In alternativa, scarica il progetto direttamente da GitHub.

### 2. Installa le dipendenze

```bash
pip install -r requirements.txt
```

### 3. Configura le variabili d'ambiente

Crea una copia di `.env.example` e chiamala `.env`.

Inserisci il token del bot e l'ID del canale Discord:

```env
DISCORD_TOKEN=IL_TUO_TOKEN
CHANNEL_ID=ID_DEL_CANALE
```

**IMPORTANTE:** non condividere mai il token Discord e non caricare il file `.env` su GitHub.

### 4. Configura Discord Developer Portal

Nel [Discord Developer Portal](https://discord.com/developers/applications):

1. Crea una nuova applicazione.
2. Crea il bot.
3. Attiva `Message Content Intent` nella sezione Bot.
4. Copia il token.
5. Genera un link di invito tramite OAuth2 URL Generator.

Permessi richiesti:

- View Channels
- Read Message History
- Send Messages

Scope richiesto:

- bot

### 5. Avvia il bot

```bash
python bot.py
```

Il database SQLite viene creato automaticamente al primo avvio.

## 🤖 Comandi Discord

| Comando | Descrizione |
|:---|:---|
| `/importa` | Importa tutti i risultati storici e ricostruisce i punti. |
| `/classifica` | Pubblica immediatamente la classifica giornaliera. |
| `/generale` | Mostra la classifica generale dei punti. |

Il comando `/importa` è riservato agli amministratori del server.

## 🕘 Classifica automatica

Ogni giorno alle **21:00 (Europe/Rome)** il bot:

1. Legge i risultati pubblicati nel canale `#paintswirl`.
2. Identifica i risultati validi.
3. Seleziona il miglior risultato di ogni giocatore.
4. Calcola i vincitori delle quattro categorie.
5. Assegna i punti giornalieri.
6. Pubblica la classifica su Discord.

**Nota:** il bot deve rimanere acceso affinché la pubblicazione automatica funzioni.

## 💾 Database

Il progetto utilizza SQLite tramite il file:

`paintswirl.sqlite3`

Il database contiene due tabelle principali.

### results

Memorizza:

- ID del messaggio Discord.
- Data del risultato.
- ID del giocatore.
- Nome del giocatore.
- Punteggio del primo colore.
- Punteggio del secondo colore.
- Punteggio del terzo colore.
- Punteggio totale.

### daily_points

Memorizza:

- Data dell'assegnazione.
- Categoria vinta.
- ID del giocatore.
- Nome del giocatore.
- Punti assegnati.

La classifica generale viene calcolata sommando i punti accumulati durante tutte le giornate.

## 🔄 Importazione dello storico

Al primo avvio del bot, utilizza:

```text
!importa
```

Il bot leggerà la cronologia del canale e importerà i risultati disponibili.

Successivamente ricostruirà i punti delle giornate precedenti.

L'importazione può essere ripetuta senza duplicare i messaggi già salvati.

## 🔐 Backup e sicurezza

Per non perdere i risultati e la classifica generale:

- Effettua periodicamente una copia di `paintswirl.sqlite3`.
- Non cancellare il database durante gli aggiornamenti.
- Non condividere il token Discord.
- Non caricare `.env` su GitHub.
- Mantieni `.env` escluso dal repository tramite `.gitignore`.

## 🎨 Credits

Realizzato per la community PaintSwirl.

Website: https://paintswirl.com/
