document.addEventListener(
  'click',
  e => {
    if (travel && e.target.id !== 'halt') e.stopPropagation();
    else if (e.target.closest('button') && !B) chime(420);
  },
  true
);
window.addEventListener('resize', resize);
init19();
if (!B) settleLegacyTraining();
survey();
hud();
resize();
save();
// Called by the title screen (ui/295-shell.js) when the player continues the campaign.
function enterCampaign() {
  if (S.intro) restart();
  else if (B) showBattle();
  else if (S.end) ending();
  else if (S.escort22) escortMenu22();
  else if (S.attack !== -1) briefing(0);
  else checkLoss();
}
shellBoot();
Juice.start();
requestAnimationFrame(animate);
