# one low-priority process (13/12: six in parallel + training exhausted RAM and swap and froze the machine)
# its own 4 GB limit (page cache included) and no swap, so that it cannot squeeze the training job
cd ~/paper15
export XDG_RUNTIME_DIR=/run/user/$(id -u)
NSHARD=1 SHARD=0 systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 nice -n 15 ionice -c 3 ~/paper_fm/venv/bin/python src/prep_hu.py lidc_npy > logs/prep_npy_all.log 2>&1 && echo done > logs/prep_npy.done
