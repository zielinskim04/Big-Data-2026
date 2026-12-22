# Wersje komponentów

## Etap 1 – pozyskanie danych (`docker compose --profile ingest`)

| Komponent | Wersja | Obraz | Uwagi |
|---|---|---|---|
| HDFS (Hadoop) | 3.4.3 | `apache/hadoop:3.4.3` | NameNode + 1 DataNode, replikacja 1, Java 11 w obrazie |
| Apache Kafka | 4.3.2 | `apache/kafka:4.3.2` | tryb KRaft (bez ZooKeepera), 1 broker |
| Apache NiFi | 2.13.0 | `bigdata/nifi:2.13.0-hdfs` (budowany z `docker/nifi`) | obraz bazowy `apache/nifi:2.13.0` |
| nifi-hadoop-nar | 2.13.0 | Maven Central | procesory HDFS (PutHDFS itd.); brak w standardowym obrazie NiFi 2.x |
| nifi-hadoop-libraries-nar | 2.13.0 | Maven Central | biblioteki klienta Hadoop dla nifi-hadoop-nar |

## Zasoby (zmierzone na laptopie)

| Kontener | RAM |
|---|---|
| NiFi | ok. 1,0 GB (heap maks. 1,5 GB) |
| Kafka | ok. 0,4 GB (heap maks. 512 MB) |
| NameNode | ok. 0,3 GB (heap maks. 512 MB) |
| DataNode | ok. 0,2 GB (heap maks. 512 MB) |
| **Razem** | **ok. 1,9 GB** |

## Tematy Kafki

| Temat | Partycje | Retencja |
|---|---|---|
| `ztm.positions.raw` | 1 | 7 dni |
| `imgw.weather.raw` | 1 | 7 dni |
| `ingest.dlq` | 1 | 7 dni |

## Katalogi HDFS

`/lake/raw/ztm_positions`, `/lake/raw/imgw`, `/lake/raw/gtfs`, `/lake/warehouse`

## Kolejne etapy

Spark 3.5, Iceberg, Sedona, Hive Metastore + PostgreSQL (etap 2) i HBase (etap 3) – wersje zostaną dopisane po sprawdzeniu zgodności.
