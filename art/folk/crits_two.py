"""Вторая обычная атака (строка kick): коротко и без вспышек, примерно каждый четвёртый удар вбок.
Слабые бойцы бьют просто: пинок, тычок концом древка, толчок щитом. Сильные — ещё одним настоящим ударом: латной перчаткой или другим взмахом меча."""
import engine
from crits_ce import P, kick
from crits_pa import ride, calm, done
from kit import d
MOVES = {}
G = lambda h, q, n=9: (h[0] - d(q)[0] * n, h[1] - d(q)[1] * n)
def two(h, q, **k): return dict(hand=h, wa=q, off=G(h, q), **k)


def boot(u):
    """пинок сапогом: оружие остаётся там, где он его держит"""
    r = dict(hand=u.hand, wa=u.wa); f = lambda x, y, q, **k: dict(r, foot=(x, y, q), **k)
    return P(u, f(37, 54, 0, lean=-2, bob=1), f(42, 47, -8, lean=-5, bob=1), f(43, 44, -14, lean=-8, bob=1), f(55, 44, -22, lean=-6, dx=1), f(68, 43, -34, lean=-9, dx=3), f(67, 44, -32, lean=-8, dx=3), f(46, 50, -6, lean=-4, dx=1), {})
def butt(u):
    """тычок задним концом древка"""
    return P(u, two((44, 32), -20, behind=True, bob=1), two((35, 30), -70, behind=True, lean=-6, dx=-2), two((31, 31), -84, behind=True, lean=-9, dx=-4, bob=1, stride=-.3), two((42, 33), -88, behind=True, lean=4, dx=4, stride=.5), two((52, 34), -90, behind=True, lean=13, dx=11, stride=.9, mouth=1), two((51, 34), -90, behind=True, lean=11, dx=10, stride=.8), two((46, 33), -40, behind=True, lean=3, dx=4, stride=.3), {})
def shove(u):
    """толчок щитом"""
    b = dict(hand=(42, 45), wa=60)
    return P(u, dict(b, off=(17, 41), oa=-5, lean=-3), dict(b, off=(15, 39), oa=-10, lean=-8, dx=-3, bob=1), dict(b, off=(14, 38), oa=-12, lean=-11, dx=-5, bob=2, stride=-.4), dict(b, off=(34, 37), lean=5, dx=5, stride=.5), dict(b, off=(52, 35), oa=8, lean=15, dx=13, bob=1, stride=1, mouth=1), dict(b, off=(50, 36), oa=6, lean=13, dx=12, bob=1, stride=.9), dict(b, off=(29, 39), lean=4, dx=5, stride=.4), {})
def fist(u):
    """свободной рукой в челюсть; у Святого воителя кулак железный"""
    b = dict(hand=(40, 42), wa=getattr(u, 'wa', 20) if abs(u.wa) < 60 else 30)
    return P(u, dict(b, off=(12, 38), lean=-3), dict(b, off=(8, 33), lean=-9, dx=-3, bob=1), dict(b, off=(5, 31), lean=-13, dx=-5, bob=2, stride=-.4), dict(b, off=(33, 30), lean=5, dx=5, stride=.5), dict(b, off=(61, 27), lean=15, dx=11, bob=1, stride=.9, mouth=1), dict(b, off=(59, 28), lean=13, dx=10, bob=1, stride=.8), dict(b, off=(28, 38), lean=3, dx=4, stride=.3), {})
def backhand(u):
    """второй взмах меча: наотмашь снизу вверх"""
    w = max(0, getattr(u, 'wlen', 30) - 31)      # длинный меч бьёт с большего расстояния
    return P(u, dict(hand=(44, 44), wa=120, lean=3, bob=1), dict(hand=(32, 47), wa=200, lean=8, bob=3, dx=-2, behind=True), dict(hand=(24, 45), wa=236, lean=11, bob=4, dx=-4, behind=True, stride=-.3), dict(hand=(46, 46), wa=130, lean=7, bob=2, dx=5, smear=(226, 130), stride=.5),
             dict(hand=(57, 30), wa=62, lean=2, dx=11 - w * 1.6, smear=(170, 62), stride=.9, mouth=1), dict(hand=(53, 16), wa=14, lean=-4, dx=10 - w * 1.2, away=True, smear=(90, 16), stride=.7), dict(hand=(50, 30), wa=16, dx=4, stride=.3), {})
