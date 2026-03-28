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
    // Передаём токен как параметр URL
    final uri = Uri.parse('ws://130.12.45.26:8000/ws/$userId?token=$token');
    _channel = WebSocketChannel.connect(uri);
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