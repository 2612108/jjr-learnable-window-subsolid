#!/bin/sh
# bài 15 part 3 (protocol secondary 5): YOLO26n A0 and A1, seed 0. Starts after the bài 1 revision queue (user order 18/12).
cd ~/paper15
fail() { echo "$(date) FAILED $1" >> logs/queue.log; exit 1; }
while pgrep -f '^sh src/gpu_queue.sh' >/dev/null; do sleep 120; done
gpu_busy() { [ -n "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; }
for arm in A0 A1; do
  run=${arm}_26n_s0
  while gpu_busy; do sleep 60; done
  if [ ! -f runs/$run/run_info.json ]; then
    echo "$(date) $run training started" >> logs/queue.log
    ~/paper13/venv/bin/python src/train_yolo.py $arm 26n 0 >> logs/train_$run.log 2>&1 || fail "$run train"
  fi
  for s in lidc_val lidc_test nlst501; do
    [ -f data/cand/${run}_$s.csv ] || ~/paper13/venv/bin/python src/detect.py $run $s > logs/detect_${run}_$s.log 2>&1 || fail "$run detect $s"
  done
  echo "$(date) $run finished" >> logs/queue.log
done
echo done > logs/queue3.done
