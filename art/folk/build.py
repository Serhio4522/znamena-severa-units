"""python -B folk/build.py [id бойцов] — собрать листы бойцов страниц 4–7 для «Теста способностей»"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import branch, folk
if __name__ == '__main__':
    for d in ('sheets', 'parts', 'arrows'): (branch.ART / 'folk' / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(7) as ex:
        for i, cut in ex.map(branch.make, [('folk', i) for i, U in enumerate(folk.ALL) if not sys.argv[1:] or U.id in sys.argv[1:]]): cut and print(i, 'обрезано кадров:', cut)
