#!/bin/bash
# run from the folder that holds the three .yml files
set -e
docker network create mon || true

docker run -d --name blackbox --network mon --restart unless-stopped \
  prom/blackbox-exporter

docker run -d --name alertmanager --network mon --restart unless-stopped \
  -v "$PWD/alertmanager.yml:/etc/alertmanager/alertmanager.yml" \
  prom/alertmanager

docker run -d --name prometheus --network mon --restart unless-stopped \
  -p 9090:9090 \
  -v "$PWD/prometheus.yml:/etc/prometheus/prometheus.yml" \
  -v "$PWD/alerts.yml:/etc/prometheus/alerts.yml" \
  -v prom-data:/prometheus \
  prom/prometheus

docker run -d --name grafana --network mon --restart unless-stopped \
  -p 3000:3000 -v grafana-data:/var/lib/grafana \
  grafana/grafana
