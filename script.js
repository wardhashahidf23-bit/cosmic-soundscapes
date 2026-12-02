const audio = document.getElementById("audio-player");
const playButton = document.getElementById("play-button");
const stopButton = document.getElementById("stop-button");
const statusLine = document.getElementById("status");
const canvas = document.getElementById("waveform");
const ctx = canvas.getContext("2d");
let selectedObject = "Mercury";
let currentUrl = null;
let animationFrame = null;
let playing = false;

const mappingCopy = {
  "planet": "Composition shapes texture, pressure shapes density, temperature shapes pitch, rotation shapes pulses and magnetism shapes harmonics.",
  "white_dwarf": "Mass shapes the bass, radius sharpens the tone, surface temperature brightens the sound, rotation drives pulses and magnetic strength adds harmonics.",
  "black_hole": "Mass shapes the low drone, spin controls pulses, disk temperature sets brightness, accretion adds turbulent texture and jet activity adds a sweeping tone."
};

function drawWave(active=false) {
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  canvas.width = Math.max(1, Math.floor(rect.width*dpr));
  canvas.height = Math.floor(72*dpr);
  ctx.setTransform(dpr,0,0,dpr,0,0);
  const w=rect.width, h=72, mid=h/2;
  ctx.clearRect(0,0,w,h);
  const bars=Math.max(35,Math.floor(w/5));
  for(let i=0;i<bars;i++){
    const x=i*w/bars;
    const wave=Math.abs(Math.sin(i*.21)*Math.cos(i*.071));
    const pulse=active ? .35+.65*Math.abs(Math.sin(Date.now()/260+i*.12)) : .28;
    const barH=5+wave*27*pulse;
    const grad=ctx.createLinearGradient(0,mid-barH,0,mid+barH);
    grad.addColorStop(0,"#b7a2ff");grad.addColorStop(1,"#73d9e7");
    ctx.fillStyle=grad;
    ctx.globalAlpha=.55+.4*wave;
    ctx.fillRect(x,mid-barH/2,Math.max(1,w/bars-2),barH);
  }
  ctx.globalAlpha=1;
  if(active) animationFrame=requestAnimationFrame(()=>drawWave(true));
}
drawWave();
window.addEventListener("resize",()=>drawWave(playing));

function setSelected(name) {
  selectedObject=name;
  document.querySelectorAll(".object-option").forEach(b=>b.classList.toggle("selected",b.dataset.object===name));
  const info=window.COSMIC_DATA[name];
  document.getElementById("object-kind").textContent=info.kind.toUpperCase();
  document.getElementById("object-title").textContent=name;
  document.getElementById("object-note").textContent=info.note || "Explore the measured characteristics used in this soundscape.";
  document.getElementById("track-title").textContent=name+" · Ambient study";
  document.getElementById("mapping-text").textContent=mappingCopy[info.kind.toLowerCase().replace(" ","_")] || mappingCopy.planet;
  const list=document.getElementById("characteristics");
  list.innerHTML="";
  info.characteristics.forEach(([label,value])=>{
    const row=document.createElement("div");row.className="characteristic";
    const l=document.createElement("span");l.textContent=label;
    const v=document.createElement("strong");v.textContent=value;
    row.append(l,v);list.appendChild(row);
  });
  const sphere=document.querySelector(".planet-sphere");
  sphere.style.filter=name==="Black hole"?"hue-rotate(65deg) brightness(.75)":name==="White dwarf"?"hue-rotate(165deg) brightness(1.3)":"none";
  stopAudio();
  statusLine.textContent="Selected "+name+". Generate its soundscape when ready.";
}
document.querySelectorAll(".object-option").forEach(button=>{
  button.addEventListener("click",()=>setSelected(button.dataset.object));
});

playButton.addEventListener("click", async ()=>{
  if(playing){audio.pause();audio.currentTime=0;}
  playButton.disabled=true;
  playButton.querySelector("#play-label").textContent="Generating…";
  statusLine.textContent="Generating "+selectedObject+"'s soundscape. Please wait…";
  try{
    const response=await fetch("/api/sound",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({object:selectedObject})});
    if(!response.ok){
      const err=await response.json().catch(()=>({}));
      throw new Error(err.error || "Could not generate audio.");
    }
    const blob=await response.blob();
    if(currentUrl) URL.revokeObjectURL(currentUrl);
    currentUrl=URL.createObjectURL(blob);
    audio.src=currentUrl;
    await audio.play();
    playing=true;
    stopButton.disabled=false;
    playButton.querySelector("#play-label").textContent="Playing";
    playButton.querySelector("#play-icon").textContent="♫";
    statusLine.textContent="Now playing: "+selectedObject;
    drawWave(true);
  }catch(error){
    statusLine.textContent=error.message+" Check that the Flask server is running.";
    playButton.querySelector("#play-label").textContent="Try again";
    playButton.disabled=false;
  }
});
function stopAudio(){
  audio.pause();audio.currentTime=0;playing=false;
  if(animationFrame)cancelAnimationFrame(animationFrame);
  drawWave(false);
  stopButton.disabled=true;
  playButton.disabled=false;
  playButton.querySelector("#play-label").textContent="Generate & play";
  playButton.querySelector("#play-icon").textContent="▶";
}
stopButton.addEventListener("click",()=>{
  stopAudio();statusLine.textContent="Playback stopped.";
});
audio.addEventListener("ended",()=>{
  stopAudio();statusLine.textContent="Soundscape complete. Choose another object or play again.";
});

// Animated starfield background.
const starCanvas=document.getElementById("starfield");
const starCtx=starCanvas.getContext("2d");
let stars=[];
function resizeStars(){
  const dpr=Math.min(window.devicePixelRatio||1,2);
  starCanvas.width=innerWidth*dpr;starCanvas.height=innerHeight*dpr;
  starCanvas.style.width=innerWidth+"px";starCanvas.style.height=innerHeight+"px";
  starCtx.setTransform(dpr,0,0,dpr,0,0);
  stars=Array.from({length:Math.floor(innerWidth*innerHeight/4200)},()=>({
    x:Math.random()*innerWidth,y:Math.random()*innerHeight,
    r:Math.random()*1.25+.2,a:Math.random()*.6+.15,s:Math.random()*.008+.002
  }));
}
function animateStars(){
  starCtx.clearRect(0,0,innerWidth,innerHeight);
  stars.forEach(star=>{
    star.a+=Math.sin(Date.now()*star.s)*.003;
    starCtx.beginPath();starCtx.arc(star.x,star.y,star.r,0,Math.PI*2);
    starCtx.fillStyle=`rgba(202,211,255,${Math.max(.08,Math.min(.8,star.a))})`;
    starCtx.fill();
  });
  requestAnimationFrame(animateStars);
}
window.addEventListener("resize",resizeStars);resizeStars();animateStars();
