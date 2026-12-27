"""Критические удары Церкви: у каждого своя атака всем телом. MOVES: id -> (функция поз, кадр удара), до 10 кадров, 12 в секунду.
Кадр 2 — самый сильный замах: на нём игра замирает перед ударом. Что происходит у цели, рисует игра: scripts/crit.gd (строки ce_*) и scripts/holy.gd, картинки art/holy.py.
Поза 'crit' — без следа и искр движка, 'attack' — с огнём на знаке (judge) и светом на посохе."""
import engine, rig


def P(u, *ks, pose='crit'):
    """ks — чем кадр отличается от стойки"""
    r = rig.rest(u); out = []
    for i, k in enumerate(ks):
        q = dict(r); q.update(th=100, smear=None, pose=pose, shot=0, stride=0, k=1); q.update(k); q.update(hang=k.get('hang', q['wa'] if 'wa' in k else 180), f=i, t=i / 9); out.append(q)
    return out


def headbutt(u):
    """Послушник: посох за спину, откинулся и врезал лбом"""
    b = dict(hand=(38, 45), off=(13, 40), wa=-48, behind=True)
    return P(u, dict(b, lean=-8, bob=1, dx=-2), dict(b, lean=-17, bob=2, dx=-5, headx=-2), dict(b, lean=-24, bob=3, dx=-8, headx=-4, mouth=1, stride=-.4), dict(b, lean=8, dx=6, headx=3, stride=.6), dict(b, lean=33, dx=20, headx=8, bob=2, stride=1, off=(8, 34)), dict(b, lean=30, dx=19, headx=7, bob=3, stride=1, off=(8, 36)), dict(b, lean=12, dx=10, headx=2, bob=1, stride=.6), dict(lean=3, dx=3), {})
def kick(u):
    """Храмовник, второй вариант обычной атаки (строка kick): короткий пинок с места, без следа и вспышек"""
    b = dict(hand=(48, 37), wa=26)
    return P(u, dict(b, lean=-2, foot=(37, 54), bob=1), dict(b, lean=-5, foot=(42, 47, -8), bob=1), dict(b, lean=-7, foot=(43, 44, -14), bob=1), dict(b, lean=-6, foot=(54, 44, -22), dx=1), dict(b, lean=-9, foot=(68, 43, -34), dx=3), dict(b, lean=-8, foot=(67, 44, -32), dx=3), dict(b, lean=-4, foot=(46, 50, -6), dx=1), {})
def lowmace(u):
    """Храмовник: присел, увёл булаву назад к самой земле и врезал снизу вверх в подбородок"""
    return P(u, dict(hand=(45, 47), wa=158, lean=3, bob=2), dict(hand=(35, 51), wa=208, lean=8, bob=5, dx=-2, stride=-.3), dict(hand=(28, 52), wa=236, lean=12, bob=7, dx=-4, stride=-.4), dict(hand=(47, 51), wa=138, lean=8, bob=4, dx=5, smear=(226, 138), stride=.5), dict(hand=(56, 31), wa=60, lean=1, bob=-1, dx=10, smear=(165, 60), stride=.8, mouth=1), dict(hand=(53, 17), wa=18, lean=-6, bob=-2, dx=10, away=True, smear=(80, 20), stride=.7), dict(hand=(51, 21), wa=14, lean=-4, bob=-1, dx=7, away=True, stride=.4), dict(hand=(49, 34), wa=26, dx=3, bob=1), {})
