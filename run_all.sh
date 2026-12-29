#!/bin/bash
# Runs every simulation, one after the other. If something stops it, start it again and it carries on.
cd "$(dirname "$0")"
./run.sh
./run.sh 0.7
