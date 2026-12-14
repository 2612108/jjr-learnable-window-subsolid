# bài 15 GPU queue, part 2 (Amendment 1 order): RetinaNet 3D A0, A1 (seed 0), then YOLO11n seeds 1-2, arms A0-A3. Each training is
# followed by whole-volume detection. Safe to restart: finished steps are skipped, interrupted trainings resume. Stops at the first failure.
cd ~/paper15
fail() { echo "$(date) FAILED $1" >> logs/queue.log; exit 1; }
gpu_busy() { [ -n "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; }
for arm in A0 A1; do
  run=${arm}_retina_s0
  while gpu_busy; do sleep 60; done
  if [ ! -f runs/$run/run_info.json ]; then
    echo "$(date) $run training started" >> logs/queue.log
    ~/paper_fm/venv/bin/python src/train_retina.py train $arm 0 40000 128 64 4 >> logs/train_$run.log 2>&1 || fail "$run train"
  fi
  for s in lidc_val lidc_test nlst501; do
    [ -f data/cand/${run}_$s.csv ] || ~/paper_fm/venv/bin/python src/train_retina.py detect $arm 0 $s > logs/detect_${run}_$s.log 2>&1 || fail "$run detect $s"
  done
  echo "$(date) $run finished" >> logs/queue.log
done
for seed in 1 2; do for arm in A0 A1 A2 A3; do
  run=${arm}_11n_s$seed
  while gpu_busy; do sleep 60; done
  if [ ! -f runs/$run/run_info.json ]; then
    echo "$(date) $run training started" >> logs/queue.log
    ~/paper13/venv/bin/python src/train_yolo.py $arm 11n $seed >> logs/train_$run.log 2>&1 || fail "$run train"
  fi
  for s in lidc_val lidc_test nlst501; do
    [ -f data/cand/${run}_$s.csv ] || ~/paper13/venv/bin/python src/detect.py $run $s > logs/detect_${run}_$s.log 2>&1 || fail "$run detect $s"
  done
  echo "$(date) $run finished" >> logs/queue.log
done; done
echo done > logs/queue2.done