def crosscut(u):
    """Рыцарь ордена: удар сверху вниз и сразу поперёк, выходит крест"""
    return P(u, dict(hand=(47, 26), wa=-10, lean=-3, bob=1), dict(hand=(42, 13), wa=-34, away=True, lean=-7, behind=True, dx=-2), dict(hand=(39, 8), wa=-56, away=True, lean=-11, behind=True, dx=-4, bob=2, off=(12, 40)), dict(hand=(50, 14), wa=24, lean=4, dx=5, smear=(-60, 24)), dict(hand=(51, 46), wa=128, lean=13, dx=10, bob=2, smear=(-6, 122), mouth=1, stride=.8), dict(hand=(24, 40), wa=-96, lean=2, dx=8, bob=1, stride=.6, off=(9, 44)), dict(hand=(27, 35), wa=-84, lean=-6, dx=6, stride=.4, off=(9, 44)),
             dict(hand=(54, 37), wa=92, lean=11, dx=12, bob=1, smear=(-20, 88), mouth=1, stride=.9), dict(hand=(50, 42), wa=116, lean=8, dx=9, stride=.6), {})
def bash(u):
    """Паладин: щит к груди, шаг и удар всем щитом вперёд"""
    return P(u, dict(off=(17, 41), oa=-6, lean=-4, hand=(45, 45), wa=24), dict(off=(16, 38), oa=-14, lean=-9, dx=-3, bob=1, hand=(44, 46), wa=40), dict(off=(15, 36), oa=-20, lean=-14, dx=-7, bob=3, hand=(41, 47), wa=60, stride=-.5, mouth=1), dict(off=(36, 37), oa=2, lean=6, dx=6, hand=(38, 45), wa=70, stride=.5), dict(off=(56, 33), oa=12, lean=17, dx=17, bob=1, hand=(36, 44), wa=-120, behind=True, stride=1, mouth=1), dict(off=(56, 34), oa=14, lean=16, dx=17, bob=2, hand=(36, 44), wa=-120, behind=True, stride=1), dict(off=(38, 38), oa=6, lean=8, dx=10, hand=(42, 44), wa=-60, behind=True, stride=.6), dict(off=(22, 42), lean=3, dx=4), {})
def leap(u):
    """Святой воитель: крылья света, прыжок и палаш сверху вниз двумя руками"""
    up = lambda x, y, wa, **k: dict(hand=(x, y), wa=wa, off=(x - rig.d(wa)[0] * 9, y - rig.d(wa)[1] * 9), away=True, **k)
    return P(u, up(47, 30, -30, lean=-3, bob=3), up(37, 12, -40, lean=-6, bob=5, light=.3, behind=True), up(33, 7, -58, lean=-9, bob=6, light=.7, dx=-4, behind=True, stride=-.4), up(35, 6, -62, lean=-4, dy=-9, dx=4, bob=-1, light=1, behind=True, stride=.5), up(37, 7, -56, lean=6, dy=-13, dx=9, bob=-1, light=1, behind=True, stride=.7),
             dict(hand=(48, 43), wa=112, off=(39, 40), lean=17, dx=14, bob=5, light=.9, smear=(-30, 108), stride=1), dict(hand=(48, 44), wa=113, off=(39, 41), lean=17, dx=14, bob=6, light=.6, stride=1), dict(hand=(48, 43), wa=106, off=(39, 41), lean=12, dx=11, bob=4, light=.3, stride=.7), dict(hand=(48, 38), wa=20, off=(42, 46), lean=4, dx=5, bob=1), {})
def rise(u):
    """Защитник веры: прикрылся щитом, булава за спиной у земли; широкий шаг с разворотом корпуса, и булава выходит из-под щита снизу вверх"""
    return P(u, dict(off=(20, 40), hand=(44, 48), wa=168, lean=2, bob=2), dict(off=(30, 38), oa=2, hand=(27, 50), wa=226, lean=6, bob=4, dx=-3, stride=-.5, behind=True), dict(off=(37, 38), oa=4, hand=(20, 49), wa=246, lean=10, bob=6, dx=-6, stride=-.8, behind=True), dict(off=(32, 38), oa=2, hand=(44, 53), wa=150, lean=14, bob=5, dx=8, smear=(236, 150), stride=.8),
             dict(off=(19, 38), oa=-6, hand=(58, 32), wa=58, lean=12, bob=2, dx=12, smear=(172, 58), stride=1.1, mouth=1), dict(off=(14, 37), oa=-10, hand=(57, 17), wa=26, lean=4, bob=1, dx=18, away=True, smear=(84, 28), stride=1.1, mouth=1), dict(off=(15, 38), oa=-8, hand=(54, 20), wa=20, lean=2, bob=1, dx=15, away=True, stride=.8), dict(off=(18, 41), hand=(49, 36), wa=34, lean=1, dx=6, bob=1, stride=.3), {})
