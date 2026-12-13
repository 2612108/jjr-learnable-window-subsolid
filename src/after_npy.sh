# after the CT volumes are written: read-only integrity check of all HU data (one light process)
cd ~/paper15
until [ -f logs/prep_npy.done ]; do sleep 120; done
nice -n 15 ionice -c 3 ~/paper_fm/venv/bin/python src/check_data.py > logs/check_data.log 2>&1
