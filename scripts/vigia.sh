#!/bin/bash
# Vigia de teste nas duas placas: CSV a cada 2 s; para a unit se T>83°C, soma das placas > LIMITE_W (padrão 350 W) por 3 amostras seguidas, ou Xid novo no kernel.
D=${SAIDA:-$(dirname "$0")}; CSV=$D/gpus.csv; EV=$D/eventos.log; UNIT=${UNIT:-signal2-strata-soneca}
echo "ts,idx,temp,power,sm_mhz,mem_mhz,fan,mem_used,util,throttle,pcie_gen" > $CSV
alto=0; inicio=$(date '+%Y-%m-%d %H:%M:%S')
while true; do
  L=$(nvidia-smi --query-gpu=timestamp,index,temperature.gpu,power.draw,clocks.sm,clocks.mem,fan.speed,memory.used,utilization.gpu,clocks_event_reasons.active,pcie.link.gen.current --format=csv,noheader,nounits)
  echo "$L" >> $CSV
  tmax=$(echo "$L" | awk -F', ' '{if($3>m)m=$3}END{print m+0}')
  soma=$(echo "$L" | awk -F', ' '{s+=$4}END{printf "%d", s}')
  motivo=""
  [ "$tmax" -gt 83 ] && motivo="temperatura ${tmax}C"
  if [ "$soma" -gt "${LIMITE_W:-350}" ]; then alto=$((alto+1)); else alto=0; fi
  [ $alto -ge 3 ] && motivo="soma ${soma}W por 3 amostras"
  journalctl -k --since "$inicio" --no-pager 2>/dev/null | grep -q 'NVRM: Xid' && motivo="Xid no kernel"
  if [ -n "$motivo" ]; then echo "$(date +%T) PARADA: $motivo" | tee -a $EV; systemctl --user stop $UNIT; fi
  sleep 2
done
