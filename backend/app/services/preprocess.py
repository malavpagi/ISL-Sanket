from services.fix_missing import fix_missing
from services.jitter_removal import jit_remove
from services.normalization import normalize_main



def preprocess_frames(seq_buffer):
    return normalize_main(jit_remove(fix_missing(seq_buffer)))
