/* Choix d'une source vidéo réelle, sans interrompre la session de conférence. */
(function (root) {
  'use strict';
  function nextCamera(devices, currentId) {
    const cameras = devices.filter(device => device.kind === 'videoinput' && device.deviceId);
    if (cameras.length < 2) return null;
    const current = cameras.findIndex(device => device.deviceId === currentId);
    // Sans source courante identifiée, ne pas annoncer une bascule fictive.
    if (current < 0) return null;
    return cameras[(current + 1) % cameras.length];
  }
  async function switchPublishedCamera(room, devices) {
    const publication = [...room.localParticipant.videoTrackPublications.values()].find(item => item.source === 'camera');
    const currentId = publication?.track?.mediaStreamTrack?.getSettings().deviceId;
    const next = nextCamera(devices, currentId);
    if (!next) return null;
    if (await room.switchActiveDevice('videoinput', next.deviceId) === false) throw new Error('Cette caméra ne peut pas être activée.');
    return next;
  }
  root.ConferenceCamera = {nextCamera, switchPublishedCamera};
})(typeof window === 'undefined' ? globalThis : window);
