import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:go_router/go_router.dart';

import '../../../config/theme/app_colors.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/router/app_routes.dart';
import '../../../core/theme/app_localizations.dart';
import '../../../models/enums.dart';
import '../bloc/quiz_bloc.dart';
import '../bloc/quiz_event.dart';
import '../bloc/quiz_state.dart';
import '../widgets/code_block_widget.dart';
import '../widgets/fill_in_blank_widget.dart';
import '../widgets/multiple_choice_widget.dart';
import '../widgets/output_prediction_widget.dart';
import '../widgets/question_header_widget.dart';
import '../widgets/question_scaffold_widget.dart';
import '../widgets/true_false_widget.dart';
import 'quiz_complete_screen.dart';
import '../../../services/audio_service.dart';

class QuizScreen extends StatefulWidget {
  final String courseId;
  final String lessonId;
  final String? unitId;
  final QuizMode mode;

  const QuizScreen({
    super.key,
    required this.courseId,
    required this.lessonId,
    this.unitId,
    this.mode = QuizMode.lesson,
  });

  @override
  State<QuizScreen> createState() => _QuizScreenState();
}

class _QuizScreenState extends State<QuizScreen>
    with SingleTickerProviderStateMixin {
  AnimationController? _shakeController;
  Animation<double>? _shakeAnimation;

  @override
  void initState() {
    super.initState();
    _shakeController = AnimationController(
      duration: const Duration(milliseconds: 500),
      vsync: this,
    );
    _shakeAnimation = Tween<double>(begin: 0, end: 1).animate(
      CurvedAnimation(parent: _shakeController!, curve: Curves.elasticIn),
    );
    // Load quiz after frame renders
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final bloc = context.read<QuizBloc>();
      switch (widget.mode) {
        case QuizMode.lesson:
          bloc.add(
            QuizLoadRequested(
              courseId: widget.courseId,
              lessonId: widget.lessonId,
            ),
          );
        case QuizMode.review:
          bloc.add(QuizReviewRequested(courseId: widget.courseId));
        case QuizMode.checkpoint:
          bloc.add(
            QuizCheckpointRequested(
              courseId: widget.courseId,
              unitId: widget.unitId ?? '',
            ),
          );
        case QuizMode.finalExam:
          bloc.add(QuizFinalExamRequested(courseId: widget.courseId));
      }
    });
  }

  @override
  void dispose() {
    _shakeController?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return BlocConsumer<QuizBloc, QuizState>(
      listener: (context, state) {
        if (state is QuizCompleted) {
          Navigator.of(context).pushReplacement(
            PageRouteBuilder<void>(
              transitionDuration: const Duration(milliseconds: 420),
              reverseTransitionDuration: const Duration(milliseconds: 260),
              pageBuilder: (_, animation, secondaryAnimation) =>
                  QuizCompleteScreen(
                xpEarned: state.xpEarned,
                crownsEarned: state.crownsEarned,
                correctAnswers: state.correctAnswers,
                totalQuestions: state.totalQuestions,
                mode: state.mode,
                passed: state.passed,
                courseId: state.courseId ?? widget.courseId,
                lessonId: widget.lessonId,
                unitId: widget.unitId,
                courseName: state.courseName,
                learnerName: state.learnerName,
                completionCode: state.completionCode,
                completedAt: state.completedAt,
              ),
              transitionsBuilder:
                  (context, animation, secondaryAnimation, child) {
                    final curved = CurvedAnimation(
                      parent: animation,
                      curve: Curves.easeOutCubic,
                    );
                    return FadeTransition(
                      opacity: curved,
                      child: SlideTransition(
                        position: Tween<Offset>(
                          begin: const Offset(0, 0.06),
                          end: Offset.zero,
                        ).animate(curved),
                        child: child,
                      ),
                    );
                  },
            ),
          );
        } else if (state is QuizFailed) {
          _showFailedDialog(context, state.heartsRemaining);
        } else if (state is QuizError) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text(state.message),
              backgroundColor: AppColors.error,
            ),
          );
          context.pop();
        } else if (state is QuizInProgress) {
          if (state.isAnswerChecked) {
            if (state.isCorrect == true) {
              AudioService().playCorrect();
            } else if (state.isCorrect == false) {
              _shakeController?.forward(from: 0);
              AudioService().playWrong();
            }
          }
        }
      },
      builder: (context, state) {
        if (state is QuizLoading) {
          return const Scaffold(
            backgroundColor: AppColors.backgroundLight,
            body: Center(
              child: CircularProgressIndicator(color: AppColors.primary),
            ),
          );
        }

        if (state is! QuizInProgress) {
          return const SizedBox.shrink();
        }

        return Scaffold(
          backgroundColor: AppColors.backgroundLight,
          body: SafeArea(
            child: Column(
              children: [
                QuestionHeaderWidget(
                  currentQuestion: state.currentIndex + 1,
                  totalQuestions: state.totalQuestions,
                  hearts: state.hearts,
                  onHeartTap: () {},
                ),
                Expanded(
                  child: state.isAnswerChecked && state.isCorrect == true
                      ? _buildCorrectFlash(state)
                      : state.isAnswerChecked && state.isCorrect == false
                      ? _buildWrongFlash(state)
                      : _buildQuestionContent(state),
                ),
                _buildBottomBar(state),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _buildCorrectFlash(QuizInProgress state) {
    final localizations = AppLocalizations.of(context);

    return Container(
      color: AppColors.success.withValues(alpha: 0.08),
      child: Column(
        children: [
          Expanded(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(AppConstants.defaultPadding),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Icon(
                    Icons.check_circle_rounded,
                    color: AppColors.success,
                    size: 48,
                  ),
                  const SizedBox(height: AppConstants.smallPadding),
                  Text(
                    localizations.translate('correct'),
                    style: GoogleFonts.nunito(
                      fontSize: 24,
                      fontWeight: FontWeight.w800,
                      color: AppColors.success,
                    ),
                  ),
                  const SizedBox(height: AppConstants.defaultPadding),
                  Text(
                    localizations.translate('explanation_title'),
                    style: GoogleFonts.nunito(
                      fontSize: 16,
                      fontWeight: FontWeight.w800,
                      color: AppColors.textPrimaryLight,
                    ),
                  ),
                  const SizedBox(height: AppConstants.smallPadding),
                  Text(
                    state.question.explanation,
                    style: GoogleFonts.nunito(
                      fontSize: 15,
                      fontWeight: FontWeight.w500,
                      color: AppColors.textPrimaryLight,
                      height: 1.5,
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildWrongFlash(QuizInProgress state) {
    final localizations = AppLocalizations.of(context);

    return AnimatedBuilder(
      animation: _shakeAnimation!,
      builder: (context, child) {
        return Transform.translate(
          offset: Offset(
            (1 - _shakeAnimation!.value) *
                8 *
                ((_shakeController!.value * 4).floor().isEven ? 1 : -1),
            0,
          ),
          child: Container(
            color: AppColors.error.withValues(alpha: 0.08),
            child: Column(
              children: [
                Expanded(
                  child: SingleChildScrollView(
                    padding: const EdgeInsets.all(AppConstants.defaultPadding),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Icon(
                          Icons.cancel_rounded,
                          color: AppColors.error,
                          size: 48,
                        ),
                        const SizedBox(height: AppConstants.smallPadding),
                        Text(
                          localizations.translate('incorrect'),
                          style: GoogleFonts.nunito(
                            fontSize: 24,
                            fontWeight: FontWeight.w800,
                            color: AppColors.error,
                          ),
                        ),
                        const SizedBox(height: AppConstants.smallPadding),
                        Container(
                          padding: const EdgeInsets.all(
                            AppConstants.mediumPadding,
                          ),
                          decoration: BoxDecoration(
                            color: AppColors.error.withValues(alpha: 0.1),
                            borderRadius: BorderRadius.circular(
                              AppConstants.defaultBorderRadius,
                            ),
                          ),
                          child: Row(
                            children: [
                              const Icon(
                                Icons.info_outline,
                                color: AppColors.error,
                                size: 20,
                              ),
                              const SizedBox(width: AppConstants.smallPadding),
                              Expanded(
                                child: Text(
                                  localizations.translate(
                                    'correct_answer',
                                    params: {
                                      'answer': state.question.correctAnswer,
                                    },
                                  ),
                                  style: GoogleFonts.nunito(
                                    fontSize: 14,
                                    fontWeight: FontWeight.w600,
                                    color: AppColors.errorDark,
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ),
                        const SizedBox(height: AppConstants.defaultPadding),
                        Text(
                          localizations.translate('explanation_title'),
                          style: GoogleFonts.nunito(
                            fontSize: 16,
                            fontWeight: FontWeight.w800,
                            color: AppColors.textPrimaryLight,
                          ),
                        ),
                        const SizedBox(height: AppConstants.smallPadding),
                        Text(
                          state.question.explanation,
                          style: GoogleFonts.nunito(
                            fontSize: 15,
                            fontWeight: FontWeight.w500,
                            color: AppColors.textPrimaryLight,
                            height: 1.5,
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _buildQuestionContent(QuizInProgress state) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(AppConstants.defaultPadding),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Arabic (and es/fr) scaffolding: localized instruction +
          // approach tip above the English question. Hidden for the
          // English locale; see QuestionScaffoldWidget.
          QuestionScaffoldWidget(type: state.question.type),
          Text(
            state.question.questionText,
            style: GoogleFonts.nunito(
              fontSize: 22,
              fontWeight: FontWeight.w700,
              color: AppColors.textPrimaryLight,
              height: 1.3,
            ),
          ),
          const SizedBox(height: AppConstants.largePadding),
          _buildQuestionBody(state),
        ],
      ),
    );
  }

  Widget _buildQuestionBody(QuizInProgress state) {
    final question = state.question;

    switch (question.type) {
      case QuestionType.multipleChoice:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (question.code != null) ...[
              CodeBlockWidget(code: question.code!, language: 'code'),
              const SizedBox(height: AppConstants.largePadding),
            ],
            MultipleChoiceWidget(
              question: question,
              selectedAnswer: state.selectedAnswer,
              onAnswerSelected: (answer) {
                context.read<QuizBloc>().add(QuizAnswerSubmitted(answer));
              },
              isEnabled: !state.isAnswerChecked,
            ),
          ],
        );

      case QuestionType.fillInBlank:
        return FillInBlankWidget(
          question: question,
          onAnswerSubmitted: (answer) {
            context.read<QuizBloc>().add(QuizAnswerSubmitted(answer));
          },
          isEnabled: !state.isAnswerChecked,
        );

      case QuestionType.trueFalse:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (question.code != null) ...[
              CodeBlockWidget(code: question.code!, language: 'code'),
              const SizedBox(height: AppConstants.largePadding),
            ],
            TrueFalseWidget(
              question: question,
              selectedAnswer: state.selectedAnswer,
              onAnswerSelected: (answer) {
                context.read<QuizBloc>().add(QuizAnswerSubmitted(answer));
              },
              isEnabled: !state.isAnswerChecked,
            ),
          ],
        );

      case QuestionType.outputPrediction:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (question.code != null) ...[
              CodeBlockWidget(code: question.code!, language: 'code'),
              const SizedBox(height: AppConstants.largePadding),
            ],
            OutputPredictionWidget(
              question: question,
              selectedAnswer: state.selectedAnswer,
              onAnswerSelected: (answer) {
                context.read<QuizBloc>().add(QuizAnswerSubmitted(answer));
              },
              isEnabled: !state.isAnswerChecked,
            ),
          ],
        );

      case QuestionType.bugFixing:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (question.code != null) ...[
              CodeBlockWidget(code: question.code!, language: 'code'),
              const SizedBox(height: AppConstants.largePadding),
            ],
            MultipleChoiceWidget(
              question: question,
              selectedAnswer: state.selectedAnswer,
              onAnswerSelected: (answer) {
                context.read<QuizBloc>().add(QuizAnswerSubmitted(answer));
              },
              isEnabled: !state.isAnswerChecked,
            ),
          ],
        );

      case QuestionType.codeOrdering:
        return _buildCodeOrdering(state);

      case QuestionType.matching:
        return _buildMatching(state);

      case QuestionType.codeWriting:
        return _buildCodeWriting(state);
    }
  }

  Widget _buildCodeOrdering(QuizInProgress state) {
    final options = List<String>.from(state.question.options);
    return CodeOrderingWidget(
      lines: options,
      selectedAnswer: state.selectedAnswer,
      onOrderConfirmed: (order) {
        context.read<QuizBloc>().add(QuizAnswerSubmitted(order));
      },
      isEnabled: !state.isAnswerChecked,
    );
  }

  Widget _buildMatching(QuizInProgress state) {
    final options = state.question.options;
    final pairs = <String, String>{};
    for (final option in options) {
      final parts = option.split(':');
      if (parts.length == 2) {
        pairs[parts[0].trim()] = parts[1].trim();
      }
    }
    return MatchingWidget(
      pairs: pairs,
      selectedAnswer: state.selectedAnswer,
      onMatchConfirmed: (answer) {
        context.read<QuizBloc>().add(QuizAnswerSubmitted(answer));
      },
      isEnabled: !state.isAnswerChecked,
    );
  }

  Widget _buildCodeWriting(QuizInProgress state) {
    return CodeWritingWidget(
      initialCode: state.question.code ?? '',
      onCodeSubmitted: (code) {
        context.read<QuizBloc>().add(QuizAnswerSubmitted(code));
      },
      isEnabled: !state.isAnswerChecked,
    );
  }

  Widget _buildBottomBar(QuizInProgress state) {
    final localizations = AppLocalizations.of(context);

    if (state.isAnswerChecked) {
      return Container(
        padding: const EdgeInsets.all(AppConstants.defaultPadding),
        decoration: BoxDecoration(
          color: Colors.white,
          boxShadow: [
            BoxShadow(
              color: Colors.black.withValues(alpha: 0.05),
              blurRadius: 10,
              offset: const Offset(0, -2),
            ),
          ],
        ),
        child: SizedBox(
          width: double.infinity,
          height: AppConstants.buttonHeight,
          child: ElevatedButton(
            onPressed: () {
              context.read<QuizBloc>().add(const QuizNextQuestion());
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: state.isCorrect == true
                  ? AppColors.success
                  : AppColors.error,
              foregroundColor: Colors.white,
              elevation: 0,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(
                  AppConstants.buttonBorderRadius,
                ),
              ),
            ),
            child: Text(
              localizations.translate('continue_text'),
              style: GoogleFonts.nunito(
                fontSize: 18,
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
        ),
      );
    }

    final hasSelectedAnswer =
        state.selectedAnswer != null && state.selectedAnswer!.isNotEmpty;

    return Container(
      padding: const EdgeInsets.all(AppConstants.defaultPadding),
      decoration: BoxDecoration(
        color: Colors.white,
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.05),
            blurRadius: 10,
            offset: const Offset(0, -2),
          ),
        ],
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (state.question.hint != null)
            Padding(
              padding: const EdgeInsets.only(bottom: AppConstants.smallPadding),
              child: SizedBox(
                width: double.infinity,
                height: 44,
                child: OutlinedButton.icon(
                  onPressed: () {
                    context.read<QuizBloc>().add(const QuizUseHint());
                    _showHintSnackBar(context, state.question.hint!);
                  },
                  icon: const Icon(Icons.lightbulb_outline, size: 20),
                  label: Text(
                    localizations.translate('hint'),
                    style: GoogleFonts.nunito(
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  style: OutlinedButton.styleFrom(
                    foregroundColor: AppColors.accent,
                    side: const BorderSide(color: AppColors.accent),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(
                        AppConstants.buttonBorderRadius,
                      ),
                    ),
                  ),
                ),
              ),
            ),
          SizedBox(
            width: double.infinity,
            height: AppConstants.buttonHeight,
            child: ElevatedButton(
              onPressed: hasSelectedAnswer
                  ? () {
                      if (state.selectedAnswer != null) {
                        context.read<QuizBloc>().add(
                          QuizAnswerSubmitted(state.selectedAnswer!),
                        );
                      }
                    }
                  : null,
              style: ElevatedButton.styleFrom(
                backgroundColor: hasSelectedAnswer
                    ? AppColors.primary
                    : Colors.grey.shade300,
                foregroundColor: Colors.white,
                disabledBackgroundColor: Colors.grey.shade300,
                disabledForegroundColor: Colors.grey.shade500,
                elevation: 0,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(
                    AppConstants.buttonBorderRadius,
                  ),
                ),
              ),
              child: Text(
                localizations.translate('check_answer'),
                style: GoogleFonts.nunito(
                  fontSize: 18,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  void _showHintSnackBar(BuildContext context, String hint) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Row(
          children: [
            const Icon(Icons.lightbulb, color: AppColors.accent, size: 20),
            const SizedBox(width: 8),
            Expanded(
              child: Text(
                // Localized framing around the English hint text.
                '${AppLocalizations.of(context).translate('hint')}: $hint',
                style: GoogleFonts.nunito(fontWeight: FontWeight.w600),
              ),
            ),
          ],
        ),
        backgroundColor: AppColors.accentDark,
        duration: const Duration(seconds: 3),
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppConstants.defaultBorderRadius),
        ),
      ),
    );
  }

  void _showFailedDialog(BuildContext context, int heartsRemaining) {
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (context) => AlertDialog(
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppConstants.dialogBorderRadius),
        ),
        title: Text(
          'Out of Hearts!',
          style: GoogleFonts.nunito(
            fontWeight: FontWeight.w800,
            color: AppColors.error,
          ),
        ),
        content: Text(
          'You\'ve run out of hearts. Try again later!',
          style: GoogleFonts.nunito(
            fontSize: 15,
            color: AppColors.textSecondaryLight,
          ),
        ),
        actions: [
          TextButton(
            onPressed: () {
              Navigator.of(context).pop();
              context.go(AppRoutes.home);
            },
            child: Text(
              'Go Home',
              style: GoogleFonts.nunito(
                fontWeight: FontWeight.w700,
                color: AppColors.primary,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class CodeOrderingWidget extends StatefulWidget {
  final List<String> lines;
  final String? selectedAnswer;
  final ValueChanged<String> onOrderConfirmed;
  final bool isEnabled;

  const CodeOrderingWidget({
    super.key,
    required this.lines,
    this.selectedAnswer,
    required this.onOrderConfirmed,
    required this.isEnabled,
  });

  @override
  State<CodeOrderingWidget> createState() => _CodeOrderingWidgetState();
}

class _CodeOrderingWidgetState extends State<CodeOrderingWidget> {
  late List<String> _orderedLines;

  @override
  void initState() {
    super.initState();
    _orderedLines = List<String>.from(widget.lines)..shuffle();
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Arrange the code lines in the correct order:',
          style: GoogleFonts.nunito(
            fontSize: 14,
            fontWeight: FontWeight.w600,
            color: AppColors.textSecondaryLight,
          ),
        ),
        const SizedBox(height: AppConstants.mediumPadding),
        ReorderableListView.builder(
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          itemCount: _orderedLines.length,
          onReorderItem: widget.isEnabled
              ? (oldIndex, newIndex) {
                  setState(() {
                    final item = _orderedLines.removeAt(oldIndex);
                    _orderedLines.insert(newIndex, item);
                  });
                  widget.onOrderConfirmed(_orderedLines.join('\n'));
                }
              : (oldIndex, newIndex) {},
          itemBuilder: (context, index) {
            return Container(
              key: Key('line_$index'),
              margin: const EdgeInsets.only(bottom: 8),
              padding: const EdgeInsets.all(AppConstants.mediumPadding),
              decoration: BoxDecoration(
                color: Colors.white,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: AppColors.borderLight),
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withValues(alpha: 0.03),
                    blurRadius: 4,
                    offset: const Offset(0, 1),
                  ),
                ],
              ),
              child: Row(
                children: [
                  Icon(
                    Icons.drag_handle,
                    color: Colors.grey.shade400,
                    size: 20,
                  ),
                  const SizedBox(width: AppConstants.smallPadding),
                  Expanded(
                    child: Text(
                      _orderedLines[index],
                      style: GoogleFonts.ibmPlexMono(
                        fontSize: 14,
                        color: AppColors.textPrimaryLight,
                      ),
                    ),
                  ),
                ],
              ),
            );
          },
        ),
      ],
    );
  }
}

class MatchingWidget extends StatefulWidget {
  final Map<String, String> pairs;
  final String? selectedAnswer;
  final ValueChanged<String> onMatchConfirmed;
  final bool isEnabled;

  const MatchingWidget({
    super.key,
    required this.pairs,
    this.selectedAnswer,
    required this.onMatchConfirmed,
    required this.isEnabled,
  });

  @override
  State<MatchingWidget> createState() => _MatchingWidgetState();
}

class _MatchingWidgetState extends State<MatchingWidget> {
  final Map<String, String?> _selectedMatches = {};
  late List<String> _rightItems;

  @override
  void initState() {
    super.initState();
    _rightItems = widget.pairs.values.toList()..shuffle();
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Match the items:',
          style: GoogleFonts.nunito(
            fontSize: 14,
            fontWeight: FontWeight.w600,
            color: AppColors.textSecondaryLight,
          ),
        ),
        const SizedBox(height: AppConstants.mediumPadding),
        ...widget.pairs.keys.map((leftItem) {
          return Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: Row(
              children: [
                Expanded(
                  child: Container(
                    padding: const EdgeInsets.all(AppConstants.mediumPadding),
                    decoration: BoxDecoration(
                      color: AppColors.secondary.withValues(alpha: 0.1),
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(
                        color: AppColors.secondary.withValues(alpha: 0.3),
                      ),
                    ),
                    child: Text(
                      leftItem,
                      style: GoogleFonts.nunito(
                        fontSize: 14,
                        fontWeight: FontWeight.w600,
                        color: AppColors.secondary,
                      ),
                    ),
                  ),
                ),
                const Padding(
                  padding: EdgeInsets.symmetric(horizontal: 8),
                  child: Icon(
                    Icons.arrow_forward,
                    color: Colors.grey,
                    size: 20,
                  ),
                ),
                Expanded(
                  child: GestureDetector(
                    onTap: widget.isEnabled
                        ? () => _showMatchDialog(leftItem)
                        : null,
                    child: Container(
                      padding: const EdgeInsets.all(AppConstants.mediumPadding),
                      decoration: BoxDecoration(
                        color: _selectedMatches[leftItem] != null
                            ? AppColors.primary.withValues(alpha: 0.1)
                            : Colors.white,
                        borderRadius: BorderRadius.circular(12),
                        border: Border.all(
                          color: _selectedMatches[leftItem] != null
                              ? AppColors.primary
                              : AppColors.borderLight,
                        ),
                      ),
                      child: Text(
                        _selectedMatches[leftItem] ?? 'Select',
                        style: GoogleFonts.nunito(
                          fontSize: 14,
                          fontWeight: FontWeight.w600,
                          color: _selectedMatches[leftItem] != null
                              ? AppColors.primary
                              : Colors.grey,
                        ),
                      ),
                    ),
                  ),
                ),
              ],
            ),
          );
        }),
      ],
    );
  }

  void _showMatchDialog(String leftItem) {
    final usedValues = _selectedMatches.values.whereType<String>().toSet();
    final available = _rightItems
        .where((r) => !usedValues.contains(r))
        .toList();

    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (context) {
        return Container(
          padding: const EdgeInsets.all(AppConstants.defaultPadding),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                'Match with "$leftItem"',
                style: GoogleFonts.nunito(
                  fontSize: 18,
                  fontWeight: FontWeight.w700,
                ),
              ),
              const SizedBox(height: AppConstants.defaultPadding),
              ...available.map((item) {
                return ListTile(
                  title: Text(
                    item,
                    style: GoogleFonts.nunito(
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  onTap: () {
                    setState(() {
                      _selectedMatches[leftItem] = item;
                    });
                    Navigator.pop(context);

                    if (_selectedMatches.length == widget.pairs.length) {
                      final answer = _selectedMatches.entries
                          .map((e) => '${e.key}:${e.value}')
                          .join(',');
                      widget.onMatchConfirmed(answer);
                    }
                  },
                );
              }),
            ],
          ),
        );
      },
    );
  }
}

class CodeWritingWidget extends StatefulWidget {
  final String initialCode;
  final ValueChanged<String> onCodeSubmitted;
  final bool isEnabled;

  const CodeWritingWidget({
    super.key,
    required this.initialCode,
    required this.onCodeSubmitted,
    required this.isEnabled,
  });

  @override
  State<CodeWritingWidget> createState() => _CodeWritingWidgetState();
}

class _CodeWritingWidgetState extends State<CodeWritingWidget> {
  late TextEditingController _controller;

  @override
  void initState() {
    super.initState();
    _controller = TextEditingController(text: widget.initialCode);
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          padding: const EdgeInsets.all(AppConstants.mediumPadding),
          decoration: BoxDecoration(
            color: const Color(0xFF1E1E2E),
            borderRadius: BorderRadius.circular(
              AppConstants.defaultBorderRadius,
            ),
          ),
          child: TextField(
            controller: _controller,
            enabled: widget.isEnabled,
            maxLines: 8,
            minLines: 4,
            style: GoogleFonts.ibmPlexMono(
              fontSize: 14,
              color: const Color(0xFFCDD6F4),
            ),
            decoration: InputDecoration(
              hintText: 'Write your code here...',
              hintStyle: GoogleFonts.ibmPlexMono(
                fontSize: 14,
                color: Colors.grey.shade600,
              ),
              border: InputBorder.none,
              contentPadding: EdgeInsets.zero,
            ),
            onChanged: (value) {
              widget.onCodeSubmitted(value);
            },
          ),
        ),
      ],
    );
  }
}
