const topbar = document.querySelector('.topbar');
const menu = document.querySelector('.menu');
const nav = [...document.querySelectorAll('nav a')];
const sections = nav.map(a => document.querySelector(a.hash));
const dialog = document.querySelector('#show-request');
const compose = document.querySelector('#compose');
const copyButton = document.querySelector('.copy');
const email = 'nathan@build617.org';

function navState() {
  topbar.classList.toggle('scrolled', window.scrollY > 32);
  const selected = sections.findLastIndex(el => el.getBoundingClientRect().top <= topbar.offsetHeight + 36);
  nav.forEach((link, i) => {
    if (i === selected) link.setAttribute('aria-current','location');
    else link.removeAttribute('aria-current');
  });
}
function toggleMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  topbar.classList.toggle('open', open);
}
menu.addEventListener('click', () => toggleMenu(!topbar.classList.contains('open')));
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && topbar.classList.contains('open')) {
    toggleMenu(false);
    menu.focus();
  }
});
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) toggleMenu(false);
});
window.addEventListener('scroll', navState, {passive:true});
window.addEventListener('resize', () => {
  if (window.innerWidth > 760) toggleMenu(false);
  navState();
});
navState();


const options = [...document.querySelectorAll('[data-venue]')];
const discuss = document.querySelector('#discuss');
let stage = 'street', previewed = false, placeChosen = false;
options.forEach(button => button.addEventListener('click', () => {
  stage = button.dataset.venue;
  previewed = true;
  placeChosen = false;
  options.forEach(option => option.setAttribute('aria-pressed',String(option===button)));
  document.querySelectorAll('[data-place]').forEach(view => view.hidden=view.dataset.place !== stage);
  discuss.textContent = stage==='street' ? 'Talk about the street set' : 'Talk about the rooftop set';
}));
dialog.querySelectorAll('input[name=place]').forEach(el=>el.addEventListener('change',()=>placeChosen=true));
function setDraft() {
  const date = dialog.querySelector('input[name=day]:checked').value;
  const place = dialog.querySelector('input[name=place]:checked').value;
  const venue = {street:'the Downtown Crossing set',roof:'the rooftop set'}[place] || 'both venue options';
  const subject = 'Boston at 6:17 | The Chainsmokers × BUILD617';
  const intro = date ? 'Could we look at ' + date + ', 2027 for the headline set?' : 'Can we compare dates for Boston Tech Week?';
  const body = 'Hi Nathan,\r\n\r\nThanks for the invitation. ' + intro + ' I’d like to talk through ' + venue + ', production and the fee, along with timing for the BUILD617 podcast, founder dinner and open house for Mantis.\r\n\r\n';
  compose.href = 'mailto:' + email + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
}
if (typeof dialog.showModal === 'function') {
  document.querySelectorAll('[data-contact]').forEach(link => {
    link.addEventListener('click', event => {
      event.preventDefault();
      if (link === discuss || !placeChosen) {
        dialog.querySelector('input[name=place][value="' + (link === discuss || previewed ? stage : '') + '"]').checked = true;
      }
      setDraft();
      dialog.showModal();
    });
  });
}
dialog.addEventListener('change', setDraft);
dialog.addEventListener('click', event => {
  if (event.target === dialog || event.target.closest('.close')) dialog.close();
});
let reset;
copyButton.addEventListener('click', async () => {
  const feedback = copyButton.querySelector('span');
  try {
    await navigator.clipboard.writeText(email);
    feedback.textContent = 'Copied';
  } catch {
    const range = document.createRange();
    range.selectNodeContents(document.querySelector('.address a'));
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    feedback.textContent = 'Selected';
  }
  clearTimeout(reset);
  reset = setTimeout(() => { feedback.textContent = 'Copy'; }, 2200);
});

