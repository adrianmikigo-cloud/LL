// Procedurally synthesized audio; no external samples and no requests.
export class Sound {
 constructor(){this.enabled=true;this.music=false;this.ctx=null;this.timer=null;this.step=0}
 unlock(){try{if(!this.ctx)this.ctx=new (window.AudioContext||window.webkitAudioContext)();if(this.ctx.state==='suspended')this.ctx.resume().catch(()=>{})}catch{}}
 tone(freq,duration=.07,type='sine',vol=.035,slide=1){if(!this.enabled||!this.ctx)return;try{let t=this.ctx.currentTime,o=this.ctx.createOscillator(),g=this.ctx.createGain();o.type=type;o.frequency.setValueAtTime(freq,t);o.frequency.exponentialRampToValueAtTime(Math.max(25,freq*slide),t+duration);g.gain.setValueAtTime(vol,t);g.gain.exponentialRampToValueAtTime(.0001,t+duration);o.connect(g).connect(this.ctx.destination);o.start(t);o.stop(t+duration)}catch{}}
 play(type){if(type==='shoot')this.tone(680,.07,'triangle',.022,.42);if(type==='hit')this.tone(130,.12,'sawtooth',.04,.35);if(type==='boom')this.tone(95,.24,'sawtooth',.055,.2);if(type==='pickup')this.tone(510,.2,'sine',.05,2);if(type==='hurt')this.tone(150,.26,'square',.025,.5)}
 setMusic(on){this.music=on;clearInterval(this.timer);this.timer=null;if(on){this.unlock();this.timer=setInterval(()=>{if(!this.music||!this.ctx||this.ctx.state!=='running')return;const previous=this.enabled;this.enabled=true;this.tone([110,110,165,146.8,110,130.8,165,196][this.step++%8],.35,'sine',.012,1);this.enabled=previous},420)}}
}
