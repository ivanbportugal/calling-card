import 'package:calling_card/intro/logo_intro.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('LogoIntro plays through and reports completion', (tester) async {
    var done = false;
    await tester.pumpWidget(
      MaterialApp(
        home: Center(
          child: LogoIntro(width: 300, onComplete: () => done = true),
        ),
      ),
    );

    expect(done, isFalse);
    await tester.pump(LogoIntro.startDelay + const Duration(milliseconds: 10));
    await tester.pump(); // delay timer fires, controller starts
    await tester.pump(LogoIntro.slideDuration);
    await tester.pump(const Duration(milliseconds: 50));
    expect(done, isTrue);
  });
}
