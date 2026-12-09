/* Conférence inter-SC : API Django pour les droits, LiveKit pour les médias. */
(() => {
  'use strict';
  // Actualiser le worker existant : les admissions et échanges doivent rester en direct.
  if ('serviceWorker' in navigator) navigator.serviceWorker.getRegistration('/').then(registration => registration?.update()).catch(() => {});
  const cfg = JSON.parse(document.getElementById('conference-config').textContent);
  const root = document.getElementById('conference-room');
  const $ = id => document.getElementById(id);
  const observer = cfg.role === 'OBSERVER';
  const sourceMode = Boolean(cfg.source);
  const moderator = cfg.role === 'MODERATOR' && !sourceMode;
  let room = null, connecting = false, joined = false, requested = false, busy = false;
  let snapshot = {}, panel = 'Participants', previewStream = null, wantCam = false, wantMic = false;
  let mainAttachment = null, hasHand = false, retryPoll = null, changingCamera = false;
  const videos = new Map(), audio = new Map();
  const csrf = document.querySelector('[name=csrfmiddlewaretoken]').value;
  const icons = () => window.lucide?.createIcons();
  const error = text => { $('error').textContent = text || ''; };
  const element = (tag, text, cls) => { const e = document.createElement(tag); if (text !== undefined) e.textContent = text; if (cls) e.className = cls; return e; };
  const name = p => p.name || p.identity;
  const active = p => p.role !== 'OBSERVER';

  async function api(action, fields = {}) {
    const response = await fetch(cfg.endpoint, { method: action ? 'POST' : 'GET', credentials: 'same-origin',
      headers: action ? {'Content-Type': 'application/json', 'X-CSRFToken': csrf} : {},
      body: action ? JSON.stringify({action, ...fields}) : undefined, cache: 'no-store' });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || (response.status === 403 ? 'Accès refusé : vérifiez votre invitation.' : 'Le serveur ne confirme pas cette opération.'));
    return data;
  }
  const safe = fn => async event => { try { await fn(event); } catch (exc) { error(exc.message || 'Opération impossible.'); } };
  function button(label, fn, parent) { const b = element('button', label, 'light-btn'); b.type = 'button'; b.addEventListener('click', safe(fn)); parent.append(b); return b; }
  function control(id, enabled, label, icon) {
    const e = $(id); if (!e) return;
    e.setAttribute('aria-pressed', String(enabled));
    e.querySelector('span:last-child').textContent = label;
    e.querySelector('.icon-box').replaceChildren();
    const i = element('i'); i.dataset.lucide = icon; e.querySelector('.icon-box').append(i); icons();
  }
  function syncControls() {
    syncCameraButtons();
    if (!room) return;
    control('mic', room.localParticipant.isMicrophoneEnabled, room.localParticipant.isMicrophoneEnabled ? 'Micro activé' : 'Micro coupé', room.localParticipant.isMicrophoneEnabled ? 'mic' : 'mic-off');
    control('cam', room.localParticipant.isCameraEnabled, room.localParticipant.isCameraEnabled ? 'Caméra active' : 'Caméra coupée', room.localParticipant.isCameraEnabled ? 'video' : 'video-off');
    control('share', room.localParticipant.isScreenShareEnabled, 'Partager', 'screen-share');
    if ($('share')) $('share').disabled = !snapshot.can_share || sourceMode;
    if ($('mic')) $('mic').disabled = sourceMode;
    for (const id of ['hand']) if ($(id)) $(id).disabled = sourceMode;
  }
  function syncCameraButtons() {
    if ($('camera-switch')) $('camera-switch').disabled = changingCamera || !joined || !room?.localParticipant.isCameraEnabled;
    if ($('preview-camera-switch')) $('preview-camera-switch').disabled = changingCamera || !previewStream?.getVideoTracks().length;
  }
  async function changeCamera(preview = false) {
    if (observer || changingCamera) return;
    changingCamera = true; syncCameraButtons(); $('camera-status').textContent = '';
    try {
      const devices = await navigator.mediaDevices.enumerateDevices();
      let next;
      if (preview) {
        const track = previewStream?.getVideoTracks()[0];
        next = window.ConferenceCamera.nextCamera(devices, track?.getSettings().deviceId);
        if (next) {
          const previousId = track.getSettings().deviceId;
          stopPreview();
          try { previewStream = await navigator.mediaDevices.getUserMedia({video: {deviceId: {exact: next.deviceId}}, audio: false}); }
          catch (exc) {
            // Restaurer la caméra précédente si la nouvelle source est inaccessible.
            try { previewStream = await navigator.mediaDevices.getUserMedia({video: {deviceId: {exact: previousId}}, audio: false}); }
            catch (_) { wantCam = false; $('preview-cam').textContent = 'Tester la caméra'; }
            throw exc;
          } finally {
            if (previewStream) { $('preview').srcObject = previewStream; $('preview').hidden = false; $('preview-placeholder').hidden = true; }
          }
        }
      } else {
        if (!joined || !room?.localParticipant.isCameraEnabled) return;
        next = await window.ConferenceCamera.switchPublishedCamera(room, devices);
      }
      if (next) { await deviceList(); $('camera').value = next.deviceId; $('camera-status').textContent = 'Caméra sélectionnée : ' + (next.label || 'autre caméra') + '.'; }
      else $('camera-status').textContent = 'Aucune autre caméra disponible sur cet appareil.';
    } finally { changingCamera = false; syncControls(); }
  }
  function stopPreview() { previewStream?.getTracks().forEach(t => t.stop()); previewStream = null; $('preview').srcObject = null; $('preview').hidden = true; $('preview-placeholder').hidden = false; syncCameraButtons(); }
  async function deviceList() {
    const devices = await navigator.mediaDevices.enumerateDevices();
    for (const [id, kind] of [['camera','videoinput'],['microphone','audioinput']]) {
      const select = $(id); if (!select) continue;
      const previous = select.value;
      select.replaceChildren(new Option('Périphérique par défaut', ''));
      devices.filter(d => d.kind === kind).forEach((d, i) => select.add(new Option(d.label || `Périphérique ${i + 1}`, d.deviceId)));
      select.value = previous;
    }
  }
  async function testDevice(kind) {
    if (!navigator.mediaDevices?.getUserMedia) throw new Error('La caméra et le microphone exigent un navigateur compatible et une connexion HTTPS (ou localhost).');
    stopPreview();
    if (kind === 'camera' && wantCam) { wantCam = false; $('preview-cam').textContent = 'Tester la caméra'; return; }
    if (kind === 'microphone' && wantMic) { wantMic = false; $('preview-mic').textContent = 'Tester le microphone'; $('mic-test').textContent = ''; return; }
    const device = $(kind).value;
    const constraints = device ? {deviceId: {exact: device}} : true;
    previewStream = await navigator.mediaDevices.getUserMedia({video: kind === 'camera' ? constraints : false, audio: kind === 'microphone' ? constraints : false});
    await deviceList();
    if (kind === 'camera') {
      wantCam = true; $('preview').srcObject = previewStream; $('preview').hidden = false; $('preview-placeholder').hidden = true; $('preview-cam').textContent = 'Couper la caméra';
    } else {
      wantMic = true; $('preview-mic').textContent = 'Couper le microphone';
      // Test local du niveau ; aucun son n'est transmis avant de rejoindre.
      const context = new AudioContext();
      const input = context.createMediaStreamSource(previewStream), analyser = context.createAnalyser(); input.connect(analyser);
      const samples = new Uint8Array(analyser.fftSize);
      const stream = previewStream;
      const meter = () => { if (stream !== previewStream) { context.close(); return; } analyser.getByteTimeDomainData(samples); const peak = Math.max(...samples.map(v => Math.abs(v - 128))); $('mic-test').textContent = peak > 4 ? 'Signal du microphone détecté.' : 'Microphone prêt : parlez pour vérifier le signal.'; requestAnimationFrame(meter); }; meter();
    }
    syncCameraButtons();
  }
  function removeMain() { if (mainAttachment) { mainAttachment.track.detach(mainAttachment.media); mainAttachment.media.remove(); mainAttachment = null; } }
  function chooseMain() {
    const main = $('main-video');
    const desired = [...videos.values()].find(v => v.identity === snapshot.main_source && (snapshot.main_track === 'screen' ? v.source === 'screen_share' : v.source !== 'screen_share'));
    const fallback = [...videos.values()].find(v => v.source === 'screen_share') || [...videos.values()][0];
    const selected = desired || fallback;
    if (selected && mainAttachment?.key === selected.key) return;
    removeMain(); main.replaceChildren();
    if (!selected) {
      const placeholder = element('div', undefined, 'speaker'); placeholder.append(element('div', 'CNE', 'avatar'), element('small', 'En attente d’une source vidéo.')); main.append(placeholder); $('main-source-label').textContent = 'Intervenant principal'; return;
    }
    const media = selected.track.attach(); media.autoplay = true; media.playsInline = true; media.muted = selected.local;
    main.append(media); mainAttachment = {...selected, media};
    $('main-source-label').textContent = selected.name + (selected.source === 'screen_share' ? ' · écran' : '');
  }
  function trackAdded(track, publication, participant, local = false) {
    const key = `${participant.identity}:${publication.source}`;
    if (track.kind === 'video') {
      trackRemoved(track, publication, participant);
      const tile = element('button', undefined, 'video-mini'); tile.type = 'button'; tile.setAttribute('aria-label', `Afficher ${name(participant)}`);
      const media = track.attach(); media.autoplay = true; media.playsInline = true; media.muted = local;
      tile.append(media, element('span', name(participant) + (publication.source === 'screen_share' ? ' · écran' : ''), 'tile-label'));
      const item = {key, identity: participant.identity, name: name(participant), source: publication.source, track, tile, media, local};
      videos.set(key, item); $('tiles').append(tile);
      tile.addEventListener('click', safe(async () => {
        if (moderator) { await api('source', {identity: participant.identity, kind: publication.source === 'screen_share' ? 'screen' : 'camera'}); await poll(); }
        else { snapshot.main_source = participant.identity; snapshot.main_track = publication.source === 'screen_share' ? 'screen' : 'camera'; chooseMain(); }
      })); chooseMain();
    } else if (track.kind === 'audio' && !local && !sourceMode) {
      const media = track.attach(); media.autoplay = true; $('remote-audio').append(media); audio.set(publication.trackSid, media);
    }
  }
  function trackRemoved(track, publication, participant) {
    const key = `${participant.identity}:${publication.source}`, item = videos.get(key);
    if (item) { item.track.detach(item.media); item.tile.remove(); videos.delete(key); }
    const media = audio.get(publication.trackSid); if (media) { track.detach(media); media.remove(); audio.delete(publication.trackSid); }
    if (mainAttachment?.key === key) removeMain();
  }
  function countParticipants() {
    if (!room) return;
    const humans = [room.localParticipant, ...room.remoteParticipants.values()].filter(p => !p.identity.startsWith('camera-'));
    $('participant-count').textContent = `${humans.length} connecté${humans.length > 1 ? 's' : ''}`;
  }
  async function connect() {
    if (connecting || joined) return;
    if (!window.LivekitClient) throw new Error('Le module vidéo n’a pas été chargé. Vérifiez la connexion réseau puis actualisez la page.');
    connecting = true; error(''); $('join').disabled = true;
    try {
      const payload = await api('token', {source: cfg.source});
      stopPreview();
      const {Room, RoomEvent} = window.LivekitClient;
      room = new Room({adaptiveStream: true, dynacast: true});
      room.on(RoomEvent.TrackSubscribed, (track, pub, p) => trackAdded(track, pub, p));
      room.on(RoomEvent.TrackUnsubscribed, (track, pub, p) => { trackRemoved(track, pub, p); chooseMain(); });
      room.on(RoomEvent.LocalTrackPublished, pub => { if (pub.track) trackAdded(pub.track, pub, room.localParticipant, true); syncControls(); });
      room.on(RoomEvent.LocalTrackUnpublished, pub => { trackRemoved(pub.track, pub, room.localParticipant); chooseMain(); syncControls(); });
      room.on(RoomEvent.ParticipantConnected, countParticipants);
      room.on(RoomEvent.ParticipantDisconnected, p => { [...videos.values()].filter(v => v.identity === p.identity).forEach(v => {v.track.detach(v.media);v.tile.remove();videos.delete(v.key);}); chooseMain(); countParticipants(); });
      room.on(RoomEvent.Reconnecting, () => { $('connection-state').textContent = 'Reconnexion…'; $('live-indicator').textContent = 'RECONNEXION'; });
      room.on(RoomEvent.Reconnected, () => { $('connection-state').textContent = 'Connecté'; $('live-indicator').textContent = 'LIVE'; });
      room.on(RoomEvent.Disconnected, () => { joined = false; $('connection-state').textContent = 'Déconnecté'; $('live-indicator').textContent = 'HORS LIGNE'; $('live-indicator').classList.add('inactive'); $('prejoin').hidden = false; $('live-room').hidden = true; $('join').disabled = false; requested = false; cleanupMedia(); });
      await room.connect(payload.url, payload.token);
      joined = true; $('prejoin').hidden = true; $('live-room').hidden = false;
      $('connection-state').textContent = 'Connecté'; $('live-indicator').textContent = 'LIVE'; $('live-indicator').classList.remove('inactive');
      $('moderator-tools').hidden = !moderator; countParticipants();
      for (const p of room.remoteParticipants.values()) for (const pub of p.trackPublications.values()) if (pub.isSubscribed && pub.track) trackAdded(pub.track, pub, p);
      if (!observer) {
        if (wantMic && !sourceMode) await room.localParticipant.setMicrophoneEnabled(true, {deviceId: $('microphone')?.value || undefined});
        if (wantCam) await room.localParticipant.setCameraEnabled(true, {deviceId: $('camera')?.value || undefined});
      }
      snapshot.can_share = payload.can_share; syncControls(); renderPanel();
    } catch (exc) { await room?.disconnect(); throw exc; }
    finally { connecting = false; $('join').disabled = false; }
  }
  function cleanupMedia() { removeMain(); for (const v of videos.values()) {v.track.detach(v.media);v.tile.remove();} videos.clear(); $('remote-audio').replaceChildren(); audio.clear(); }
  async function poll() {
    if (busy) return;
    busy = true;
    try {
      snapshot = await api();
      if (snapshot.status === 'COMPLETED' || snapshot.status === 'CANCELLED') {
        if (room) await room.disconnect(); requested = false; $('waiting-status').textContent = 'Cette conférence est clôturée ou annulée.'; $('join').disabled = true; return;
      }
      if (snapshot.admission === 'REFUSED') { requested = false; await room?.disconnect(); $('waiting-status').textContent = 'Votre admission a été refusée.'; $('join').disabled = true; return; }
      if (requested && snapshot.admission === 'ADMITTED' && !joined && !connecting) await connect();
      if (requested && snapshot.admission === 'WAITING') $('waiting-status').textContent = 'Vous êtes dans la salle d’attente. Le modérateur doit vous admettre.';
      $('record-state').textContent = snapshot.recording ? 'ENREGISTREMENT EN COURS' : 'Non enregistré';
      $('record-state').classList.toggle('record-label', snapshot.recording);
      $('record').disabled = !snapshot.can_record;
      $('record').textContent = snapshot.recording ? 'Arrêter l’enregistrement' : 'Enregistrer';
      $('record-reason').hidden = Boolean(snapshot.can_record);
      if (joined) { syncControls(); chooseMain(); }
      // Ne pas effacer le message en cours de saisie pendant le rafraîchissement.
      if (!document.activeElement?.closest('#panel-content input, #panel-content textarea')) renderPanel();
    } catch (exc) { error(exc.message); if (joined) await room?.disconnect(); }
    finally { busy = false; }
  }
  function renderPeople(target, waiting = false) {
    const people = (snapshot.participants || []).filter(p => waiting ? ['WAITING', 'INVITED', 'REFUSED'].includes(p.state) : p.state === 'ADMITTED');
    if (!people.length) { target.append(element('p', waiting ? 'Aucune demande d’admission.' : 'Aucun participant admis.')); return; }
    for (const p of people) {
      const row = element('div', undefined, 'participant-row');
      row.append(element('strong', p.name), element('small', `${{MODERATOR:'Modérateur',EXPERT:'Expert',OBSERVER:'Observateur'}[p.role]}${p.hand ? ' · main levée' : ''}`));
      if (waiting && moderator) { row.append(element('small', {INVITED:'Invité',WAITING:'En attente',REFUSED:'Refusé'}[p.state])); button('Admettre', async () => {await api('admit',{access:p.id});await poll();}, row); if (p.state !== 'REFUSED') button('Refuser', async () => {await api('refuse',{access:p.id});await poll();}, row); }
      target.append(row);
    }
  }
  function renderMessages(history) {
    const signature = JSON.stringify(snapshot.messages || []);
    if (history.dataset.signature === signature) return;
    history.dataset.signature = signature; history.replaceChildren();
    for (const m of snapshot.messages || []) { const row = element('div', undefined, 'message'); row.append(element('strong', m.name), element('small', new Date(m.at).toLocaleTimeString('fr-FR')), element('p', m.text)); history.append(row); }
  }
  function renderPanel() {
    const target = $('panel-content');
    if (panel === '') { $('side-panel').hidden = true; $('room-layout').classList.add('no-panel'); return; }
    $('side-panel').hidden = false; $('room-layout').classList.remove('no-panel'); $('panel-title').textContent = panel;
    if (panel === 'Discussion' && target.dataset.panel === panel && target.querySelector('form')) { renderMessages(target.querySelector('.message-history')); return; }
    target.dataset.panel = panel;
    target.replaceChildren();
    if (panel === 'Participants') renderPeople(target);
    else if (panel === 'Admission' && moderator) renderPeople(target, true);
    else if (panel === 'Documents' || panel === 'Ordre du jour') target.append($(panel === 'Documents' ? 'documents-template' : 'agenda-template').content.cloneNode(true));
    else if (panel === 'Discussion' && !observer && !sourceMode) {
      const history = element('div', undefined, 'message-history'); target.append(history); renderMessages(history);
      const form = element('form'); const input = element('textarea'); input.setAttribute('aria-label','Votre message'); input.maxLength = 2000; input.required = true;
      const submit = element('button','Envoyer','light-btn'); submit.type = 'submit'; form.append(input, submit); target.append(form);
      form.addEventListener('submit', safe(async e => {e.preventDefault();submit.disabled=true;try{await api('message',{text:input.value});input.value='';input.blur();await poll();}finally{submit.disabled=false;}}));
    } else if (panel === 'Régie' && moderator) {
      target.append(element('p','Sources actuellement reçues. Sélectionnez celle à diffuser à tous les invités.'));
      for (const v of videos.values()) button(v.name + (v.source === 'screen_share' ? ' · écran' : ' · caméra'), async () => {await api('source',{identity:v.identity,kind:v.source === 'screen_share'?'screen':'camera'});await poll();},target);
      const form=element('form'),label=element('input'); label.maxLength=80;label.required=true;label.placeholder='Nom du téléphone / caméra';label.setAttribute('aria-label','Nom de la source caméra');
      const add=element('button','Ajouter une caméra','light-btn');add.type='submit';form.append(label,add);target.append(form);
      form.addEventListener('submit',safe(async e=>{e.preventDefault();const data=await api('create_source',{label:label.value});const link=element('a',data.label,'source-url');link.href=data.url;link.target='_blank';link.rel='noopener';target.append(link,element('p','Ouvrez ce lien sur le téléphone et connectez-vous avec votre compte de modération.'));await poll();}));
      for(const s of snapshot.sources||[]){const p=element('p'),link=element('a',s.label,'source-url');link.href=s.url;link.target='_blank';link.rel='noopener';p.append(link);target.append(p);}
    } else if (panel === 'Paramètres') {
      const quality=element('select');quality.setAttribute('aria-label','Qualité de réception');quality.add(new Option('Audio et vidéo','video'));quality.add(new Option('Audio uniquement','audio'));target.append(element('p','Qualité de réception'),quality);
      quality.addEventListener('change',()=>{for(const p of room?.remoteParticipants.values()||[])for(const pub of p.videoTrackPublications.values())pub.setSubscribed(quality.value!=='audio');});
      const volume=element('input');volume.type='range';volume.min='0';volume.max='100';volume.value='100';volume.setAttribute('aria-label','Volume');target.append(element('p','Volume'),volume);volume.addEventListener('input',()=>{for(const a of audio.values())a.volume=Number(volume.value)/100;});
      if(!observer){target.append(element('p','Caméra et microphone sélectionnés avant l’entrée.'));for(const kind of ['camera','microphone']){const original=$(kind);if(original){const select=original.cloneNode(true);select.removeAttribute('id');select.setAttribute('aria-label',kind==='camera'?'Caméra':'Microphone');select.value=original.value;select.addEventListener('change',safe(async()=>{original.value=select.value;await room.switchActiveDevice(kind==='camera'?'videoinput':'audioinput',select.value);}));target.append(select);}}}
    }
  }
  $('theme-toggle').addEventListener('click',()=>{const light=!root.classList.contains('is-light');root.classList.toggle('is-light',light);document.documentElement.classList.toggle('dark',!light);localStorage.setItem('theme-preference',light?'light':'dark');});
  root.classList.toggle('is-light',!document.documentElement.classList.contains('dark'));
  $('preview-cam')?.addEventListener('click',safe(()=>testDevice('camera')));
  $('preview-mic')?.addEventListener('click',safe(()=>testDevice('microphone')));
  $('join').addEventListener('click',safe(async()=>{error('');snapshot=await api('request_admission');requested=true;if(snapshot.admission==='ADMITTED')await connect();else{stopPreview();$('waiting-status').textContent='Vous êtes dans la salle d’attente.';}}));
  $('open-prejoin')?.addEventListener('click',safe(async()=>{await api('open');error('');await poll();$('waiting-status').textContent='Conférence ouverte. Vous pouvez la rejoindre.';}));
  $('close-conference').addEventListener('click',safe(async()=>{if(!confirm('Clôturer la conférence pour tous les participants ? Quitter seul utilise le bouton Quitter.'))return;await api('close');await room?.disconnect();await poll();}));
  $('mic')?.addEventListener('click',safe(async()=>{if(!room||observer||sourceMode)return;await room.localParticipant.setMicrophoneEnabled(!room.localParticipant.isMicrophoneEnabled);syncControls();}));
  $('cam')?.addEventListener('click',safe(async()=>{if(!room||observer)return;await room.localParticipant.setCameraEnabled(!room.localParticipant.isCameraEnabled);syncControls();}));
  $('camera-switch')?.addEventListener('click',safe(()=>changeCamera()));
  $('preview-camera-switch')?.addEventListener('click',safe(()=>changeCamera(true)));
  $('share')?.addEventListener('click',safe(async()=>{if(!room||!snapshot.can_share||sourceMode)return;await room.localParticipant.setScreenShareEnabled(!room.localParticipant.isScreenShareEnabled);syncControls();}));
  $('hand')?.addEventListener('click',safe(async()=>{hasHand=!hasHand;await api('hand',{raised:hasHand});control('hand',hasHand,hasHand?'Baisser la main':'Lever la main','hand');await poll();}));
  $('record').addEventListener('click',safe(async()=>{await api(snapshot.recording?'stop_record':'record');await poll();}));
  $('close-panel').addEventListener('click',()=>{panel='';renderPanel();});
  root.querySelectorAll('[data-panel]').forEach(b=>b.addEventListener('click',()=>{panel=b.dataset.panel;renderPanel();}));
  $('mosaic').addEventListener('click',()=>{$('room-layout').classList.toggle('mosaic');$('mosaic').textContent=$('room-layout').classList.contains('mosaic')?'Vue principale':'Mosaïque';});
  $('fullscreen').addEventListener('click',safe(async()=>{if(document.fullscreenElement)await document.exitFullscreen();else await $('live-room').requestFullscreen();}));
  $('leave').addEventListener('click',safe(async()=>{requested=false;stopPreview();await room?.disconnect();error('');$('waiting-status').textContent='Vous avez quitté la salle. La conférence reste ouverte.';}));
  setInterval(()=>{if(!joined)return;const from=snapshot.opened_at||cfg.date;const seconds=Math.max(0,Math.floor((Date.now()-new Date(from).getTime())/1000));$('duration').textContent=[Math.floor(seconds/3600),Math.floor(seconds/60)%60,seconds%60].map(x=>String(x).padStart(2,'0')).join(':');},1000);
  retryPoll=setInterval(poll,4000);poll();icons();
  window.addEventListener('pagehide',()=>{clearInterval(retryPoll);stopPreview();room?.disconnect();});
})();
