import '../../../models/user_model.dart';

abstract class AuthEvent {}

class AuthStarted extends AuthEvent {}

class AuthLoginRequested extends AuthEvent {
  final String email;
  final String password;

  AuthLoginRequested({required this.email, required this.password});
}

class AuthRegisterRequested extends AuthEvent {
  final String email;
  final String password;
  final String displayName;

  AuthRegisterRequested({
    required this.email,
    required this.password,
    required this.displayName,
  });
}

class AuthLogoutRequested extends AuthEvent {}

class AuthPasswordResetRequested extends AuthEvent {
  final String email;

  AuthPasswordResetRequested({required this.email});
}

class AuthUpdateUserRequested extends AuthEvent {
  final UserModel user;

  AuthUpdateUserRequested({required this.user});
}
