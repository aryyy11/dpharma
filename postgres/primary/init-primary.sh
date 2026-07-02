#!/bin/bash
set -e

echo ">> [PRIMARY] Configuring streaming replication..."

# Enable WAL level replication + allow replication connections
cat <<EOF >> "$PGDATA/postgresql.conf"

# --- Streaming Replication Settings ---
listen_addresses = '*'
wal_level = replica
max_wal_senders = 10
max_replication_slots = 10
hot_standby = on
wal_keep_size = 128MB
EOF

# Allow the replication user to connect from any host inside the docker network
cat <<EOF >> "$PGDATA/pg_hba.conf"

# --- Allow replication connections ---
host    replication     ${POSTGRES_REPLICATION_USER}     0.0.0.0/0     md5
host    all             all                               0.0.0.0/0     md5
EOF

# Create the dedicated replication role
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    CREATE ROLE ${POSTGRES_REPLICATION_USER} WITH REPLICATION LOGIN PASSWORD '${POSTGRES_REPLICATION_PASSWORD}';
EOSQL

echo ">> [PRIMARY] Replication user '${POSTGRES_REPLICATION_USER}' created successfully."
