#!/usr/bin/env bash
set -euo pipefail

BOOTSTRAP="127.0.0.1:9092"
CONTAINER="magister-kafka"

create_topic() {
  local topic="$1"
  local partitions="$2"
  local retention_ms="$3"

  sudo docker exec "$CONTAINER" /opt/kafka/bin/kafka-topics.sh \
    --bootstrap-server "$BOOTSTRAP" \
    --create \
    --if-not-exists \
    --topic "$topic" \
    --partitions "$partitions" \
    --replication-factor 1 \
    --config retention.ms="$retention_ms"
}

# 7 dni = 604800000 ms
# 30 dni = 2592000000 ms
# 90 dni = 7776000000 ms

create_topic "aqi.ingest.raw.v1" 3 604800000
create_topic "aqi.ingest.validated.v1" 3 604800000
create_topic "aqi.quality.rejected.v1" 1 2592000000
create_topic "aqi.detection.events.v1" 3 2592000000
create_topic "aqi.hitl.decisions.v1" 1 7776000000
create_topic "aqi.publication.approved.v1" 1 2592000000
create_topic "aqi.audit.events.v1" 1 604800000
create_topic "aqi.dlq.v1" 1 2592000000

echo "=== Lista topiców AQI ==="
sudo docker exec "$CONTAINER" /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server "$BOOTSTRAP" \
  --list | grep '^aqi\.' | sort

echo "=== Opis topiców AQI ==="
for topic in \
  aqi.ingest.raw.v1 \
  aqi.ingest.validated.v1 \
  aqi.quality.rejected.v1 \
  aqi.detection.events.v1 \
  aqi.hitl.decisions.v1 \
  aqi.publication.approved.v1 \
  aqi.audit.events.v1 \
  aqi.dlq.v1
do
  sudo docker exec "$CONTAINER" /opt/kafka/bin/kafka-topics.sh \
    --bootstrap-server "$BOOTSTRAP" \
    --describe \
    --topic "$topic" | head -n 1
done
