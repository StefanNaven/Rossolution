import test from 'node:test';
import assert from 'node:assert/strict';
import display from '../assets/js/display.js';

const origin = 'https://www.rossolution.se';
const image = name => origin + '/assets/images/' + name + '.svg';
const url = (src, phase, moon = 9) => display.illustrationUrl(src, origin, phase, moon);

test('Varje ljusläge har en egen stabil bildadress även utan SVG-fragmentet', () => {
  for (const name of ['architecture', 'compass', 'news-architecture', 'news-security', 'news-default']) {
    let src = image(name);
    const requests = new Set();
    for (const phase of ['day', 'dusk', 'night', 'dawn']) {
      src = url(src, phase);
      const variant = phase === 'night' && name !== 'news-architecture' ? 'night-9' : phase;
      const parsed = new URL(src);
      assert.equal(parsed.hash, phase === 'day' ? '' : '#' + variant);
      assert.equal(parsed.searchParams.get('sky'), variant);
      requests.add(src.split('#')[0]);
      assert.equal(url(src, phase), src);
    }
    assert.equal(requests.size, 4);
    assert.equal(url(src, 'day'), url(image(name), 'day'));
  }
});

test('Ny månfas påverkar bara illustrationer med måne', () => {
  const bridge = image('architecture') + '?v=3';
  assert.notEqual(url(bridge, 'night', 9).split('#')[0], url(bridge, 'night', 10).split('#')[0]);
  assert.equal(new URL(url(bridge, 'night')).searchParams.get('v'), '3');
  const chart = image('news-architecture');
  assert.equal(url(chart, 'night', 9), url(chart, 'night', 10));
});

test('Andra bilder lämnas orörda', () => {
  for (const src of [image('favicon'), image('other'), 'https://example.org/assets/images/architecture.svg']) {
    assert.equal(url(src, 'dusk'), src);
  }
});
