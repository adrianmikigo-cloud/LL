// Pure game rules and geometry. Coordinates use a 480 x 800 logical playfield.
export const WIDTH=480, HEIGHT=800, MAX_LEVEL=10;
export const ENEMIES=[
 {id:'scout',hp:1,speed:125,score:100,r:15,fire:0,color:'#ff7591'},
 {id:'tank',hp:5,speed:53,score:280,r:23,fire:0,color:'#f49a5f'},
 {id:'gunner',hp:3,speed:70,score:220,r:19,fire:2.1,color:'#b98cff'},
 {id:'dodger',hp:2,speed:117,score:180,r:17,fire:0,color:'#f2db75'},
 {id:'cruiser',hp:8,speed:47,score:420,r:28,fire:1.55,color:'#ef737d'}
];
export function clamp(x,min,max){return Math.max(min,Math.min(max,x))}
export function collides(a,b){const x=a.x-b.x,y=a.y-b.y,r=(a.r||0)+(b.r||0);return x*x+y*y<r*r}
export function levelPlan(level){level=clamp(Math.floor(level)||1,1,MAX_LEVEL);return {level,duration:20+level*1.3,interval:Math.max(.48,1.22-level*.065),boss:[3,6,10].includes(level),background:(level-1)%3,enemyLimit:Math.min(ENEMIES.length,2+Math.ceil(level/3))}}
export function waveTypes(level,index){const unlocked=levelPlan(level).enemyLimit;return ENEMIES[(index*7+Math.floor(index/4)+level-1)%unlocked]}
export function safeLoad(storage,key,fallback){try{const s=storage.getItem(key);return s===null?fallback:JSON.parse(s)}catch{return fallback}}
export function safeSave(storage,key,value){try{storage.setItem(key,JSON.stringify(value));return true}catch{return false}}
