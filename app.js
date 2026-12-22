const $ = selector => document.querySelector(selector)
const audio = $('audio'), seek = $('input'), grid = $('#grid')
const label = i => String(i + 1).padStart(2, '0')
const clock = t => Number.isFinite(t) ? Math.floor(t/60) + ':' + String(Math.floor(t%60)).padStart(2,'0') : '–:––'
let current = 0, tracks, key, heard = new Set()

function refresh() {
  const n = heard.size
  $('#count').textContent = n + (n > 1 ? ' extraits écoutés' : ' extrait écouté') + ' sur ' + tracks.length
  $('progress').max = tracks.length
  $('progress').value = n
  $('#reset').disabled = !n
  Array.from(grid.children).forEach((button, i) => {
    button.classList.toggle('heard', heard.has(i))
    button.setAttribute('aria-label', 'Extrait ' + label(i) + (heard.has(i) ? ', déjà écouté' : ''))
  })
  try { localStorage.setItem(key, JSON.stringify([...heard])) } catch {}
}

$('#reset').onclick = () => {
  if (confirm('Effacer votre progression sur cet appareil ?')) {
    heard.clear()
    refresh()
  }
}

function openTrack(i) {
  if (i < 0 || i >= tracks.length) return
  audio.pause()
  current = i
  $('#list').hidden = $('#intro').hidden = true
  $('#player').hidden = false
  $('h2').textContent = 'Extrait ' + label(i)
  $('#error').textContent = ''
  $('#prev').disabled = i === 0
  $('#next').disabled = i === tracks.length - 1
  audio.src = 'sons/' + tracks[i] + '?v=' + encodeURIComponent(key)
  audio.load()
  update()
  $('h2').focus({preventScroll:true})
  window.scrollTo(0,0)
}

function update() {
  const paused = audio.paused
  $('#play').textContent = paused ? '▶︎' : 'Ⅱ'
  $('#play').setAttribute('aria-label', paused ? 'Lire' : 'Pause')
  seek.disabled = !Number.isFinite(audio.duration)
  seek.max = audio.duration || 1
  seek.value = audio.currentTime
  $('time').textContent = clock(audio.currentTime)
  $('time:last-child').textContent = clock(audio.duration)
}

function play() {
  $('#error').textContent = ''
  audio.play().catch(e => {
    if (e.name !== 'AbortError') $('#error').textContent = 'Lecture impossible. Réessayez.'
  })
}
audio.onerror = () => $('#error').textContent = 'Extrait indisponible.'
audio.onplaying = () => {
  if (!audio.paused) {
    heard.add(current)
    refresh()
  }
}
for (const event of ['play','pause','timeupdate','durationchange','ended']) audio.addEventListener(event, update)
seek.oninput = () => { audio.currentTime = Number(seek.value) }
$('#play').onclick = () => audio.paused ? play() : audio.pause()
$('#restart').onclick = () => { audio.currentTime = 0; play() }
$('#prev').onclick = () => openTrack(current - 1)
$('#next').onclick = () => openTrack(current + 1)
$('#back').onclick = () => {
  audio.pause()
  $('#player').hidden = true
  $('#list').hidden = $('#intro').hidden = false
  grid.children[current].focus()
}

let start
$('#player').ontouchstart = e => {
  start = e.touches.length === 1 && e.target !== seek ? e.touches[0] : null
}
$('#player').ontouchend = e => {
  if (!start) return
  const dx = e.changedTouches[0].clientX - start.clientX
  const dy = e.changedTouches[0].clientY - start.clientY
  start = null
  if (Math.abs(dx) > Math.max(55, 1.5*Math.abs(dy))) openTrack(current + Math.sign(-dx))
}

async function init() {
  const data = await (await fetch('sons.json', {cache:'no-cache'})).json()
  const entries = Array.isArray(data) ? data : data.sons
  if (!Array.isArray(entries) || !entries.length) throw Error()
  tracks = entries.map(path => path.replace(/^(?:\.\/)?sons\//, ''))
  key = 'mystere-sonore-' + (data.version || 'liste-' + tracks.length)
  try {
    heard = new Set(JSON.parse(localStorage.getItem(key)).filter(i => Number.isInteger(i) && i>=0 && i<tracks.length))
  } catch {}
  tracks.forEach((_,i) => {
    const button = document.createElement('button')
    const bars = Array.from({length:13}, (_,j) => {
      const h = 2 + Math.abs(Math.sin((j+1)*(i+3)*.73))*Math.min(14,2+j*3,38-j*3)
      return 'M' + (2+j*4) + ' ' + (18-h) + 'v' + 2*h
    })
    button.innerHTML = label(i) + '<svg aria-hidden="true" viewBox="0 0 52 36"><path stroke="currentColor" stroke-width="2.3" stroke-linecap="round" d="' + bars.join(' ') + '"/></svg>'
    button.onclick = () => openTrack(i)
    grid.append(button)
  })
  refresh()
}
init().catch(() => {
  $('#count').textContent = location.protocol === 'file:'
    ? 'Ouvrez le jeu avec Live Server pour charger les sons.'
    : 'Impossible de charger la liste des extraits. Vérifiez sons.json.'
})
