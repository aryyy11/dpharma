FROM postgres:16-alpine

COPY init-primary.sh /docker-entrypoint-initdb.d/init-primary.sh
RUN chmod +x /docker-entrypoint-initdb.d/init-primary.sh
