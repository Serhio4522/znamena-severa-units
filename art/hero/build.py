"""python -B hero/build.py — собрать листы четырёх героев (в «Тест способностей» они пока не входят: у них нет своих способностей)"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import branch, importlib
if __name__ == '__main__':
    branch.HERE = branch.ART / 'hero'
    for d in ('sheets', 'idle64', 'parts'): (branch.HERE / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for i, cut in ex.map(branch.make, [('hero', i) for i in range(4)]): print(i, 'обрезано кадров:', cut)
