"""Степные кони: масти и упряжь девяти всадников Пастуха. Сам конь в ../horse.py"""
import horse

LOOK = dict(
    pa_kochevnik=dict(blaze='linen', sock='linen', trim='dgold'),
    pa_konnyy_luchnik=dict(sock='linen', trim='gold'),
    pa_nalyotchik=dict(blaze='white', trim='gold', eye='amber'),
    pa_arkanshchik=dict(trim='gold', blaze='linen'),
    pa_konnyy_zagonshchik=dict(trim='silver'),
    pa_master_arkana=dict(trim='gold', plate='dgold', plume='aqua', eye='ice'),
    pa_likhach=dict(blaze='white', sock='white', trim='gold'),
    pa_sabelnik=dict(trim='gold', plate='steel', blaze='linen'),
    pa_burya_stepi=dict(trim='gold', plate='gold', eye='ruby', plume='red'))
DRAW = {}


def horse_rig(a, p, u):
    if u.id not in DRAW:
        c, m, t = u.steed; DRAW[u.id] = horse.steed(c, m, 'wine' if t == 'gold' else t, **LOOK.get(u.id, {}))
    DRAW[u.id](a, p, u)
