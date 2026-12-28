import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';

/// Offset (as a fraction of the logo height) the card starts below its resting
/// spot. 400px of the 1285px frame; keep in sync with `CARD_START_OFFSET` in
/// tool/generate_logo_layers.py, which renders the matching native splash.
const cardStartOffset = 400 / 1285;

const _logoAspect = 1376 / 1285;

/// The envelope logo with its card sliding up out of the envelope.
///
/// Layers, back to front: envelope back, card, envelope front. The card starts
/// tucked inside the envelope (matching the native splash) and slides up to
/// where "Calling Card" reads.
class LogoIntro extends StatelessWidget {
  const LogoIntro({super.key, required this.width, this.onComplete});

  final double width;
  final VoidCallback? onComplete;

  static const slideDuration = Duration(milliseconds: 900);
  static const startDelay = Duration(milliseconds: 350);
  static const total = Duration(milliseconds: 350 + 900);

  @override
  Widget build(BuildContext context) {
    final height = width / _logoAspect;

    return SizedBox(
      width: width,
      height: height,
      child: Stack(
        fit: StackFit.expand,
        children: [
          Image.asset('assets/logo/envelope_back.png', fit: BoxFit.fill),
          // Clip to the envelope so the card never pokes out of the bottom
          // while it is tucked in (envelope bottom edge is at y=1258/1285).
          ClipRect(
            clipper: _AboveEnvelopeBottom(),
            child: Image.asset('assets/logo/card.png', fit: BoxFit.fill)
                .animate(
                  delay: startDelay,
                  onComplete: (_) => onComplete?.call(),
                )
                .slideY(
                  begin: cardStartOffset,
                  end: 0,
                  duration: slideDuration,
                  curve: Curves.easeOutBack,
                ),
          ),
          Image.asset('assets/logo/envelope_front.png', fit: BoxFit.fill),
        ],
      ),
    );
  }
}

class _AboveEnvelopeBottom extends CustomClipper<Rect> {
  @override
  Rect getClip(Size size) =>
      Rect.fromLTWH(0, 0, size.width, size.height * (1258 / 1285));

  @override
  bool shouldReclip(covariant CustomClipper<Rect> oldClipper) => false;
}
