#!/bin/bash
# Vigia de teste nas duas placas: CSV a cada 2 s; para a unit se T>83°C, soma das placas > LIMITE_W (padrão 350 W) por 3 amostras seguidas, ou Xid novo no kernel.
# Desde 24/11: também BOMBA do water cooler (fan3 do nct6799) < BOMBA_MIN (600 rpm) por 3 amostras, ou CPU (k10temp Tctl) > CPU_MAX (90 °C). Grava sistema.csv.
D=${SAIDA:-$(dirname "$0")}; CSV=$D/gpus.csv; EV=$D/eventos.log; UNIT=${UNIT:?defina UNIT, a unit systemd do modelo}
echo "ts,idx,temp,power,sm_mhz,mem_mhz,fan,mem_used,util,throttle,pcie_gen" > $CSV
HW=$(grep -l "^nct6799$" /sys/class/hwmon/hwmon*/name 2>/dev/null | head -1 | xargs -r dirname); HK=$(grep -l "^k10temp$" /sys/class/hwmon/hwmon*/name 2>/dev/null | head -1 | xargs -r dirname)
echo "ts,bomba_rpm,cpu_c" > $D/sistema.csv
baixa=0; alto=0; inicio=$(date '+%Y-%m-%d %H:%M:%S')
while true; do
  L=$(nvidia-smi --query-gpu=timestamp,index,temperature.gpu,power.draw,clocks.sm,clocks.mem,fan.speed,memory.used,utilization.gpu,clocks_event_reasons.active,pcie.link.gen.current --format=csv,noheader,nounits)
  echo "$L" >> $CSV
  tmax=$(echo "$L" | awk -F', ' '{if($3>m)m=$3}END{print m+0}')
  soma=$(echo "$L" | awk -F', ' '{s+=$4}END{printf "%d", s}')
  motivo=""
  [ "$tmax" -gt 83 ] && motivo="temperatura ${tmax}C"
  if [ "$soma" -gt "${LIMITE_W:-350}" ]; then alto=$((alto+1)); else alto=0; fi
  [ $alto -ge 3 ] && motivo="soma ${soma}W por 3 amostras"
  bomba=$( [ -n "$HW" ] && cat $HW/fan3_input 2>/dev/null || echo -1 ); cpu=$( [ -n "$HK" ] && awk '{printf "%d", $1/1000}' $HK/temp1_input 2>/dev/null || echo -1 )
  echo "$(date +%T),$bomba,$cpu" >> $D/sistema.csv
  if [ "$bomba" -ge 0 ] && [ "$bomba" -lt "${BOMBA_MIN:-600}" ]; then baixa=$((baixa+1)); else baixa=0; fi
  [ $baixa -ge 3 ] && motivo="BOMBA do water cooler a ${bomba} rpm por 3 amostras"
  [ "$cpu" -gt "${CPU_MAX:-90}" ] && motivo="CPU ${cpu}C"
  journalctl -k --since "$inicio" --no-pager 2>/dev/null | grep -q 'NVRM: Xid' && motivo="Xid no kernel"
  if [ -n "$motivo" ]; then echo "$(date +%T) PARADA: $motivo" | tee -a $EV; systemctl --user stop $UNIT; fi
  sleep 2
done
