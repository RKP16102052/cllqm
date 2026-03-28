class Message {
  final int id;
  final int chatId;
  final int userId;
  final String type; // text, image, video, file, voice
  final String content;
  final String timestamp;
  final int? replyTo;

  Message({
    required this.id,
    required this.chatId,
    required this.userId,
    required this.type,
    required this.content,
    required this.timestamp,
    this.replyTo,
  });

  factory Message.fromJson(Map<String, dynamic> json) => Message(
    id: json['id'],
    chatId: json['chat_id'],
    userId: json['user_id'],
    type: json['type'],
    content: json['content'],
    timestamp: json['timestamp'],
    replyTo: json['reply_to'],
  );
}