def verdict(u):
    """Магистр ордена: волочит булаву по земле за спиной, проносит её полным кругом над головой и вбивает в землю"""
    import arms
    ks = P(u, dict(hand=(40, 40), wa=214, lean=5, bob=2, behind=True), dict(hand=(32, 38), wa=236, lean=9, bob=4, dx=-3, behind=True, stride=-.4), dict(hand=(28, 37), wa=244, lean=12, bob=5, dx=-5, behind=True, stride=-.8, mouth=1), dict(hand=(28, 19), wa=296, lean=-9, bob=1, dx=-1, dy=-2, behind=True, away=True, smear=(244, 298)),
           dict(hand=(43, 12), wa=352, lean=-3, dx=4, dy=-3, away=True, smear=(290, 354), stride=.5, mouth=1), dict(hand=(47, 36), wa=82, lean=17, dx=6, bob=4, smear=(-14, 82), stride=1.1, mouth=1), dict(hand=(47, 36), wa=84, lean=18, dx=6, bob=6, stride=1.1, mouth=1), dict(hand=(47, 36), wa=83, lean=16, dx=5, bob=5, stride=1), dict(hand=(47, 41), wa=58, lean=6, dx=3, bob=2, stride=.4), {})
    return arms.gripped(u, ks, 11)
def staked(u):
    """Охотник на ведьм: саблей отбил в сторону, левой вогнал серебряный кол"""
    s = dict(stake=1)
    return P(u, dict(hand=(51, 36), wa=60, lean=2, dx=2), dict(s, hand=(48, 28), wa=-8, off=(12, 36), oa=20, lean=-6, smear=(80, 0)), dict(s, hand=(46, 24), wa=-34, off=(9, 27), oa=62, lean=-14, dx=-6, bob=2, stride=-.5, mouth=1), dict(s, hand=(40, 42), wa=-70, behind=True, off=(34, 33), oa=84, lean=6, dx=7, stride=.6), dict(s, hand=(36, 42), wa=-84, behind=True, off=(60, 35), oa=96, lean=20, dx=18, bob=2, stride=1, mouth=1), dict(s, hand=(36, 43), wa=-84, behind=True, off=(60, 36), oa=98, lean=20, dx=18, bob=2.6, stride=1), dict(hand=(43, 42), wa=-40, behind=True, off=(38, 38), lean=9, dx=11, stride=.7), dict(off=(20, 42), lean=3, dx=4), {})
def pyre(u):
    """Инквизитор: поднял крест, вонзил его в землю, и вокруг врага смыкается кольцо огня"""
    o = dict(open_=1, off=(12, 36))
    return P(u, dict(o, open_=.5, hand=(48, 34), wa=4, fire=.3), dict(o, hand=(47, 22), wa=0, lean=-4, bob=-1, fire=.8), dict(o, hand=(47, 14), wa=-2, lean=-7, bob=-2, fire=1.3, away=True, mouth=1), dict(o, hand=(47, 12), wa=-2, lean=-7, bob=-2.4, fire=1.4, away=True, mouth=1), dict(o, hand=(51, 36), wa=5, lean=5, bob=3, fire=1.2, dx=2), dict(o, hand=(52, 44), wa=6, lean=8, bob=5, fire=1.5, dx=3, mouth=1), dict(o, hand=(52, 44), wa=6, lean=8, bob=5, fire=1.2, dx=3, mouth=1), dict(o, hand=(51, 42), wa=8, lean=5, bob=3, fire=.8, dx=2), dict(o, open_=.5, hand=(48, 42), wa=11, bob=1, fire=.3), {}, pose='attack')
