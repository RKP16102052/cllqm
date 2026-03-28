import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/api_service.dart';
import '../services/websocket_service.dart';
import 'chat_screen.dart';

class ChatListScreen extends StatefulWidget {
  const ChatListScreen({Key? key}) : super(key: key);

  @override
  State<ChatListScreen> createState() => _ChatListScreenState();
}

class _ChatListScreenState extends State<ChatListScreen> {
  List<dynamic> _chats = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadChats();
  }

  Future<void> _loadChats() async {
    final api = Provider.of<ApiService>(context, listen: false);
    final chats = await api.getChats();
    setState(() {
      _chats = chats;
      _isLoading = false;
    });
  }

  Future<void> _createChat() async {
    // Простой диалог для создания группового чата (для демонстрации)
    final nameController = TextEditingController();
    final membersController = TextEditingController();
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('New Group Chat'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: nameController,
              decoration: const InputDecoration(labelText: 'Chat name'),
            ),
            TextField(
              controller: membersController,
              decoration: const InputDecoration(labelText: 'User IDs (comma separated)'),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('Cancel'),
          ),
          TextButton(
            onPressed: () async {
              final api = Provider.of<ApiService>(context, listen: false);
              final members = membersController.text
                  .split(',')
                  .map((e) => int.tryParse(e.trim()))
                  .where((e) => e != null)
                  .cast<int>()
                  .toList();
              await api.createChat('group', nameController.text, members);
              Navigator.pop(ctx);
              _loadChats();
            },
            child: const Text('Create'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Chats'),
        actions: [
          IconButton(
            icon: const Icon(Icons.group_add),
            onPressed: _createChat,
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _chats.isEmpty
              ? const Center(child: Text('No chats yet. Create one!'))
              : ListView.builder(
                  itemCount: _chats.length,
                  itemBuilder: (ctx, idx) {
                    final chat = _chats[idx];
                    return ListTile(
                      leading: Icon(
                        chat['type'] == 'private'
                            ? Icons.person
                            : chat['type'] == 'group'
                                ? Icons.group
                                : Icons.volume_up,
                      ),
                      title: Text(chat['name'] ?? 'Chat ${chat['id']}'),
                      onTap: () {
                        Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (_) => ChatScreen(
                              chatId: chat['id'],
                              chatName: chat['name'] ?? 'Chat ${chat['id']}',
                            ),
                          ),
                        );
                      },
                    );
                  },
                ),
    );
  }
}