def sweep(u):
    """двуручная булава: взмах от бедра поперёк, снизу вверх"""
    import arms
    return arms.gripped(u, P(u, dict(hand=(42, 40), wa=214, lean=4, bob=2, behind=True), dict(hand=(33, 39), wa=236, lean=8, bob=3, dx=-3, behind=True), dict(hand=(28, 38), wa=248, lean=11, bob=4, dx=-5, behind=True, stride=-.4), dict(hand=(42, 37), wa=150, lean=8, bob=2, dx=1, smear=(244, 150), stride=.5),
             dict(hand=(48, 34), wa=78, lean=5, bob=1, dx=5, smear=(176, 76), stride=.9, mouth=1), dict(hand=(49, 28), wa=50, lean=0, dx=4, smear=(110, 50), stride=.8, mouth=1), dict(hand=(48, 36), wa=36, dx=2, stride=.3), {}), 11)
def ram(u):
    """Таранщик: короткий удар рогами"""
    b = dict(hand=u.hand, wa=u.wa)
    return P(u, dict(b, lean=-6, bob=1, headx=-2), dict(b, lean=-12, bob=2, dx=-4, headx=-3), dict(b, lean=-15, bob=2, dx=-5, headx=-4, stride=-.4), dict(b, lean=10, dx=5, headx=3, stride=.6), dict(b, lean=27, dx=14, headx=6, bob=2, stride=1, mouth=1), dict(b, lean=24, dx=13, headx=5, bob=2, stride=.9), dict(b, lean=8, dx=5, stride=.4), {})
def slash(u):
    """конник: сабля наотмашь, снизу вверх через шею коня"""
    ks = [ride(u, hand=(42, 44), wa=130, lean=2), ride(u, hand=(28, 46), wa=214, lean=6, bob=1, behind=True), ride(u, hand=(22, 42), wa=240, lean=7, bob=1, dx=-3, behind=True), ride(u, hand=(48, 46), wa=130, lean=9, dx=3, steed=dict(legs='tuck')),
          ride(u, hand=(58, 28), wa=62, lean=8, dx=8, dy=-2, mouth=1, steed=dict(legs='out'), arcs=[('steel', 40, 34, 40, 190, 64, 9)]), ride(u, hand=(54, 14), wa=20, lean=1, dx=7, away=True), calm(u, ride(u, hand=(52, 26), wa=20), .4), ride(u)]
    return done(u, ks, 4)


KICKS = {}
for f, ids in ((boot, 'op_opolchenets op_pikinyor op_tyuremshchik op_palach op_knyazhiy_znamenosets ce_poslushnik ce_zvonar ce_okhotnik_na_vedm'), (butt, 'op_kopeyshchik op_alebardist op_berdyshnik op_master_pik op_znamenosets ce_lekar'), (shove, 'op_strazhnik op_griden op_shchitnik op_bastion ce_paladin ce_zashchitnik_very'),
               (fist, 'op_sotnik op_verkhovnyy_palach ce_svyatoy_voitel'), (backhand, 'op_gvardeets op_knyazhiy_griden op_latnik ce_rytsar_ordena'), (sweep, 'ce_magistr_ordena'), (ram, 'op_taranshchik'), (slash, 'pa_kochevnik pa_likhach pa_sabelnik pa_burya_stepi')):
    for i in ids.split(): KICKS[i] = (f, engine.HIT)


# ---------------- стрелки
def snake(u):
    """Гадюка: снимает живую змею с плеч, приседает и спускает её на землю; дальше змея ползёт сама (рисует страница и игра)"""
    b = dict(hand=(54, 38), wa=90, snake_=1); o = dict(b, loosed=2)
    return P(u, dict(b, off=(18, 34), lean=-3, bob=1), dict(o, off=(26, 34), lean=-1, bob=2), dict(o, off=(38, 44), lean=9, bob=6, dx=3, stride=.5, headx=1), dict(o, off=(44, 53), lean=16, bob=10, dx=5, stride=.9, headx=2), dict(o, off=(46, 53), lean=17, bob=11, dx=5, stride=.9, headx=2, mouth=1), dict(o, off=(46, 48), lean=13, bob=8, dx=4, stride=.8, headx=2), dict(o, off=(28, 44), lean=4, bob=3, dx=1, stride=.3), dict(loosed=1))
KICKS['gadyuka'] = (snake, 4)