def firecross(u):
    """Великий инквизитор: низкий поклон, зачерпнул огонь у земли и поднял его посохом к небу: из земли встаёт горящий крест"""
    o = dict(open_=1)
    return P(u, dict(o, open_=.5, hand=(50, 42), wa=40, off=(13, 40), lean=3, bob=2, fire=.3), dict(o, hand=(51, 46), wa=74, off=(12, 38), lean=9, bob=5, fire=.8, dx=2), dict(o, hand=(51, 48), wa=94, off=(10, 36), lean=14, bob=7, fire=1.2, dx=3, mouth=1), dict(o, hand=(54, 38), wa=62, off=(10, 34), lean=6, bob=2, fire=1.3, dx=3), dict(o, hand=(52, 27), wa=26, off=(8, 28), lean=-3, bob=-1, fire=1.3, away=True), dict(o, hand=(48, 23), wa=4, off=(5, 22), lean=-7, bob=-2, fire=1.3, away=True, mouth=1), dict(o, hand=(48, 22), wa=3, off=(5, 21), lean=-7, bob=-2, fire=1.2, away=True, mouth=1), dict(o, hand=(48, 25), wa=5, off=(7, 26), lean=-4, fire=1, away=True), dict(o, open_=.5, hand=(47, 32), wa=8, off=(12, 38), fire=.4), {}, pose='attack')
def bagged(u):
    """Лекарь: раскрутил сумку со склянками и огрел ею по голове"""
    return P(u, dict(off=(12, 34), oa=20, lean=-3), dict(off=(7, 24), oa=110, lean=-8, bob=1, dx=-3), dict(off=(10, 13), oa=160, lean=-13, bob=2, dx=-6, stride=-.5, away=True, mouth=1), dict(off=(33, 6), oa=212, lean=4, dx=5, away=True, stride=.5), dict(off=(58, 27), oa=292, lean=18, dx=16, bob=1, stride=1, mouth=1), dict(off=(58, 34), oa=330, lean=18, dx=16, bob=2, stride=1), dict(off=(42, 42), oa=346, lean=9, dx=9, stride=.6), dict(off=(22, 44), oa=356, lean=3, dx=4), {})
def dawn(u):
    """Целитель: склонилась в молитве и раскрыла руки к небу: над врагом встаёт солнце"""
    return P(u, dict(hand=(44, 41), wa=4, off=(22, 42), lean=2, bob=2), dict(hand=(40, 42), wa=2, off=(27, 41), lean=6, bob=4, charge=.3), dict(hand=(39, 42), wa=0, off=(28, 41), lean=9, bob=6, charge=.6), dict(hand=(45, 28), wa=4, off=(16, 30), lean=0, bob=0, charge=.8), dict(hand=(49, 14), wa=8, off=(7, 20), lean=-6, bob=-2, dy=-2, charge=1, away=True, mouth=1), dict(hand=(50, 11), wa=12, off=(4, 15), lean=-8, bob=-2, dy=-4, charge=1.2, away=True, mouth=1), dict(hand=(50, 11), wa=12, off=(4, 15), lean=-8, bob=-2, dy=-4, charge=1, away=True, mouth=1), dict(hand=(49, 18), wa=9, off=(7, 24), lean=-4, dy=-2, charge=.6), dict(hand=(47, 32), wa=8, off=(12, 36), charge=.2), {}, pose='attack')
