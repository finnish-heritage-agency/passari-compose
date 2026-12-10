# Local PAS SFTP server

A real OpenSSH SFTP server (built natively, so it also runs on Apple Silicon)
that stands in for CSC's PAS service during local development. It is started
by `docker-compose.dev.yml`; a throwaway SSH key pair is generated on first
start and wired into the web/worker containers.

| What Passari does                   | Where it ends up on the server |
|-------------------------------------|--------------------------------|
| `submit-sip` uploads the SIP        | `/transfer/<sip>.tar`          |
| `sync-processed-sips` reads results | `/accepted                     |rejected/<date>/<sip>/<sip>-ingest-report.xml/.html` |

The real PAS validates the SIP and writes the report by itself. Here you play
that part with `respond.sh`:

```bash
cd passari-compose
mock-pas/respond.sh 20190102_Object_1234567.tar accepted   # or: rejected
docker compose -f docker-compose.dev.yml \
    exec worker sync-processed-sips --days 2
```

For the database to track the object, enqueue it through the workflow (web UI or `enqueue-objects`) instead of running
`submit-sip` by hand.
