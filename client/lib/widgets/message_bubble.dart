import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/api_service.dart';

class MessageBubble extends StatelessWidget {
  final Map<String, dynamic> message;
  const MessageBubble({Key? key, required this.message}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    final currentUserId = Provider.of<ApiService>(context).userId;
    final bool isMe = message['user_id'] == currentUserId;
    final String type = message['type'];
    Widget content;
    if (type == 'text') {
      content = Text(message['content']);
    } else if (type == 'image') {
      content = Image.network(message['content']); // URL от сервера
    } else if (type == 'voice') {
      content = const Icon(Icons.mic);
    } else {
      content = const Icon(Icons.insert_drive_file);
    }

    return Align(
      alignment: isMe ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.symmetric(vertical: 4, horizontal: 8),
        padding: const EdgeInsets.all(8),
        decoration: BoxDecoration(
          color: isMe ? Colors.blue[100] : Colors.grey[300],
          borderRadius: BorderRadius.circular(8),
        ),
        child: content,
      ),
    );
  }
}