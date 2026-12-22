import assert from 'node:assert/strict';
import fs from 'node:fs';

export async function regression(page) {
  const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
  const reload = async () => {
    await page.reload({ waitUntil: 'load' });
    await page.evaluate(() => $('splash').click());
  };
  if (process.env.SEVERA_FIXTURES) {
    for (const name of ['state_start', 'state_battle', 'state_after_battle']) {
      const storage = JSON.parse(fs.readFileSync(process.env.SEVERA_FIXTURES + '/' + name + '.json'));
      await page.evaluate(raw => localStorage.setItem(key, raw), storage.zn_severa_campaign_5);
      await reload();
      assert.equal(await page.evaluate(() => hasCampaign()), true, name);
      await page.evaluate(() => titleContinue());
      assert.equal(await page.evaluate(() => !!B), !!JSON.parse(storage.zn_severa_campaign_5).B);
    }
  }
  for (const raw of ['{}', '{"S":null}', '{"S":{"army":[]}}', '{']) {
    await page.evaluate(value => localStorage.setItem(key, value), raw);
    await reload();
    assert.equal(await page.evaluate(() => S.intro && !B && localStorage.getItem(key + '_recovery')), raw);
  }
  await page.evaluate(() => {
    titleNew();
    draft.nick = 'Test';
    selectRole(3);
    launch();
    if (S.escort22) chooseEscort22(escortChoices22()[0]);
    hide();
    // Old settings must not bring the forecast or the camera shake back.
    Object.assign(SETTINGS, { preview: true, shake: 1 });
    setSetting('flashes', false);
    save();
    parseSaveCode(saveCode());
  });
  await reload();
  assert.equal(
    await page.evaluate(
      () => S.nick === 'Test' && !('preview' in SETTINGS) && !('shake' in SETTINGS) && !Juice.flashOn()
    ),
    true
  );
  await page.evaluate(() => {
    titleContinue();
    go(near[S.pos].find(i => S.chart[i] && route(i)));
    travel.ms = 30000;
  });
  await page.setViewport({ width: 915, height: 412, isMobile: true, hasTouch: true, isLandscape: true });
  await wait(300);
  assert.equal(await page.evaluate(() => !!travel && !!$('halt')), true);
  await page.evaluate(() => $('halt').click());
  assert.equal(await page.evaluate(() => !!travel), false);
  await page.setViewport({ width: 360, height: 640, isMobile: true, hasTouch: true });
  await page.evaluate(() => {
    hide();
    practice22(34);
  });
  await wait(250);
  assert.equal(
    await page.evaluate(() => !gameClock.paused && overlay.hidden && !document.querySelector('.outlookChip')),
    true
  );
  await page.evaluate(() => {
    juiceIntroEnd21(true);
    pauseGame();
    if (/Прогноз|Forecast|Прогноза/.test($('sheet').innerText)) throw Error('visible forecast');
    toTitle();
    titleContinue();
  });
  assert.equal(await page.evaluate(() => !!B && !gameClock.paused && !$('battle').hidden), true);
  await page.evaluate(() => {
    pauseGame();
    toTitle();
    beginNewCampaign();
    draft.nick = 'Next';
    selectRole(1);
    launch();
  });
  assert.equal(
    await page.evaluate(() => !B && $('battle').hidden && S.nick === 'Next' && !gameClock.paused),
    true
  );
  const coverage = await page.evaluate(() => {
    if (S.escort22) chooseEscort22(escortChoices22()[0]);
    hide();
    S.pos = 6;
    S.held[6] = true;
    S.steps = 12;
    SETTINGS.reducedMotion = true;
    const sizes = [];
    for (let i = 0; i < 6; i++) {
      northPanel();
      startNorth();
      sizes.push(B.foes.length);
      if (B.mode !== 'north' || !B.forecast) throw Error('missing north forecast');
      for (const f of B.foes) f.hp = 0;
      finish(true);
      hide();
    }
    takeNorthGuard();
    if (!S.army.some(u => u.id === 'northguard')) throw Error('missing reward');
    const sound = AUDIO.state();
    return {
      sizes,
      classes: Object.keys(jobs).length,
      passive: Object.keys(jobs).every(id => unitPassives(id).length > 0),
      audio: sound.ctx,
      decoded: sound.decoded
    };
  });
  console.log(coverage);
  assert.deepEqual(coverage.sizes, [3, 4, 4, 5, 6, 6]);
  assert.ok(coverage.passive);
  assert.equal(coverage.audio, 'running');
  assert.ok(coverage.decoded > 0);
  const campaign = await page.evaluate(() => {
    const results = [];
    for (const hard of [false, true]) {
      hide();
      S = fresh(hard, 0, 'Tester');
      init19();
      stash();
      survey();
      S.day = 99;
      S.steps = 0;
      checkLoss();
      if (S.end || S.day !== 100) throw Error('day limit');
      hide();
      S.attack = -1;
      const base = ['wolf', 'hunter', 'bandit'];
      const formation = ['runa', ...base].map(id => ({ id, hp: null }));
      const captain = {};
      for (const [wins, count] of [
        [0, 0],
        [2, 0],
        [3, 1],
        [7, 2],
        [12, 3],
        [150, 3]
      ]) {
        S.won = wins;
        trainRival(captain, formation);
        trainRival(captain, formation);
        if (formation.filter(u => u.promoted).length !== count || formation[0].id !== 'runa')
          throw Error('rival upgrades');
        const upgraded = trainedGuard(base);
        if (upgraded.filter((id, i) => base[i] !== id).length !== count) throw Error('guard upgrades');
      }
      if (S.bots.some(b => b.out)) throw Error('expected undefeated rivals');
      const loc = S.baron.pos;
      B = forge(S.army, court20(), loc, -1, 'march');
      if (!B.isLord) throw Error('not baron');
      readyForecast(B);
      for (const f of B.foes) f.hp = 0;
      finish(true);
      results.push([S.day, S.end, S.bots.filter(b => !b.out).length]);
    }
    return results;
  });
  assert.deepEqual(campaign, [
    [100, 1, 3],
    [100, 1, 3]
  ]);
  console.log('PASS uncapped days, enemy training and Baron-only victory in both modes', campaign);
  console.log('PASS save recovery, settings, travel resize, hidden forecast, pause and restart');
}