def summon(u):
    """Священник: крестит воздух посохом и зовёт архангела: рукой показывает, кого судить"""
    o = dict(open_=1, fire=0)
    return P(u, dict(o, open_=.5, hand=(47, 32), wa=4, off=(12, 38)), dict(o, hand=(47, 18), wa=-3, off=(11, 35), lean=-4, bob=-1, charge=.5, away=True), dict(o, hand=(46, 9), wa=-8, off=(10, 33), lean=-9, bob=-2, charge=1, away=True, mouth=1), dict(o, hand=(47, 8), wa=0, off=(10, 33), lean=-8, bob=-2, fire=1, charge=1.2, away=True, mouth=1), dict(o, hand=(52, 22), wa=30, off=(10, 34), lean=2, dx=2, fire=1, charge=1), dict(o, hand=(55, 32), wa=62, off=(10, 35), lean=10, dx=6, bob=1, fire=1, charge=1.2, stride=.6, mouth=1), dict(o, hand=(55, 33), wa=64, off=(10, 35), lean=10, dx=6, bob=1.5, fire=1, charge=.9, stride=.6, mouth=1), dict(o, hand=(52, 36), wa=44, off=(11, 37), lean=5, dx=3, charge=.4), dict(o, open_=.5, hand=(48, 40), wa=18), {}, pose='attack')
def rapture(u):
    """Святитель: поднимается над землёй с раскинутыми руками, к нему сходит серафим"""
    return P(u, dict(hand=(47, 34), wa=4, off=(14, 36), bob=2), dict(hand=(46, 24), wa=0, off=(13, 27), bob=4, lean=-2, charge=.5), dict(hand=(50, 16), wa=8, off=(7, 20), bob=0, dy=-4, lean=-5, charge=1, light=.25, mouth=1), dict(hand=(53, 17), wa=24, off=(3, 16), dy=-6, lean=-6, charge=1.2, light=.5, mouth=1), dict(hand=(54, 16), wa=30, off=(1, 13), dy=-8, lean=-6, charge=1.4, light=.7, mouth=1), dict(hand=(54, 15), wa=32, off=(1, 12), dy=-9, lean=-6, charge=1.6, light=.8, mouth=1), dict(hand=(54, 16), wa=30, off=(1, 13), dy=-8, lean=-5, charge=1.4, light=.7, mouth=1), dict(hand=(52, 18), wa=14, off=(5, 21), dy=-4, lean=-3, charge=.8, light=.4), dict(hand=(48, 34), wa=8, off=(12, 36), bob=2, charge=.2), {}, pose='attack')
def sowing(u):
    """Травник: прикопал грибницу и стукнул посохом: из-под врага лезет царь-гриб"""
    return P(u, dict(hand=(48, 38), wa=6, off=(24, 44), lean=5, bob=2), dict(hand=(47, 38), wa=2, off=(38, 53), lean=15, bob=6, dx=3), dict(hand=(47, 38), wa=0, off=(40, 56), lean=20, bob=8, dx=4), dict(hand=(48, 24), wa=0, off=(16, 36), lean=-3, bob=-1), dict(hand=(48, 16), wa=-2, off=(9, 24), lean=-7, bob=-2, away=True, mouth=1), dict(hand=(51, 43), wa=6, off=(7, 20), lean=5, bob=4, dx=2, mouth=1), dict(hand=(51, 43), wa=6, off=(6, 17), lean=5, bob=4, dx=2, mouth=1), dict(hand=(50, 41), wa=7, off=(8, 24), lean=3, bob=2), dict(hand=(48, 41), off=(12, 36), bob=1), {})
def uppercut(u):
    """Звонарь: колокольчик от самой земли снизу вверх под подбородок"""
    return P(u, dict(hand=(46, 45), wa=182, lean=3, bob=2), dict(hand=(38, 51), wa=214, lean=9, bob=5, dx=-2), dict(hand=(30, 53), wa=238, lean=14, bob=7, dx=-5, stride=-.4), dict(hand=(50, 50), wa=132, lean=8, bob=3, dx=7, smear=(220, 130), stride=.6), dict(hand=(57, 28), wa=56, lean=2, bob=-1, dx=13, smear=(170, 60), stride=1, mouth=1), dict(hand=(53, 13), wa=16, lean=-6, bob=-2, dx=13, away=True, smear=(90, 20), stride=.8, mouth=1), dict(hand=(50, 14), wa=8, lean=-5, dx=10, away=True, stride=.5), dict(hand=(49, 28), wa=60, dx=6, bob=1), dict(wa=140, hand=(48, 34), dx=2), {})
