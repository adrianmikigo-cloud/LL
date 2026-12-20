import { test } from 'node:test';
import assert from 'node:assert/strict';
import { generateMontage } from '../src/editor.js';
test('montage covers the song without using out-of-range source material', () => {
  const clips = [{id:'a',duration:4},{id:'b',duration:3}];
  const analysis = {duration: 20, bpm:120, beats:Array.from({length:40},(_,i)=>i*.5), bassHits:[], sections:[{type:'groove',start:0,end:20}]};
  for (const mode of ['auto-random','beat-sync','bass-sync','drop-mode','cinematic']) {
    const shots = generateMontage(clips, analysis, mode);
    assert.ok(shots.length);
    let end=0;
    for (const shot of shots) {
      assert.ok(Math.abs(shot.start-end)<1e-7);
      const clip=clips.find(c=>c.id===shot.clipId);
      assert.ok(shot.sourceStart>=0 && shot.sourceStart+shot.duration<=clip.duration+1e-8);
      end=shot.start+shot.duration;
    }
    assert.ok(Math.abs(end-20)<0.02);
  }
});
