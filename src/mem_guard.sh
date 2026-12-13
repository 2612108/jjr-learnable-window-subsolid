# stops ONLY the bài 15 volume job if available RAM < 3 GB or swap use > 3 GB (13/12 freeze); training is never touched
cd ~/paper15
while P=$(pgrep -fx "$HOME/paper_fm/venv/bin/python src/prep_hu.py lidc_npy"); [ -n "$P" ]; do
  set -- $(free -m | awk '/Mem/{a=$7}/Swap/{print a,$3}')
  if [ "$1" -lt 3000 ] || [ "$2" -gt 3000 ]; then kill $P; echo "$(date) volume job stopped: avail $1 MB swap $2 MB" >> logs/queue.log; exit; fi
  sleep 10
done
