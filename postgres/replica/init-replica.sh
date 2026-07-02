#!/bin/bash
set -e

# Make sure the data directory is owned by postgres
mkdir -p "$PGDATA"
chown -R postgres:postgres "$PGDATA"
chmod 700 "$PGDATA"

if [ -z "$(ls -A "$PGDATA" 2>/dev/null)" ]; then
    echo ">> [REPLICA] Empty data directory detected. Waiting for primary to be ready..."

    until pg_isready -h "$PRIMARY_HOST" -p "$PRIMARY_PORT" >/dev/null 2>&1; do
        echo ">> [REPLICA] Primary is not ready yet, retrying in 2s..."
        sleep 2
    done

    echo ">> [REPLICA] Primary is ready. Starting pg_basebackup (streaming clone)..."

    su-exec postgres bash -c "PGPASSWORD='${POSTGRES_REPLICATION_PASSWORD}' pg_basebackup \
        -h '${PRIMARY_HOST}' \
        -p '${PRIMARY_PORT}' \
        -D '${PGDATA}' \
        -U '${POSTGRES_REPLICATION_USER}' \
        -Fp -Xs -P -R"

    echo ">> [REPLICA] Base backup completed. standby.signal created via -R flag."
else
    echo ">> [REPLICA] Data directory already initialized, skipping base backup."
fi

echo ">> [REPLICA] Starting PostgreSQL in hot-standby mode..."
exec su-exec postgres postgres
