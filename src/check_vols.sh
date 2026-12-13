# after the volume job ends: check the scoring volumes one by one (one process, low priority); result in logs/check_data.log
cd ~/paper15
while pgrep -fx "$HOME/paper_fm/venv/bin/python src/prep_hu.py lidc_npy" > /dev/null; do sleep 60; done
nice -n 15 ~/paper_fm/venv/bin/python src/check_data.py > logs/check_data.log 2>&1
