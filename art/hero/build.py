"""python -B hero/build.py [id…] — собрать листы главных героев и обликов их веток (looks.py). Без id собирает всех"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import branch, looks
if __name__ == '__main__':
    branch.HERE = branch.ART / 'hero'
    for d in ('sheets', 'idle64', 'parts'): (branch.HERE / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(8) as ex:
        for i, cut in ex.map(branch.make, [('hero', i) for i, U in enumerate(looks.ALL) if not sys.argv[1:] or U.id in sys.argv[1:]]): print(i, 'обрезано кадров:', cut)
