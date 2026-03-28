import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/api_service.dart';
import '../services/websocket_service.dart';
import '../widgets/message_bubble.dart';
import '../widgets/input_bar.dart';

class ChatScreen extends StatefulWidget {
  final int chatId;
  final String chatName;
  const ChatScreen({Key? key, required this.chatId, required this.chatName}) : super(key: key);

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  List<dynamic> _messages = [];
  final ScrollController _scrollController = ScrollController();

  @override
  void initState() {
    super.initState();
    _loadHistory();
    Provider.of<WebSocketService>(context, listen: false).addListener(_onNewMessage);
  }

  void _onNewMessage() {
    final ws = Provider.of<WebSocketService>(context, listen: false);
    final newMessages = ws.messages.where((m) => m['chat_id'] == widget.chatId).toList();
    setState(() {
      _messages = newMessages;
    });
    _scrollToBottom();
  }

  Future<void> _loadHistory() async {
    final api = Provider.of<ApiService>(context, listen: false);
    final messages = await api.getMessages(widget.chatId);
    setState(() {
      _messages = messages;
    });
    _scrollToBottom();
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  void _sendText(String text) {
    final ws = Provider.of<WebSocketService>(context, listen: false);
    ws.sendMessage(widget.chatId, 'text', text);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(widget.chatName)),
      body: Column(
        children: [
          Expanded(
            child: ListView.builder(
              controller: _scrollController,
              reverse: true,
              itemCount: _messages.length,
              itemBuilder: (ctx, idx) {
                final msg = _messages[_messages.length - 1 - idx];
                return MessageBubble(message: msg);
              },
            ),
          ),
          InputBar(onSend: _sendText),
        ],
      ),
    );
  }
}