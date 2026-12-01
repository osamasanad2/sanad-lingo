import 'package:flutter/material.dart';

import '../../../config/theme/app_colors.dart';

class LessonNodeWidget extends StatelessWidget {
  const LessonNodeWidget({
    super.key,
    required this.lessonName,
    required this.isCompleted,
    required this.isCurrent,
    required this.isLocked,
    required this.onTap,
  });

  final String lessonName;
  final bool isCompleted;
  final bool isCurrent;
  final bool isLocked;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            _buildNode(),
            const SizedBox(height: 4),
            Text(
              lessonName,
              style: TextStyle(
                fontSize: 11,
                fontWeight: FontWeight.w700,
                color: isLocked
                    ? AppColors.textSecondaryLight
                    : AppColors.textPrimaryLight,
              ),
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildNode() {
    if (isCurrent) {
      return _PulsingNode(
        child: _buildCircle(
          color: AppColors.primary,
          child: const Icon(
            Icons.play_arrow_rounded,
            color: Colors.white,
            size: 28,
          ),
        ),
      );
    }

    if (isCompleted) {
      return _buildCircle(
        color: AppColors.primary,
        child: const Icon(
          Icons.emoji_events_rounded,
          color: AppColors.crown,
          size: 24,
        ),
      );
    }

    return _buildCircle(
      color: AppColors.dividerLight,
      child: const Icon(
        Icons.lock_rounded,
        color: AppColors.textSecondaryLight,
        size: 22,
      ),
    );
  }

  Widget _buildCircle({
    required Color color,
    required Widget child,
  }) {
    return Container(
      width: 60,
      height: 60,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: color,
        border: isCurrent
            ? Border.all(color: AppColors.primaryDark, width: 3)
            : null,
        boxShadow: [
          if (isCurrent || isCompleted)
            BoxShadow(
              color: (isCurrent ? AppColors.primary : AppColors.primary)
                  .withOpacity(0.3),
              blurRadius: isCurrent ? 16 : 8,
              offset: Offset(0, isCurrent ? 4 : 2),
            ),
        ],
      ),
      child: Center(child: child),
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
  late AnimationController _controller;
  late Animation<double> _scaleAnimation;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1200),
    )..repeat(reverse: true);

    _scaleAnimation = Tween<double>(begin: 1.0, end: 1.08).animate(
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
    return AnimatedBuilder(
      animation: _scaleAnimation,
      builder: (context, child) {
        return Transform.scale(
          scale: _scaleAnimation.value,
          child: child,
        );
      },
      child: widget.child,
    );
  }
}
