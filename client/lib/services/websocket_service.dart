import 'dart:convert';
import 'package:web_socket_channel/web_socket_channel.dart';
import 'package:flutter/foundation.dart';

class WebSocketService extends ChangeNotifier {
  WebSocketChannel? _channel;
  int? _userId;
  final List<dynamic> _messages = [];

  List<dynamic> get messages => _messages;

  void connect(int userId, String token) {
    _userId = userId;
    // В реальном приложении токен можно передать как параметр, например через URL
    _channel = WebSocketChannel.connect(Uri.parse('ws://localhost:8000/ws/$userId'));
    _channel!.stream.listen((data) {
      final message = jsonDecode(data);
      _messages.add(message);
      notifyListeners();
    });
  }

  void sendMessage(int chatId, String type, String content, {int? replyTo}) {
    _channel?.sink.add(jsonEncode({
      'chat_id': chatId,
      'type': type,
      'content': content,
      'reply_to': replyTo,
    }));
  }

  void disconnect() {
    _channel?.sink.close();
  }
}