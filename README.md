# Piattaforma Paper Trading

Una piattaforma di simulazione del trading basata su un'architettura a microservizi, che consente di simulare operazioni di acquisto e vendita di azioni 
utilizzando dati di mercato reali.

## Architettura

La piattaforma è composta da 4 microservizi:

1. **users** (porta 8001) - Registrazione e gestione degli utenti.
2. **market-data** (porta 8002) - Gestione della lista dei titoli monitorati e raccolta dei dati da Yahoo Finance.
3. **orders** (porta 8003) - Gestione ed elaborazione degli ordini tramite HTTP e gRPC.
4. **portfolio** (porta 8004 HTTP, 50051 gRPC) - Gestione dei portafogli tramite interfaccia gRPC.

Ogni servizio dispone di un proprio database PostgreSQL.

## Comunicazione tra i microservizi

- **orders → market-data**: comunicazione HTTP REST (con meccanismo di ripetizione delle richieste in caso di errore).
- **orders → portfolio**: comunicazione gRPC (per l'applicazione degli ordini con garanzia di idempotenza).
- **market-data**: attività in background che raccoglie periodicamente i dati da Yahoo Finance tramite la libreria `yfinance`.

## Proprietà garantite

1. **Saldi non negativi**: il saldo disponibile e le quantità di azioni possedute non possono mai diventare negativi.
2. **Applicazione singola per ordine**: ogni ordine viene applicato una sola volta grazie al tracciamento tramite identificativo univoco.
3. **Conservazione del capitale**: il saldo disponibile è calcolato come capitale iniziale meno gli acquisti più i ricavi delle vendite.

## Relazione

Una relazione dettagliata del progetto, è disponibile nella cartella `relazione/`:

- (./relazione/relazione.pdf)

La relazione descrive le scelte progettuali e implementative adottate, le modalità di comunicazione tra i servizi e i meccanismi utilizzati per garantire 
l'idempotenza degli ordini, la gestione della concorrenza e la coerenza dei dati.

## Avvio rapido

### Prerequisiti

- Docker e Docker Compose.
- Git.

### Configurazione

1. Clonare il repository:

```bash
git clone https://github.com/CarloCurti/paper-trading
cd paper-trading
```

2. Creare il file `.env` partendo dal file di esempio:

```bash
cp .env.example .env
# Modificare .env e impostare una password sicura per POSTGRES_PASSWORD
```

3. Avviare tutti i servizi:

```bash
docker compose up --build -d
```

4. Controllare i log dei servizi:

```bash
docker compose logs -f
```

### Modalità di utilizzo

La piattaforma può essere utilizzata in due modalità:

- **Tramite riga di comando:** utilizzando richieste HTTP con `curl`, come mostrato negli esempi seguenti.
- **Tramite Swagger UI:** utilizzando le interfacce grafiche interattive messe a disposizione da ciascun microservizio, accessibili tramite browser.

### Endpoint API

#### Servizio Users (porta 8001)

```bash
# Creazione di un utente
curl -X POST http://localhost:8001/users \
 -H "Content-Type: application/json" \
 -d '{"email": "samuele@gmail.com", "full_name": "samuele"}'

# Ricerca di un utente
curl http://localhost:8001/users/samuele@gmail.com

# Eliminazione di un utente
curl -X DELETE http://localhost:8001/users/samuele@gmail.com
```

#### Servizio Market Data (porta 8002)

```bash
# Aggiunta di un titolo alla lista dei titoli monitorati
curl -X POST http://localhost:8002/watchlist \
 -H "Content-Type: application/json" \
 -H "user_email: samuele@gmail.com" \
 -d '{"symbol": "AAPL"}'

# Visualizzazione della lista dei titoli monitorati
curl -H "user_email: samuele@gmail.com" http://localhost:8002/watchlist

# Recupero dell'ultimo prezzo disponibile
curl http://localhost:8002/prices/AAPL/latest

# Recupero dello storico OHLCV (ultimi 30 giorni, per un titolo nella watchlist dell'utente)
curl -H "user-email: samuele@gmail.com" http://localhost:8002/prices/AAPL/ohlcv
```

#### Servizio Orders (porta 8003)

```bash
# Inserimento di un ordine di acquisto
curl -X POST http://localhost:8003/orders \
 -H "Content-Type: application/json" \
 -d '{"user_email": "samuele@gmail.com", "symbol": "AAPL", "side": "BUY", "quantity": 10}'

# Inserimento di un ordine di vendita
curl -X POST http://localhost:8003/orders \
 -H "Content-Type: application/json" \
 -d '{"user_email": "samuele@gmail.com", "symbol": "AAPL", "side": "SELL", "quantity": 5}'

# Ricerca di un ordine tramite identificativo
curl http://localhost:8003/orders/<order-id>

# Visualizzazione di tutti gli ordini dell'utente
curl -H "user_email: samuele@gmail.com" http://localhost:8003/orders
```

#### Servizio Portfolio (porta 8004)

```bash
# Visualizzazione del portafoglio
curl http://localhost:8004/portfolio/samuele@gmail.com
```

### Documentazione interattiva delle API (Swagger UI)

Ogni servizio espone un'interfaccia Swagger UI all'indirizzo `/docs`, che permette di consultare e provare gli endpoint API disponibili.

- Users: http://localhost:8001/docs
- Market Data: http://localhost:8002/docs
- Orders: http://localhost:8003/docs
- Portfolio: http://localhost:8004/docs

## Scelte progettuali

### Idempotenza

- Gli ordini vengono identificati tramite UUID univoci.
- Il servizio Portfolio registra gli identificativi degli ordini già elaborati nella tabella `processed_orders`.
- La ricezione di un ordine già elaborato restituisce il risultato precedente senza eseguire nuovamente l'operazione. 

### Gestione dei tentativi di ripetizione (Retry)

- Le richieste HTTP al servizio Market Data prevedono 3 tentativi, con un intervallo di attesa crescente tra un tentativo e il successivo.
- Le richieste gRPC al servizio Portfolio prevedono 3 tentativi, con un intervallo di attesa crescente tra un tentativo e il successivo.
- I timeout sono configurabili tramite variabili d'ambiente.

### Gestione della concorrenza

- Le transazioni del database garantiscono che le operazioni vengano eseguite in modo atomico.
- Per gli aggiornamenti dei portafogli viene utilizzato il meccanismo `SELECT FOR UPDATE`, che impedisce modifiche contemporanee incompatibili sugli stessi dati.
- Un vincolo di unicità sugli identificativi degli ordini elaborati impedisce l'applicazione duplicata degli stessi ordini.

### Raccolta dei prezzi

- Un'attività asincrona in background viene eseguita ogni 30 secondi, con intervallo configurabile.
- Vengono recuperati gli ultimi 30 giorni di dati storici per tutti i simboli presenti nelle liste dei titoli monitorati.
- Vengono inseriti soltanto i record dei prezzi non ancora presenti nel database, evitando duplicazioni.

## Arresto della piattaforma

Per arrestare tutti i servizi:

```bash
docker compose down
```

Per arrestare i servizi ed eliminare anche i volumi, cancellando i dati memorizzati nei database:

```bash
docker compose down -v
```

**Attenzione:** il secondo comando comporta la perdita dei dati salvati nei database.

## Variabili d'ambiente

| Variabile | Valore predefinito | Descrizione |
| :--- | :--- | :--- |
| `POSTGRES_PASSWORD` | *Obbligatoria* | Password di PostgreSQL (da impostare in `.env`). |
| `DATABASE_URL` | postgresql+psycopg://paper:${POSTGRES_PASSWORD}@<db-host>:5432/<nome-db> | Stringa di connessione al database PostgreSQL del servizio. |
| `GRPC_PORT` | `50051` | Porta su cui ascolta il server gRPC di `portfolio`. |
| `INITIAL_CASH` | `10000.0` | Capitale iniziale assegnato ai nuovi portafogli. |
| `FETCH_INTERVAL_SECONDS` | `30` | Intervallo, in secondi, tra le raccolte periodiche dei prezzi. |
| `USERS_SERVICE_URL` | `http://localhost:8001` | Indirizzo base del servizio `users`. |
| `USER_LOOKUP_TIMEOUT` | `5` | Timeout (in secondi) per la verifica dell'utente sul servizio `users`. |
| `MARKET_DATA_URL` | `http://localhost:8002` | Indirizzo base del servizio `market-data`. |
| `MARKET_DATA_TIMEOUT` | `5` | Timeout (in secondi) per le chiamate HTTP verso `market-data`. |
| `MARKET_DATA_ATTEMPTS` | `3` | Numero massimo di tentativi di chiamata a `market-data`. |
| `PORTFOLIO_SERVICE_URL` | `http://localhost:8004` | Indirizzo base HTTP del servizio `portfolio`. |
| `PORTFOLIO_GRPC_URL` | `localhost:50051` | Indirizzo del server gRPC di `portfolio`. |
| `PORTFOLIO_TIMEOUT` | `5` | Timeout (in secondi) per le chiamate gRPC verso `portfolio`. |
| `PORTFOLIO_ATTEMPTS` | `3` | Numero massimo di tentativi di chiamata gRPC a `portfolio`. |
| `PAUSE` | `0.5` | Pausa base (in secondi) tra i tentativi di retry in `orders`. |
| `REPLY_DELAY` | `0` |	Ritardo artificiale (in secondi) applicato prima di restituire la risposta. |

## Layout

```text
paper-trading/
├── .env
├── .gitignore
├── README.md
├── compose.yaml
├── docker/
│   └── init.sql
├── proto/
│   ├── __init__.py
│   ├── portfolio.proto
│   ├── portfolio_pb2.py
│   └── portfolio_pb2_grpc.py
├── relazione/
│   └── relazione.pdf
├── users/
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── __init__.py
│       ├── config.py
│       ├── db.py
│       ├── main.py
│       ├── models.py
│       └── schemas.py
├── market-data/
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── __init__.py
│       ├── collector.py
│       ├── config.py
│       ├── db.py
│       ├── main.py
│       ├── models.py
│       └── schemas.py
├── orders/
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── __init__.py
│       ├── config.py
│       ├── db.py
│       ├── grpc_client.py
│       ├── main.py
│       ├── models.py
│       └── schemas.py
└── portfolio/
    ├── .dockerignore
    ├── Dockerfile
    ├── requirements.txt
    └── app/
        ├── __init__.py
        ├── config.py
        ├── db.py
        ├── main.py
        ├── models.py
        ├── schemas.py
        └── server.py
```

## TL;DR

File README.md sviluppato prendendo spunto dai file README.md degli esempi visti in aula del professore Gollo e 
caricati al seguente repository: https://github.com/maczg/dsdb-examples-unict/tree/main