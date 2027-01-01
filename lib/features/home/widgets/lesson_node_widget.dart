import 'package:flutter/material.dart';

import '../../../config/theme/app_colors.dart';

class LessonNodeWidget extends StatelessWidget {
  const LessonNodeWidget({
    super.key,
    required this.lessonName,
    required this.stageNumber,
    required this.stageLabel,
    required this.xpReward,
    required this.isCompleted,
    required this.isCurrent,
    required this.isLocked,
    required this.onTap,
    required this.completedLabel,
    required this.readyLabel,
    required this.lockedLabel,
  });

  final String lessonName;
  final int stageNumber;
  final String stageLabel;
  final int xpReward;
  final bool isCompleted;
  final bool isCurrent;
  final bool isLocked;
  final VoidCallback onTap;
  final String completedLabel;
  final String readyLabel;
  final String lockedLabel;

  @override
  Widget build(BuildContext context) {
    final statusLabel = isCompleted
        ? completedLabel
        : isCurrent
        ? readyLabel
        : lockedLabel;
    final nodeColor = isLocked
        ? AppColors.borderLight
        : isCompleted
        ? AppColors.primary
        : AppColors.secondary;
    final icon = isLocked
        ? Icons.lock_rounded
        : isCompleted
        ? Icons.check_rounded
        : Icons.play_arrow_rounded;
    final iconColor = isLocked ? AppColors.textSecondaryLight : Colors.white;

    return Semantics(
      button: !isLocked,
      enabled: !isLocked,
      label: '$stageLabel: $lessonName',
      value: statusLabel,
      child: Tooltip(
        message: '$lessonName • $statusLabel • +$xpReward XP',
        child: Material(
          color: Colors.transparent,
          child: InkWell(
            onTap: isLocked ? null : onTap,
            borderRadius: BorderRadius.circular(18),
            child: SizedBox(
              width: double.infinity,
              height: 104,
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  SizedBox(
                    width: 72,
                    height: 66,
                    child: Stack(
                      alignment: Alignment.center,
                      clipBehavior: Clip.none,
                      children: [
                        if (isCurrent)
                          _PulsingNode(
                            child: _buildCircle(
                              color: nodeColor,
                              icon: icon,
                              iconColor: iconColor,
                              isCurrent: true,
                            ),
                          )
                        else
                          _buildCircle(
                            color: nodeColor,
                            icon: icon,
                            iconColor: iconColor,
                            isCurrent: false,
                          ),
                        PositionedDirectional(
                          top: 0,
                          end: 0,
                          child: AnimatedContainer(
                            duration: const Duration(milliseconds: 240),
                            width: 24,
                            height: 24,
                            alignment: Alignment.center,
                            decoration: BoxDecoration(
                              color: isLocked
                                  ? Colors.white
                                  : isCompleted
                                  ? AppColors.accent
                                  : AppColors.secondaryDark,
                              shape: BoxShape.circle,
                              border: Border.all(
                                color: isLocked
                                    ? AppColors.borderLight
                                    : Colors.white,
                                width: 2,
                              ),
                            ),
                            child: Text(
                              '$stageNumber',
                              style: TextStyle(
                                fontSize: 10,
                                fontWeight: FontWeight.w900,
                                color: isLocked
                                    ? AppColors.textSecondaryLight
                                    : Colors.white,
                              ),
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 2),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 7),
                    decoration: BoxDecoration(
                      color: isCurrent
                          ? Colors.white.withValues(alpha: 0.94)
                          : Colors.transparent,
                      borderRadius: BorderRadius.circular(9),
                    ),
                    child: Text(
                      lessonName,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        fontSize: 11,
                        fontWeight: isCurrent || isCompleted
                            ? FontWeight.w800
                            : FontWeight.w600,
                        color: isLocked
                            ? AppColors.textSecondaryLight
                            : AppColors.textPrimaryLight,
                      ),
                    ),
                  ),
                  Text(
                    '+$xpReward XP',
                    style: TextStyle(
                      fontSize: 10,
                      fontWeight: FontWeight.w800,
                      color: isLocked
                          ? AppColors.textSecondaryLight
                          : AppColors.secondaryDark,
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildCircle({
    required Color color,
    required IconData icon,
    required Color iconColor,
    required bool isCurrent,
  }) {
    return AnimatedContainer(
      duration: const Duration(milliseconds: 240),
      width: 58,
      height: 58,
      decoration: BoxDecoration(
        color: color,
        shape: BoxShape.circle,
        border: Border.all(
          color: isLocked
              ? AppColors.borderLight
              : isCurrent
              ? AppColors.secondaryDark
              : AppColors.primaryDark,
          width: isCurrent ? 3 : 2,
        ),
        boxShadow: [
          if (isCurrent || isCompleted)
            BoxShadow(
              color: color.withValues(alpha: isCurrent ? 0.34 : 0.2),
              blurRadius: isCurrent ? 16 : 9,
              offset: const Offset(0, 4),
            ),
        ],
      ),
      child: Center(
        child: AnimatedSwitcher(
          duration: const Duration(milliseconds: 200),
          child: Icon(
            icon,
            key: ValueKey('${isLocked}_${isCompleted}_$isCurrent'),
            color: iconColor,
            size: isLocked ? 21 : 27,
          ),
        ),
      ),
    );
  }
}

class _PulsingNode extends StatefulWidget {
  const _PulsingNode({required this.child});

  final Widget child;

  @override
  State<_PulsingNode> createState() => _PulsingNodeState();
}

class _PulsingNodeState extends State<_PulsingNode>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;
  late final Animation<double> _scaleAnimation;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1250),
    )..repeat(reverse: true);
    _scaleAnimation = Tween<double>(begin: 1, end: 1.07).animate(
      CurvedAnimation(parent: _controller, curve: Curves.easeInOut),
    );
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return ScaleTransition(scale: _scaleAnimation, child: widget.child);
  }
}
