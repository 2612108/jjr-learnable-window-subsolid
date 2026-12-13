# one low-priority process (13/12: six in parallel + training exhausted RAM and swap and froze the machine)
cd ~/paper15
NSHARD=1 SHARD=0 nice -n 15 ionice -c 3 ~/paper_fm/venv/bin/python src/prep_hu.py lidc_npy > logs/prep_npy_all.log 2>&1 && echo done > logs/prep_npy.done
