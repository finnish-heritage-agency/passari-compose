#!/bin/sh
# Play the role of the digital preservation service (PAS) for local
# development: process a SIP that Passari uploaded to the local SFTP server
# and publish an ingest report for it.
#
# Usage (from passari-compose/):
#   mock-pas/respond.sh <sip_filename> accepted|rejected
#
# Then, in the worker, run `sync-processed-sips` so Passari picks the result up.
set -e

SIP="$1"
STATUS="$2"
if [ -z "$SIP" ] || { [ "$STATUS" != accepted ] && [ "$STATUS" != rejected ]; }; then
    echo "usage: $0 <sip_filename> accepted|rejected" >&2
    exit 1
fi

DC="docker compose -f docker-compose.dev.yml"
DATE=$(date -u +%Y-%m-%d)
DIR="/home/pas/$STATUS/$DATE/$SIP"

$DC exec -T pas-mock sh -c "
    test -f '/home/pas/transfer/$SIP' || { echo 'SIP not found in transfer/'; exit 1; }
    mkdir -p '$DIR'
    mv '/home/pas/transfer/$SIP' '$DIR/$SIP'
    echo '<ingest-report status=\"$STATUS\"/>' > '$DIR/$SIP-ingest-report.xml'
    echo '<html><body>Local ingest report: $STATUS</body></html>' > '$DIR/$SIP-ingest-report.html'
    chown -R pas:pas /home/pas/$STATUS
"
echo "SIP $SIP marked $STATUS"
