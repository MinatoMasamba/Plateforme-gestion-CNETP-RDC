import 'dart:async';

import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:livekit_client/livekit_client.dart' as lk;

import '../../core/api/api_client.dart';
import '../expert/widgets/expert_theme.dart';

/// Salle intégrée : le jeton court et les permissions viennent toujours du serveur.
class MeetingRoomScreen extends StatefulWidget {
  const MeetingRoomScreen({
    super.key,
    required this.meetingId,
    required this.title,
  });
  final String meetingId;
  final String title;

  @override
  State<MeetingRoomScreen> createState() => _MeetingRoomScreenState();
}

class _MeetingRoomScreenState extends State<MeetingRoomScreen> {
  lk.Room? _room;
  lk.EventsListener<lk.RoomEvent>? _events;
  bool _busy = true, _connected = false, _mediaBusy = false;
  bool _canSpeak = false, _canVideo = false;
  bool _mic = false, _camera = false, _sharing = false;
  String _status = 'Vérification de votre accès à la réunion…';
  String? _mediaError;

  @override
  void initState() {
    super.initState();
    unawaited(_connect());
  }

  Future<void> _release() async {
    final room = _room;
    final events = _events;
    _room = null;
    _events = null;
    room?.removeListener(_refresh);
    await events?.dispose();
    if (room != null) {
      try {
        await room.disconnect();
      } finally {
        await room.dispose();
      }
    }
  }

  @override
  void dispose() {
    unawaited(_release());
    super.dispose();
  }

  void _refresh() {
    if (!mounted) return;
    final connected = _room?.connectionState == lk.ConnectionState.connected;
    setState(() {
      _connected = connected;
      if (connected) _status = 'Connecté à la réunion';
    });
  }

