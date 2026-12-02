#!/bin/bash
for i in $(seq 1 120); do curl -s -m 600 "https://gea.esac.esa.int/tap-server/tap/sync" --data-urlencode "REQUEST=doQuery" --data-urlencode "LANG=ADQL" --data-urlencode "FORMAT=csv" --data-urlencode "QUERY=$1" -o $2; head -c 300 $2|grep -q "SERVICE ERROR\|<html" && { sleep 30; continue; }; break; done
