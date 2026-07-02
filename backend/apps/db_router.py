"""
Primary-Replica Database Router.

Implements the distributed-database read/write split described in the
architecture:

    - All WRITE operations (create/update/delete) are always routed to
      the PostgreSQL PRIMARY database ("default").
    - All READ operations (list/retrieve/filter) are routed to the
      PostgreSQL REPLICA database ("replica"), which receives data via
      PostgreSQL Streaming Replication from the primary.

This mirrors a common distributed-system pattern used to keep the
primary database lightly loaded while scaling read throughput
horizontally via read replicas.
"""


class PrimaryReplicaRouter:
    """Send all reads to replica, all writes to primary."""

    def db_for_read(self, model, **hints):
        return "replica"

    def db_for_write(self, model, **hints):
        return "default"

    def allow_relation(self, obj1, obj2, **hints):
        # Allow relations between objects regardless of which DB alias
        # they were loaded from - both aliases point at the same schema.
        db_set = {"default", "replica"}
        if obj1._state.db in db_set and obj2._state.db in db_set:
            return True
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        # Migrations must only ever run against the primary. The replica
        # receives schema changes automatically through streaming
        # replication (it is a byte-for-byte physical copy of primary).
        return db == "default"
