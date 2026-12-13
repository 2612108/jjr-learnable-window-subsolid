# bài 15 GPU queue, part 1 (Amendment 1 order): YOLO11n seed 0, arms A0-A3, each followed by whole-volume detection. Safe to restart:
# finished steps are skipped, an interrupted training resumes from last.pt. Stops at the first failure.
cd ~/paper15
fail() { echo "$(date) FAILED $1" >> logs/queue.log; exit 1; }
gpu_busy() { [ -n "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; }
for arm in A0 A1 A2 A3; do
  run=${arm}_11n_s0
  while gpu_busy; do sleep 60; done
  if [ ! -f runs/$run/run_info.json ]; then
    echo "$(date) $run training started" >> logs/queue.log
    ~/paper13/venv/bin/python src/train_yolo.py $arm 11n 0 >> logs/train_$run.log 2>&1 || fail "$run train"
  fi
  for s in lidc_val lidc_test nlst501; do
    [ -f data/cand/${run}_$s.csv ] || ~/paper13/venv/bin/python src/detect.py $run $s > logs/detect_${run}_$s.log 2>&1 || fail "$run detect $s"
  done
  echo "$(date) $run finished" >> logs/queue.log
done
echo done > logs/queue1.done
