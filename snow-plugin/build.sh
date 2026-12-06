#!/bin/sh
# Build against the installed PowerNukkitX 3.x JAR with a Java 21 JDK.
set -eu
if [ "$#" -ne 1 ]; then printf 'Usage: %s /path/to/powernukkitx.jar\n' "$0" >&2; exit 2; fi
pnx=$(realpath "$1")
cd "$(dirname "$0")"
mkdir -p build/classes
javac --release 21 -cp "$pnx" -d build/classes src/main/java/pe/phoenix/snow/PhoenixSnow.java
jar --create --file build/PhoenixSnow.jar -C build/classes . -C src/main/resources .
