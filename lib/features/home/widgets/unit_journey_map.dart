import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../models/lesson_model.dart';
import '../../../models/unit_model.dart';
import 'lesson_node_widget.dart';

class UnitJourneyMap extends StatelessWidget {
  const UnitJourneyMap({
    super.key,
    required this.unit,
    required this.unitIndex,
    required this.completedLessonIds,
    required this.isArabic,
    required this.onLessonSelected,
  });

  final UnitModel unit;
  final int unitIndex;
  final Set<String> completedLessonIds;
  final bool isArabic;
  final ValueChanged<LessonModel> onLessonSelected;

  static const double _stageSpacing = 112;
  static const double _stageHeight = 104;

  @override
  Widget build(BuildContext context) {
    final lessons = unit.lessons;
    if (lessons.isEmpty) return const SizedBox.shrink();

    var currentIndex = -1;
    for (var index = 0; index < lessons.length; index++) {
      if (!completedLessonIds.contains(lessons[index].id) &&
          (index == 0 || completedLessonIds.contains(lessons[index - 1].id))) {
        currentIndex = index;
        break;
      }
    }
    final localizations = AppLocalizations.of(context);

    return LayoutBuilder(
      builder: (context, constraints) {
        final width = constraints.maxWidth;
        final nodeWidth = (width * 0.44).clamp(136.0, 190.0).toDouble();
        final isRtl = Directionality.of(context) == TextDirection.rtl;
        final startsOnLeft = isRtl ? unitIndex.isOdd : unitIndex.isEven;
        final positions = List<Offset>.generate(lessons.length, (index) {
          final isLeft = index.isEven == startsOnLeft;
          return Offset(
            width * (isLeft ? 0.25 : 0.75),
            index * _stageSpacing + 32,
          );
        });
        final completedEdges = List<bool>.generate(
          lessons.length > 1 ? lessons.length - 1 : 0,
          (index) => completedLessonIds.contains(lessons[index].id),
        );

        return SizedBox(
          width: width,
          height: lessons.length * _stageSpacing,
          child: Stack(
            clipBehavior: Clip.none,
            children: [
              Positioned.fill(
                child: CustomPaint(
                  painter: _JourneyPathPainter(
                    positions: positions,
                    completedEdges: completedEdges,
                  ),
                ),
              ),
              for (var index = 0; index < lessons.length; index++)
                Positioned(
                  left: positions[index].dx - nodeWidth / 2,
                  top: index * _stageSpacing,
                  width: nodeWidth,
                  height: _stageHeight,
                  child: LessonNodeWidget(
                    lessonName: isArabic
                        ? lessons[index].nameAr ?? lessons[index].name
                        : lessons[index].name,
                    stageNumber: index + 1,
                    stageLabel: localizations.translate(
                      'stage_number',
                      params: {'number': '${index + 1}'},
                    ),
                    xpReward: lessons[index].xpReward,
                    isCompleted: completedLessonIds.contains(
                      lessons[index].id,
                    ),
                    isCurrent: index == currentIndex,
                    isLocked: !completedLessonIds.contains(lessons[index].id) &&
                        index != currentIndex,
                    onTap: () => onLessonSelected(lessons[index]),
                    completedLabel: localizations.translate('stage_completed'),
                    readyLabel: localizations.translate('stage_ready'),
                    lockedLabel: localizations.translate('stage_locked'),
                  ),
                ),
            ],
          ),
        );
      },
    );
  }
}

class _JourneyPathPainter extends CustomPainter {
  const _JourneyPathPainter({
    required this.positions,
    required this.completedEdges,
  });

  final List<Offset> positions;
  final List<bool> completedEdges;

  @override
  void paint(Canvas canvas, Size size) {
    if (positions.length < 2) return;

    final basePaint = Paint()
      ..color = AppColors.borderLight
      ..style = PaintingStyle.stroke
      ..strokeWidth = 10
      ..strokeCap = StrokeCap.round;
    final completedPaint = Paint()
      ..color = AppColors.primary
      ..style = PaintingStyle.stroke
      ..strokeWidth = 7
      ..strokeCap = StrokeCap.round;
    final dashPaint = Paint()
      ..color = Colors.white.withValues(alpha: 0.9)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2
      ..strokeCap = StrokeCap.round;

    for (var index = 0; index < positions.length - 1; index++) {
      final start = positions[index];
      final end = positions[index + 1];
      final middleY = (start.dy + end.dy) / 2;
      final path = Path()
        ..moveTo(start.dx, start.dy)
        ..cubicTo(start.dx, middleY, end.dx, middleY, end.dx, end.dy);

      canvas.drawPath(path, basePaint);
      if (completedEdges[index]) canvas.drawPath(path, completedPaint);

      for (final metric in path.computeMetrics()) {
        for (var distance = 8.0; distance < metric.length; distance += 16) {
          final dashEnd = math.min(distance + 5, metric.length).toDouble();
          canvas.drawPath(metric.extractPath(distance, dashEnd), dashPaint);
        }
      }
    }
  }

  @override
  bool shouldRepaint(covariant _JourneyPathPainter oldDelegate) {
    if (oldDelegate.positions.length != positions.length ||
        oldDelegate.completedEdges.length != completedEdges.length) {
      return true;
    }
    for (var index = 0; index < positions.length; index++) {
      if (oldDelegate.positions[index] != positions[index]) return true;
    }
    for (var index = 0; index < completedEdges.length; index++) {
      if (oldDelegate.completedEdges[index] != completedEdges[index]) return true;
    }
    return false;
  }
}
