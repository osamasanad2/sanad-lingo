import 'package:json_annotation/json_annotation.dart';

enum QuestionType {
  @JsonValue('multipleChoice')
  multipleChoice,
  @JsonValue('fillInBlank')
  fillInBlank,
  @JsonValue('codeOrdering')
  codeOrdering,
  @JsonValue('bugFixing')
  bugFixing,
  @JsonValue('outputPrediction')
  outputPrediction,
  @JsonValue('matching')
  matching,
  @JsonValue('trueFalse')
  trueFalse,
  @JsonValue('codeWriting')
  codeWriting,
}

enum League {
  @JsonValue('bronze')
  bronze,
  @JsonValue('silver')
  silver,
  @JsonValue('gold')
  gold,
  @JsonValue('platinum')
  platinum,
  @JsonValue('diamond')
  diamond,
  @JsonValue('obsidian')
  obsidian,
}

enum Difficulty {
  @JsonValue('beginner')
  beginner,
  @JsonValue('intermediate')
  intermediate,
  @JsonValue('advanced')
  advanced,
}

enum Category {
  @JsonValue('web')
  web,
  @JsonValue('mobile')
  mobile,
  @JsonValue('desktop')
  desktop,
  @JsonValue('data')
  data,
  @JsonValue('systems')
  systems,
  @JsonValue('functional')
  functional,
  @JsonValue('scripting')
  scripting,
  @JsonValue('gaming')
  gaming,
  @JsonValue('blockchain')
  blockchain,
  @JsonValue('education')
  education,
}

enum PowerUpType {
  @JsonValue('streakFreeze')
  streakFreeze,
  @JsonValue('doubleXP')
  doubleXP,
  @JsonValue('hint')
  hint,
  @JsonValue('timeFreeze')
  timeFreeze,
  @JsonValue('healAll')
  healAll,
}

enum ThemeMode {
  @JsonValue('light')
  light,
  @JsonValue('dark')
  dark,
  @JsonValue('system')
  system,
}