def ear(u):
    """Набатчик: суёт колокол врагу под нос и со всей силы бьёт колотушкой: звук сносит с ног"""
    h = (52, 37)
    return P(u, dict(hand=(49, 40), wa=8, off=(11, 32), oa=-30, mallet=1, lean=-2), dict(hand=(48, 38), wa=2, off=(6, 20), oa=-60, mallet=1, lean=-8, bob=1, dx=-2, ring_=-.4), dict(hand=(48, 37), wa=0, off=(4, 12), oa=-80, mallet=1, lean=-14, bob=3, dx=-5, ring_=-.6, mouth=1, stride=-.5), dict(hand=h, wa=8, off=(22, 7), oa=10, mallet=1, lean=2, dx=5, away=True, stride=.4), dict(hand=h, wa=10, off=(46, 13), oa=88, mallet=1, lean=11, dx=13, bob=1, ring_=2.2, away=True, stride=.9, mouth=1), dict(hand=h, wa=10, off=(45, 14), oa=84, mallet=1, lean=10, dx=13, bob=1.6, ring_=-1.8, away=True, stride=.9, mouth=1), dict(hand=h, wa=9, off=(32, 14), oa=40, mallet=1, lean=5, dx=9, ring_=1.4, away=True, stride=.6), dict(hand=(49, 40), wa=7, off=(16, 28), oa=0, mallet=1, dx=4, ring_=-.8), dict(ring_=.4, dx=1), {})
def skybell(u):
    """Мастер колоколов: раскачивает звон над головой, рвёт верёвку вниз, и с неба рушится большой колокол"""
    return P(u, dict(hand=(47, 32), wa=2, off=(18, 34), ring_=-.5), dict(hand=(46, 22), wa=-4, off=(12, 28), lean=-5, bob=-1, ring_=1, away=True), dict(hand=(45, 13), wa=-10, off=(9, 17), lean=-9, bob=-2, ring_=-1.6, away=True, mouth=1), dict(hand=(46, 12), wa=6, off=(11, 15), lean=-6, bob=-2, ring_=1.8, away=True, mouth=1), dict(hand=(45, 12), wa=-8, off=(9, 16), lean=-8, bob=-2, ring_=-1.8, away=True, mouth=1), dict(hand=(50, 33), wa=14, off=(33, 38), lean=7, bob=4, dx=3, ring_=1), dict(hand=(51, 45), wa=22, off=(35, 48), lean=14, bob=7, dx=5, ring_=2, mouth=1), dict(hand=(51, 44), wa=20, off=(34, 47), lean=12, bob=6, dx=5, ring_=-1.6), dict(hand=(49, 40), wa=12, off=(22, 44), lean=5, bob=2, dx=2, ring_=.8), {})
def highnote(u):
    """Певчий: набрал воздуха до пяток и взял самую высокую ноту на цыпочках"""
    s = dict(hand=(46, 45), wa=-4, long_note=1)
    return P(u, dict(s, off=(13, 38), lean=-3, long_note=.5, sing=.1), dict(s, off=(16, 36), lean=-8, bob=-1.4, sv=1.03, sing=.15), dict(s, off=(20, 38), lean=-13, bob=-2.4, sv=1.06, dx=-4, sing=.2), dict(s, off=(8, 26), lean=6, bob=0, dx=4, sing=.9, song_=1), dict(s, off=(3, 17), lean=4, bob=-3, dy=-3, dx=4, sing=1.2, song_=2.4), dict(s, off=(2, 13), lean=3, bob=-3, dy=-4, dx=4, sing=1.3, song_=4), dict(s, off=(2, 12), lean=3, bob=-3, dy=-4, dx=4, sing=1.2, song_=5), dict(s, off=(3, 16), lean=2, bob=-2, dy=-2, dx=3, sing=1.3, song_=6), dict(s, off=(10, 34), lean=1, sing=.4, song_=7, long_note=.5), {}, pose='attack')
