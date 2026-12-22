import fs from 'fs';
const U=JSON.parse(fs.readFileSync('units.json'));
const rr=JSON.parse(fs.readFileSync('rr.json'));const slot=JSON.parse(fs.readFileSync('slot.json'));
const sc={};for(const t in rr)for(const [k,v] of rr[t])sc[k]={rr:Math.round(v*100)};for(const t in slot)for(const [k,v] of slot[t])(sc[k]??={}).slot=Math.round(v*100);
const P={};for(const l of fs.readFileSync('paths.tsv','utf8').split('\n')){const [t,id,n,g,x,w,a,b,p]=l.split('\t');P[id]={g,x,p}}
const roleName=['Рыцарь','Архиеп.','Дух','Егерь'];
const enemyOnly=new Set(['bandit','wolf','hunter','warlock','lord','dead','spirit','wight','raider','merc','marks','acolyte','rKnight','rPriest','rShade','rWoods','hydra','titan','frostwyrm','emberwyrm']);
let out='| id | Имя | Т | Линия | ОЗ | Атк | Брон | Обер | Бест% | Ин | Ход | Дальн | Урон | Умение | м/д | Найм | Мин. путь (золото/опыт) | Повышения (цель/опыт/цена) | RR | Slot |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n';
for(const u of U){
  const line=u.role!==''?roleName[u.role]+(u.lead?' (герой)':' (соперник)'):enemyOnly.has(u.id)?'враг':'наёмник';
  const p=P[u.id];
  out+=`| ${u.id} | ${u.name} | ${u.tier} | ${line} | ${u.hp} | ${u.pow} | ${u.def} | ${u.ward} | ${u.phase||''} | ${u.ini} | ${u.pace} | ${u.range===99?'∞':u.range} | ${u.dmg} | ${u.skill} | ${u.wage} | ${u.cost} | ${p&&u.role===''&&!enemyOnly.has(u.id)?p.g+'/'+p.x:''} | ${u.next.replace(/ /g,', ')} | ${sc[u.id]?.rr??''} | ${sc[u.id]?.slot??''} |\n`;
}
fs.writeFileSync('units.md',out);
console.log(out.length);
