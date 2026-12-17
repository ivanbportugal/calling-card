import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter_hooks/flutter_hooks.dart';
import 'package:hooks_riverpod/hooks_riverpod.dart';

import '../auth/auth_providers.dart';
import 'logo_intro.dart';

/// Matches `color` in flutter_native_splash.yaml so the handoff is seamless.
const introBackground = Color(0xFF25A55C);

/// Covers [child] with the logo intro on launch. The overlay fades out once the
/// animation has finished AND auth state has resolved, so a signed-in user
/// never sees the public screen flash before the redirect to /home.
class IntroGate extends HookConsumerWidget {
  const IntroGate({super.key, required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final animationDone = useState(false);
    final authResolved = !ref.watch(authStateChangesProvider).isLoading;
    final reduceMotion = MediaQuery.of(context).disableAnimations;
    final finished = reduceMotion || (animationDone.value && authResolved);

    // Native splash is 4x-density image, i.e. ~344 logical px wide.
    final width = math.min(344.0, MediaQuery.sizeOf(context).width);

    return Stack(
      children: [
        child,
        IgnorePointer(
          ignoring: finished,
          child: AnimatedOpacity(
            opacity: finished ? 0 : 1,
            duration: const Duration(milliseconds: 300),
            child: ColoredBox(
              color: introBackground,
              child: Center(
                child: LogoIntro(
                  width: width,
                  onComplete: () => animationDone.value = true,
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }
}