def allsaints(u):
    """Регент хора: взмах посохом, за спиной встаёт хор всех святых и поёт вместе с ним"""
    s = dict(open_=1, fire=0, saints=1)
    return P(u, dict(s, open_=.5, hand=(47, 33), wa=2, off=(16, 40), choir=.2, sing=.1), dict(s, hand=(47, 20), wa=-6, off=(14, 36), lean=-5, bob=-1, choir=.5, sing=.15, away=True), dict(s, hand=(46, 11), wa=-14, off=(12, 33), lean=-10, bob=-2, sv=1.04, choir=.8, sing=.2, away=True), dict(s, hand=(53, 26), wa=36, off=(14, 37), lean=5, bob=1, dx=3, choir=1, sing=1, song_=1), dict(s, hand=(48, 15), wa=0, off=(11, 33), lean=-1, bob=-1, dx=2, choir=1, sing=.5, song_=2, away=True), dict(s, hand=(55, 31), wa=52, off=(13, 36), lean=9, bob=1, dx=5, choir=1, sing=1.2, song_=4), dict(s, hand=(55, 32), wa=54, off=(13, 36), lean=9, bob=1.4, dx=5, choir=1, sing=.7, song_=5), dict(s, hand=(55, 31), wa=50, off=(13, 36), lean=8, dx=5, choir=1, sing=1.2, song_=6), dict(s, open_=.5, hand=(49, 36), wa=16, choir=.5, sing=.4, song_=7), {}, pose='attack')


MOVES = {'ce_' + k: v for k, v in dict(
    poslushnik=(headbutt, 4), khramovnik=(lowmace, 4), rytsar_ordena=(crosscut, 4), paladin=(bash, 4), svyatoy_voitel=(leap, 5), zashchitnik_very=(rise, 4), magistr_ordena=(verdict, 5), okhotnik_na_vedm=(staked, 4), inkvizitor=(pyre, 5), velikiy_inkvizitor=(firecross, 5),
    lekar=(bagged, 4), tselitel=(dawn, 5), svyashchennik=(summon, 5), svyatitel=(rapture, 5), travnik=(sowing, 5), zvonar=(uppercut, 4), nabatchik=(ear, 4), master_kolokolov=(skybell, 6), pevchiy=(highnote, 5), regent_khora=(allsaints, 5)).items()}
# второй вариант обычного удара вбок, строка kick в листе: игра берёт её вместо attack_side примерно в каждом четвёртом ударе. Урон и кадр удара те же
KICKS = dict(ce_khramovnik=(kick, engine.HIT))
FX = dict(
    ce_magistr_ordena=dict(w=420, push=1.2, k=[['act', 0], ['wave', 0, 'wave_gold'], ['wave', 120, 'wave_dust'], ['quake', 0, 26], ['snd', -260, 'whirlwind*.6@.7'], ['snd', 0, 'stone_hit*1.1@.6+armor_hit@.6'], ['snd', 90, 'gold_heavy@.7'], ['snd', 200, 'shine*.7@.8']]),
    ce_master_kolokolov=dict(w=320, k=[['act', 0], ['wave', 0, 'wave_dust'], ['toll', 60, 2], ['quake', 0, 9], ['snd', 0, 'gold_heavy@.6+stone_hit*.5@.7'], ['snd', 260, 'gold_hit*.6@.7']]),
    ce_regent_khora=dict(w=360, k=[['act', 0], ['fx', 60, 'star_gold'], ['wave', 60, 'wave_gold'], ['fling', 60, 'shiver', 380], ['snd', -420, 'choir*.8'], ['snd', 60, 'gold_hit@.9'], ['snd', 130, 'gold_hit*.8@1.13'], ['snd', 200, 'gold_hit*.8@1.35']]))
