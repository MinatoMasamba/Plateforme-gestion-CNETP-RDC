import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_quill/flutter_quill.dart' as quill;

import '../../../core/api/api_client.dart';
import '../../../core/rich_text/cnetp_markdown.dart';

/// Lecture des illustrations du web, via le client authentifié existant.
class CnetpImageEmbed extends quill.EmbedBuilder {
  const CnetpImageEmbed();

  @override
  String get key => 'cnetpImage';

  @override
  Widget build(BuildContext context, quill.EmbedContext embedContext) {
    final data = cnetpParseImage(
      cnetpImageMarkup(embedContext.node.value.data as Map),
    );
    return _PrivateImage(key: ValueKey(data['url']), data: data);
  }
}

class _PrivateImage extends StatefulWidget {
  const _PrivateImage({super.key, required this.data});
  final Map<String, dynamic> data;

  @override
  State<_PrivateImage> createState() => _PrivateImageState();
}

class _PrivateImageState extends State<_PrivateImage> {
  late final Future<Response<List<int>>> _bytes = ApiClient.dio.get<List<int>>(
    widget.data['url'] as String,
    options: Options(responseType: ResponseType.bytes),
  );

  @override
  Widget build(BuildContext context) => FutureBuilder<Response<List<int>>>(
    future: _bytes,
    builder: (context, snapshot) {
      if (snapshot.hasError) {
        return const Padding(
          padding: EdgeInsets.all(12),
          child: Text('Illustration indisponible'),
        );
      }
      if (!snapshot.hasData) {
        return const SizedBox(
          height: 80,
          child: Center(child: CircularProgressIndicator()),
        );
      }
      return LayoutBuilder(
        builder: (context, constraints) => Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Transform.translate(
              offset: Offset(
                (widget.data['x'] as num).toDouble(),
                (widget.data['y'] as num).toDouble(),
              ),
              child: Image.memory(
                Uint8List.fromList(snapshot.data!.data!),
                width: (320 * (widget.data['zoom'] as num) / 100).clamp(
                  0,
                  constraints.maxWidth,
                ),
                fit: BoxFit.contain,
                semanticLabel: widget.data['alt'] as String,
              ),
            ),
            if ((widget.data['alt'] as String).isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 8),
                child: Text(
                  widget.data['alt'] as String,
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              ),
          ],
        ),
      );
    },
  );
}
