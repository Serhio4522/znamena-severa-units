# Ветка Купца: облик каждого юнита. Правило 9: толстые — толще на вид, с бронёй — с бронёй.
# build: thin / normal / fat / vfat. hat: cap beret tophat feather hood fur circlet. style: long short vest robe.
def U(id, name, tier, line, skill_name, look, **kw):
    d = dict(id=id, name=name, tier=tier, line=line, skill_name=skill_name, look=look,
             build='normal', skin='#e8b48a', hair='#5a3a22', hairstyle='short', coat='#8a5a32', style='long',
             pants='#4a3a30', boots='#3a2418', acc=[], item=None, attack='swing', skill='coinflip')
    d.update(kw); return d

UNITS = [
 U('kupets', 'Купец', 0, 'Торговля', 'Сам себя кормит', 'Простой торговец в дорожном кафтане и шапке, кошель на поясе, ходит с палкой. Навык: подбрасывает и ловит монету.',
   hat='cap', hatc='#6b4a2e', beard='beard', hair='#6a4428', acc=['purse_belt'], item='cane', skill='coinflip'),
 U('torgovets', 'Торговец', 1, 'Торговля', 'Торг', 'Зелёный кафтан с золотыми пуговицами, берет, усы. Навык: весы, монета ложится на чашу.',
   hat='beret', hatc='#2f6b3a', coat='#3e7d48', trim='#d8b860', beard='mustache', acc=['purse_belt', 'buttons'], item='cane', skill='scale'),
 U('schetovod', 'Счетовод', 2, 'Торговля', 'Уход от налогов', 'Худой, лысеющий, в очках и коротком синем сюртуке, бьёт толстой книгой. Навык: стучит на счётах, монеты «уходят».',
   build='thin', hairstyle='bald', hair='#8a8a8a', coat='#4a5a7a', style='short', acc=['spectacles', 'buttons'], item='ledger', skill='abacus'),
 U('investor', 'Инвестор', 3, 'Торговля', 'Вложения', 'Цилиндр, синий сюртук с золотом, цепь, трость с золотым набалдашником. Навык: кладёт монету, вырастает стопка.',
   hat='tophat', hatc='#2a2a3a', hatc2='#c9a060', coat='#2e4a7a', trim='#c9a060', beard='mustache', acc=['chain', 'buttons'], item='cane_gold', skill='invest', effect_frame=5),
 U('glavny_investor', 'Главный инвестор', 4, 'Торговля', 'Доля в каждом деле', 'Полный, в фиолетовом с мехом, цилиндр, перстни, посох с камнем. Навык: дождь монет над отрядом.',
   build='fat', hat='tophat', hatc='#3a1f4a', hatc2='#e8b83a', coat='#5b2d7a', trim='#e8b83a', acc=['chain', 'fur_collar', 'rings'], item='staff_gold', skill='coinrain', effect_frame=3),
 U('lyubitel_stavok', 'Любитель ставок', 2, 'Ставки', 'Ставка', 'Красный жилет на белой рубахе, кепка, щетина, нож. Навык: бросает кости.',
   hat='cap', hatc='#3a3a3a', hair='#2a2020', beard='stubble', coat='#7a2e2e', style='vest', shirt='#e8e0c8', item='dagger', attack='stab', skill='dice', effect_frame=6),
 U('azartny_igrok', 'Азартный игрок', 3, 'Ставки', 'Крупная ставка', 'Красный кафтан с золотом, шляпа с пером, усы, кинжал. Навык: веер карт летит во врага.',
   hat='feather', hatc='#2a2030', hatc2='#e8b83a', feather='#d03030', beard='mustache', hair='#2a2020', coat='#a02828', trim='#e8b83a', acc=['buttons'], item='dagger', attack='stab', skill='cards', effect_frame=4),
 U('vezunchik', 'Везунчик', 1, 'Удача', 'Удача', 'Худой рыжий парень в короткой зелёной куртке, дерётся кулаками. Навык: над головой появляется клевер.',
   build='thin', hair='#c0622a', coat='#6a8a3a', style='short', attack='punch', skill='luck'),
 U('perekupshchik', 'Перекупщик', 2, 'Удача', 'Ограниченное предложение', 'В капюшоне, с котомкой за спиной и дубинкой. Навык: достаёт из котомки редкое зелье.',
   hat='hood', hatc='#5a4a3a', coat='#6a5a48', style='short', acc=['backpack'], item='club', skill='offer', effect_frame=5),
 U('schastlivchik', 'Счастливчик', 3, 'Удача', 'Большая удача', 'Франт: шляпа с белым пером, голубой кафтан, плащ, шпага. Навык: золотые звёзды кружат вокруг.',
   hat='feather', hatc='#2e5e8a', hatc2='#e8b83a', feather='#f4f0e6', coat='#3a7ab0', trim='#e8b83a', acc=['buttons', 'cape'], capec='#2a6a6a', item='rapier', attack='stab', skill='bigluck'),
 U('glava_gildii', 'Глава гильдии', 4, 'Удача', 'Редкий товар', 'Седой с длинной бородой, меховая шапка, красный кафтан с мехом и цепью, посох. Навык: поднимает сияющий камень.',
   hat='fur', hatc='#6a4a2a', hatc2='#8a2a2a', hair='#c8c8c8', beard='long', coat='#8a2a2a', trim='#e8b83a', acc=['fur_collar', 'chain'], item='staff_gold', skill='rare'),
 U('bogach', 'Богач', 1, 'Богатство', 'Тугой кошель', 'Полный, меховая шапка и воротник, большой кошель на поясе, трость. Навык: золото окутывает его как броня.',
   build='fat', hat='fur', hatc='#7a5a3a', hatc2='#3a6a5a', coat='#3a6a5a', trim='#e8b83a', acc=['fur_collar', 'chain', 'bigpurse'], item='cane_gold', skill='goldarmor'),
 U('podkupshchik', 'Подкупщик', 2, 'Богатство', 'Подкуп', 'Тёмный капюшон и плащ, в руке кошель, который он бросает. Навык: кошель по дуге летит врагу.',
   hat='hood', hatc='#2e4a3a', coat='#3a4a3a', style='short', acc=['cape'], capec='#24382e', item='pouch', attack='throw', skill='bribe', effect_frame=7),
 U('tayny_sovetnik', 'Тайный советник', 4, 'Богатство', 'Измена', 'Чёрная мантия с фиолетовой каймой, капюшон, кинжал, свиток. Навык: шепчет, фиолетовый морок ползёт к врагу.',
   hat='hood', hatc='#2a2030', coat='#2a2030', trim='#7a3aa0', style='robe', item='dagger', attack='stab', skill='treason'),
 U('tolstosum', 'Толстосум', 2, 'Богатство', 'Золотая рука', 'Толстый, в жёлтом кафтане, берет, цепь и перстни, бьёт кулаком. Навык: удар кулаком с золотыми искрами.',
   build='fat', hat='beret', hatc='#7a5a2a', coat='#b08030', trim='#6a3a1a', beard='mustache', acc=['rings', 'chain'], attack='punch', skill='goldhand'),
 U('denezhny_meshok', 'Денежный мешок', 3, 'Богатство', 'Золотой удар', 'Очень толстый, в шапке и кафтане, бьёт огромным мешком с золотом. Навык: удар мешком, монеты разлетаются.',
   build='vfat', hat='cap', hatc='#5a3a1a', coat='#8a6a2a', beard='beard', acc=['fur_collar'], furc='#a08060', item='bigsack', attack='slam', skill='goldstrike'),
 U('zolotoy_baron', 'Золотой барон', 4, 'Богатство', 'Золотой кулак', 'Очень толстый, золотой обруч, кираса под красным кафтаном с мехом, золотая перчатка. Навык: заряжает кулак, удар с золотой волной.',
   build='vfat', hat='circlet', hair='#3a2a20', beard='beard', coat='#6a1a1a', trim='#e8b83a', acc=['fur_collar', 'chain', 'breastplate'], item='gauntlet', attack='punch', skill='goldfist'),
]
