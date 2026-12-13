# restart the CT volume job only when memory allows it (the guard stops it at swap > 2.5 GB); finished files are skipped
cd ~/paper15
while [ ! -f logs/prep_npy.done ]; do
  a=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo); s=$(awk '/SwapTotal/{t=$2}/SwapFree/{f=$2}END{print int((t-f)/1024)}' /proc/meminfo)
  if [ "$a" -ge 9 ] && [ "$s" -lt 1500 ] && ! pgrep -f "^[^ ]*python src/prep_hu.py" > /dev/null; then sh src/run_npy_lowmem.sh; fi
  sleep 300
done