  Future<void> _connect() async {
    if (mounted) {
      setState(() {
        _busy = true;
        _connected = false;
        _mic = _camera = _sharing = false;
        _status = 'Vérification de votre accès à la réunion…';
        _mediaError = null;
      });
    }
    await _release();
    try {
      final response = await ApiClient.dio.post(
        '/api/v1/mobile/expert/meetings/${widget.meetingId}/rejoindre/',
      );
      if (!mounted) return;
      final data = Map<String, dynamic>.from(response.data as Map);
      final url = data['url'];
      final token = data['token'];
      if (url is! String ||
          token is! String ||
          token.isEmpty ||
          !['wss', 'ws'].contains(Uri.tryParse(url)?.scheme)) {
        throw const FormatException('Réponse de connexion invalide.');
      }
      _canSpeak = data['peut_parler'] == true;
      _canVideo = _canSpeak && data['peut_video'] == true;
      final room = lk.Room(
        roomOptions: const lk.RoomOptions(adaptiveStream: true, dynacast: true),
      );
      _room = room;
      room.addListener(_refresh);
      _events = room.createListener()
        ..on<lk.RoomDisconnectedEvent>((event) {
          if (!mounted) return;
          setState(() {
            _connected = false;
            _status = 'Connexion interrompue. Vous pouvez réessayer.';
          });
        })
        ..on<lk.RoomReconnectingEvent>((event) {
          if (!mounted) return;
          setState(() {
            _connected = false;
            _status = 'Reconnexion en cours…';
          });
        })
        ..on<lk.RoomReconnectedEvent>((event) => _refresh())
        ..on<lk.ParticipantConnectedEvent>((event) => _refresh())
        ..on<lk.ParticipantDisconnectedEvent>((event) => _refresh())
        ..on<lk.TrackSubscribedEvent>((event) => _refresh())
        ..on<lk.TrackUnsubscribedEvent>((event) => _refresh());
      setState(() => _status = 'Connexion à la salle…');
      await room.connect(url, token).timeout(const Duration(seconds: 30));
      if (!mounted || _room != room) return;
      _refresh();
    } on DioException catch (error) {
      if (!mounted) return;
      final data = error.response?.data;
      final detail = data is Map ? data['detail'] : null;
      setState(
        () => _status = detail is String
            ? detail
            : 'Impossible de vérifier votre accès. Réessayez.',
      );
    } catch (_) {
      if (mounted) {
        setState(
          () => _status =
              'La connexion à la salle a échoué. Vérifiez votre réseau puis réessayez.',
        );
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _toggle(String source) async {
    final local = _room?.localParticipant;
    if (!_connected || _mediaBusy || local == null) return;
    setState(() {
      _mediaBusy = true;
      _mediaError = null;
    });
    try {
      if (source == 'mic' && _canSpeak) {
        await local.setMicrophoneEnabled(!_mic);
        if (mounted) setState(() => _mic = !_mic);
      } else if (source == 'camera' && _canVideo) {
        await local.setCameraEnabled(!_camera);
        if (mounted) setState(() => _camera = !_camera);
      } else if (source == 'screen' && _canVideo) {
        await local.setScreenShareEnabled(!_sharing);
        if (mounted) setState(() => _sharing = !_sharing);
      }
    } catch (_) {
      if (mounted) {
        setState(
          () => _mediaError =
              'L’accès au média a été refusé ou est indisponible. Vérifiez les autorisations de votre appareil.',
        );
      }
    } finally {
      if (mounted) setState(() => _mediaBusy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final p = ExpertTheme.of(context);
    final participants = <lk.Participant>[
      if (_connected && _room?.localParticipant != null)
        _room!.localParticipant!,
      if (_connected) ...?_room?.remoteParticipants.values,
    ];
    final screenSupported =
        kIsWeb ||
        {
          TargetPlatform.linux,
          TargetPlatform.windows,
          TargetPlatform.macOS,
        }.contains(defaultTargetPlatform);
    return Scaffold(
      backgroundColor: p.bg,
      appBar: AppBar(
        backgroundColor: p.nav,
        foregroundColor: p.title,
        title: Text(
          widget.title,
          maxLines: 1,
          overflow: TextOverflow.ellipsis,
          style: const TextStyle(fontSize: ExpertType.pageTitle),
        ),
        leading: IconButton(
          tooltip: 'Retour à la réunion',
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.of(context).pop(),
        ),
      ),
      body: SafeArea(
        child: Column(
          children: [
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: p.card,
                border: Border(bottom: BorderSide(color: p.border)),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      if (_busy)
                        const SizedBox(
                          width: 18,
                          height: 18,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                      else
                        Icon(
                          _connected
                              ? Icons.check_circle_outline
                              : Icons.info_outline,
                          color: _connected ? p.green : p.muted,
                        ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Text(
                          _status,
                          style: TextStyle(
                            color: p.text,
                            fontSize: ExpertType.body,
                          ),
                        ),
                      ),
                    ],
                  ),
                  if (_connected)
                    Padding(
                      padding: const EdgeInsets.only(top: 8),
                      child: Text(
                        '${participants.length} participant(s) connecté(s) · Micro et caméra coupés à l’entrée.',
                        style: TextStyle(color: p.muted),
                      ),
                    ),
                  if (!_busy && !_connected)
                    Padding(
                      padding: const EdgeInsets.only(top: 12),
                      child: OutlinedButton.icon(
                        onPressed: _connect,
                        icon: const Icon(Icons.refresh),
                        label: const Text('Réessayer la connexion'),
                      ),
                    ),
                ],
              ),
            ),
            Expanded(
              child: participants.isEmpty
                  ? Center(
                      child: Padding(
                        padding: const EdgeInsets.all(24),
                        child: Text(
                          _busy
                              ? 'Préparation de la salle…'
                              : 'Vous n’êtes pas connecté à la salle.',
                          textAlign: TextAlign.center,
                          style: TextStyle(color: p.muted),
                        ),
                      ),
                    )
                  : LayoutBuilder(
                      builder: (context, size) => GridView.builder(
                        padding: const EdgeInsets.all(16),
                        gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                          crossAxisCount: size.maxWidth >= 1100
                              ? 3
                              : size.maxWidth >= 650
                              ? 2
                              : 1,
                          crossAxisSpacing: 16,
                          mainAxisSpacing: 16,
                          childAspectRatio: 16 / 10,
                        ),
                        itemCount: participants.length,
                        itemBuilder: (context, index) => _ParticipantTile(
                          participant: participants[index],
                          local: participants[index] == _room?.localParticipant,
                        ),
                      ),
                    ),
            ),
            if (_mediaError != null)
              Padding(
                padding: const EdgeInsets.all(12),
                child: Text(_mediaError!, style: TextStyle(color: p.red)),
              ),
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(16),
              color: p.card,
              child: Column(
                children: [
                  Wrap(
                    alignment: WrapAlignment.center,
                    spacing: 10,
                    runSpacing: 10,
                    children: [
                      OutlinedButton.icon(
                        onPressed: _connected && _canSpeak && !_mediaBusy
                            ? () => _toggle('mic')
                            : null,
                        icon: Icon(_mic ? Icons.mic : Icons.mic_off),
                        label: Text(
                          _mic ? 'Couper le micro' : 'Activer le micro',
                        ),
                      ),
                      OutlinedButton.icon(
                        onPressed: _connected && _canVideo && !_mediaBusy
                            ? () => _toggle('camera')
                            : null,
                        icon: Icon(
                          _camera ? Icons.videocam : Icons.videocam_off,
                        ),
                        label: Text(
                          _camera ? 'Couper la caméra' : 'Activer la caméra',
                        ),
                      ),
                      if (screenSupported)
                        OutlinedButton.icon(
                          onPressed: _connected && _canVideo && !_mediaBusy
                              ? () => _toggle('screen')
                              : null,
                          icon: const Icon(Icons.screen_share_outlined),
                          label: Text(
                            _sharing
                                ? 'Arrêter le partage'
                                : 'Partager l’écran',
                          ),
                        ),
                      FilledButton.icon(
                        style: FilledButton.styleFrom(backgroundColor: p.red),
                        onPressed: () => Navigator.of(context).pop(),
                        icon: const Icon(Icons.call_end),
                        label: const Text('Quitter la salle'),
                      ),
                    ],
                  ),
                  const SizedBox(height: 10),
                  Text(
                    _connected && !_canSpeak
                        ? 'Vous participez en écoute. La prise de parole n’est pas autorisée.'
                        : 'Quitter la salle ne clôture pas la réunion.',
                    style: TextStyle(color: p.muted, fontSize: ExpertType.meta),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _ParticipantTile extends StatelessWidget {
  const _ParticipantTile({required this.participant, required this.local});
  final lk.Participant participant;
  final bool local;

  @override
  Widget build(BuildContext context) {
    final p = ExpertTheme.of(context);
    final videos = participant.videoTrackPublications.where(
      (publication) => !publication.muted && publication.track is lk.VideoTrack,
    );
    final name = participant.name.isNotEmpty
        ? participant.name
        : (local ? 'Vous' : 'Participant');
    return Container(
      clipBehavior: Clip.antiAlias,
      decoration: BoxDecoration(
        color: p.surface,
        border: Border.all(color: p.border),
        borderRadius: BorderRadius.circular(14),
      ),
      child: Stack(
        fit: StackFit.expand,
        children: [
          if (videos.isNotEmpty)
            lk.VideoTrackRenderer(videos.first.track as lk.VideoTrack)
          else
            Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.person_outline, size: 48, color: p.muted),
                  const SizedBox(height: 10),
                  Text(
                    name,
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      color: p.title,
                      fontSize: ExpertType.section,
                    ),
                  ),
                ],
              ),
            ),
          Positioned(
            left: 10,
            right: 10,
            bottom: 10,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 7),
              decoration: BoxDecoration(
                color: p.card.withValues(alpha: .94),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                '$name${local ? ' (vous)' : ''}',
                overflow: TextOverflow.ellipsis,
                style: TextStyle(color: p.title),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
