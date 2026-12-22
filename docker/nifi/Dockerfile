# NiFi 2.x nie ma procesorów HDFS (PutHDFS itd.) w standardowym obrazie więc
# dokładamy je z Maven Central i sprawdzamy sumy kontrolne SHA-1 opublikowane w Maven Central.
FROM apache/nifi:2.13.0

ARG NIFI_VERSION=2.13.0
ARG MAVEN=https://repo1.maven.org/maven2/org/apache/nifi

RUN cd /opt/nifi/nifi-current/lib \
 && curl -fsSLO "${MAVEN}/nifi-hadoop-libraries-nar/${NIFI_VERSION}/nifi-hadoop-libraries-nar-${NIFI_VERSION}.nar" \
 && curl -fsSLO "${MAVEN}/nifi-hadoop-nar/${NIFI_VERSION}/nifi-hadoop-nar-${NIFI_VERSION}.nar" \
 && echo "a5af4e5708d2f88a422170552bf79061dcf25b4a  nifi-hadoop-libraries-nar-${NIFI_VERSION}.nar" | sha1sum -c - \
 && echo "ce55ad74f2909dc11b2a6e916060cf6dbcce6423  nifi-hadoop-nar-${NIFI_VERSION}.nar" | sha1sum -c -