// RMS levels measured across the full BUILD617 recording.
const peaks=[7,20,18,18,20,16,22,18,19,19,24,19,22,19,23,21,22,19,21,23,22,22,25,29,23,25,22,27,24,23,21,30,40,40,40,41,42,40,42,27,28,32,33,33,33,35,34,30,34,29,28,29,28,33,26,26,24,29,28,27,19,20,40,47,50,47,49,50,48,44,21,17,18,17,17,16,15,18,18,27,35,31,13,22,53,52,52,49,28,19,19,16,34,54,55,55,50,4];
const wave = document.querySelector('#waveform');
const song = document.querySelector('audio');
const seek = document.querySelector('#seek');
const playButtons = document.querySelectorAll('[data-play]');
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const bars = peaks.map((peak,i) => {
  const rect = document.createElementNS('http://www.w3.org/2000/svg','rect');
  const height = peak;
  rect.setAttribute('x', String(i*4));
  rect.setAttribute('y', String(30-height/2));
  rect.setAttribute('width', '2.4');
  rect.setAttribute('height', String(height));
  wave.append(rect);
  return rect;
});
let frame;
let duration = Number(seek.max);
let lastBar = -1;
const clock = seconds => Math.floor(seconds/60) + ':' + String(Math.floor(seconds%60)).padStart(2,'0');
function refresh() {
  const seconds=Math.min(duration,song.currentTime);
  const filled=Math.ceil(seconds/duration*bars.length);
  seek.value=seconds;
  seek.setAttribute('aria-valuetext',clock(seconds)+' of '+clock(duration));
  document.querySelector('#elapsed').textContent=clock(seconds);
  if (lastBar !== filled) {
    bars.forEach((bar,i)=>bar.setAttribute('fill',i<filled?'#ee3d15':'#191715'));
    lastBar=filled;
  }
  if(!reduced.matches) document.querySelector('.spin').style.setProperty('--angle',(seconds*140-15)+'deg');
}
function syncDuration(){
  if (!Number.isFinite(song.duration) || song.duration<=0) return;
  duration=song.duration;
  seek.max=duration;
  document.querySelector('#duration').textContent=clock(duration);
  refresh();
}
song.addEventListener('loadedmetadata',syncDuration);
song.addEventListener('durationchange',syncDuration);
syncDuration();
function spin() {
  refresh();
  if(!song.paused && !song.ended) frame=requestAnimationFrame(spin);
}
function playerState(){
  cancelAnimationFrame(frame);
  const playing=!song.paused;
  document.body.classList.toggle('playing',playing);
  const label=playing?'Pause':song.ended?'Replay':song.currentTime?'Resume':'Play';
  playButtons.forEach(el=>{
    el.setAttribute('aria-label',label+' Let Boston Open for You');
    el.setAttribute('aria-pressed',String(playing));
  });
  spin();
}
function failure(){
  document.querySelector('.fallback').hidden=false;
  playerState();
}
// Servers that only return HTTP 200 for media can't always seek in place.
// Load the complete track once in that case, then jump within the local copy.
let localTrack, requestNumber = 0;
const originalTrack = song.src;
async function jumpTo(seconds, play) {
  const request = ++requestNumber;
  const canSeek = song.seekable.length && song.seekable.end(song.seekable.length - 1) >= seconds;
  if (!canSeek && !song.src.startsWith('blob:') && !song.src.startsWith('data:')) {
    try {
      localTrack ??= fetch(originalTrack).then(response => {
        if (!response.ok) throw new Error('Audio unavailable');
        return response.blob();
      }).then(blob => URL.createObjectURL(blob));
      const url = await localTrack;
      if (request !== requestNumber) return;
      song.src = url;
    } catch {
      localTrack = undefined;
      if (request !== requestNumber) return;
    }
  }
  song.currentTime = seconds;
  if (play) song.play().catch(error => {
    if (error.name !== 'AbortError') failure();
  });
  playerState();
}
playButtons.forEach(el=>el.addEventListener('click',()=>{
  ++requestNumber;
  if(song.paused){
    if(song.ended || song.currentTime>=duration)song.currentTime=0;
    song.play().catch(error => { if(error.name !== 'AbortError') failure(); });
  }else song.pause();
}));
['play','pause','ended'].forEach(name=>song.addEventListener(name,playerState));
song.addEventListener('error',failure);
document.querySelectorAll('[data-cue]').forEach(button => button.addEventListener('click', () => {
  jumpTo(Number(button.dataset.cue), true);
}));
seek.addEventListener('input',()=>{
  jumpTo(Number(seek.value), !song.paused);
});
playerState();

// The intro request stays local until the visitor chooses to send it in an email app.
const introDialog = document.querySelector('#intro-request');
const introLink = document.querySelector('[data-intros]');
const mailLink = document.querySelector('#intro-email');
function draftIntros() {
  const sectors = [...introDialog.querySelectorAll('input:checked')].map(input => input.value);
  const wishes = document.querySelector('#wishlist').value.trim();
  const message = ['Hi Nathan,', 'Let’s plan the Boston Tech Week visit. We’d like to work with you on the guest list for the founder dinner and open house.'];
  if (sectors.length) message.push('We’re interested in ' + new Intl.ListFormat('en').format(sectors) + '.');
  if (wishes) message.push(wishes);
  message.push('When would work for a short call?');
  mailLink.href = 'mailto:' + email + '?subject=' + encodeURIComponent('Mantis VC | Boston founder introductions') + '&body=' + encodeURIComponent(message.join('\r\n\r\n'));
}
if (typeof introDialog.showModal === 'function') {
  introLink.addEventListener('click', event => {
    event.preventDefault();
    draftIntros();
    introDialog.showModal();
  });
  introDialog.addEventListener('input', draftIntros);
  introDialog.addEventListener('click', event => {
    if (event.target === introDialog || event.target.closest('.close')) introDialog.close();
  });
}

// Pause our song when a visitor opens an interview.
document.querySelectorAll('.guest, .episodes, .polaroid, .guestlist a').forEach(link => {
  link.addEventListener('click', () => song.pause());
});
