# restart the CT volume job only when memory allows it (the job itself is limited to 4 GB and no swap); finished files are skipped
cd ~/paper15
while [ ! -f logs/prep_npy.done ]; do
  a=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
  if [ "$a" -ge 9 ] && ! pgrep -f "^[^ ]*python src/prep_hu.py" > /dev/null; then sh src/run_npy_lowmem.sh; fi
  sleep 300
done
