#!/bin/bash
prev=${EPOCHREALTIME/./}
beat=$SECONDS
echo "$(date +%T) clock watcher started"
while true; do
  now=${EPOCHREALTIME/./}
  if [ "$now" -lt "$prev" ]; then
    echo "$(date +%T.%3N) CLOCK WENT BACKWARD by $(( (prev-now)/1000 )) ms"
  elif [ $(( (now-prev)/1000 )) -gt 1000 ]; then
    echo "$(date +%T.%3N) PAUSE of $(( (now-prev)/1000 )) ms (sleep or stall)"
  fi
  if [ $((SECONDS-beat)) -ge 60 ]; then
    echo "$(date +%T) ok, still watching"; beat=$SECONDS
  fi
  prev=$now
  sleep 0.05
done
