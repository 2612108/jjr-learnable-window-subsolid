# bài 15 GPU queue, part 1 (Amendment 1 order): YOLO11n seed 0, arms A0-A3, each followed by whole-volume detection
cd ~/paper15
until [ -f logs/prep.done ]; do sleep 60; done
gpu_busy() { [ -n "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; }
for arm in A0 A1 A2 A3; do
  run=${arm}_11n_s0
  while gpu_busy; do sleep 60; done
  [ -f runs/$run/run_info.json ] || ~/paper13/venv/bin/python src/train_yolo.py $arm 11n 0 > logs/train_$run.log 2>&1
  for s in lidc_val lidc_test nlst501; do
    [ -f data/cand/${run}_$s.csv ] || ~/paper13/venv/bin/python src/detect.py $run $s > logs/detect_${run}_$s.log 2>&1
  done
  echo "$(date) $run finished" >> logs/queue.log
done
echo done > logs/queue1.done
