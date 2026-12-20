import { test } from 'node:test';
import assert from 'node:assert/strict';
import { analyzeSamples, fftMagnitude, recomputeBeats, resampleMono } from '../src/analyzer.js';
test('FFT locates a pure tone', () => {
  const n=1024, re=new Float32Array(n), im=new Float32Array(n);
  for(let i=0;i<n;i++) re[i]=Math.sin(2*Math.PI*32*i/n);
  const mag=fftMagnitude(re,im,n);
  assert.equal(mag.indexOf(Math.max(...mag)),32);
});
test('audio analysis measures audio and supports manual BPM correction', () => {
  const rate=22050, samples=new Float32Array(rate*8);
  for(let beat=0;beat<16;beat++) for(let i=0;i<2205;i++) {
    const t=i/rate, index=Math.floor(beat*rate*.5)+i;
    if(index<samples.length) samples[index]+=Math.sin(2*Math.PI*80*t)*Math.exp(-t*25);
  }
  const a=analyzeSamples(samples,rate);
  assert.ok(a.waveform.some(v=>Math.abs(v)>.1));
  assert.ok(a.beats.length>4);
  assert.ok(a.energy.length>0);
  assert.equal(recomputeBeats(a,120).bpm,120);
});
test('resampling changes duration-preserving sample count',()=>{
  assert.equal(resampleMono(new Float32Array(48000),48000,22050).length,22050);
});
