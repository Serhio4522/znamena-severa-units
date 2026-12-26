"""Критические удары веток главных героев: сами позы лежат рядом с обликами, в hero/looks.py"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'hero')]
from looks import CRIT as MOVES, KICK as KICKS
