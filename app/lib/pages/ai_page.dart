import 'package:material_ui/material_ui.dart';

import '../services/api.dart';

/// AI 差旅助手页：企业差旅政策问答（DeepSeek 代理 / mock 双模式）。
class AiPage extends StatefulWidget {
  const AiPage({super.key});

  @override
  State<AiPage> createState() => _AiPageState();
}

class _AiPageState extends State<AiPage> {
  final _queryCtrl = TextEditingController(text: '我们公司的差标是多少？');
  final _history = <Map<String, String>>[];

  bool _loading = false;

  Future<void> _ask() async {
    final query = _queryCtrl.text.trim();
    if (query.isEmpty) return;
    setState(() => _loading = true);
    final (code, body) =
        await ApiClient.instance.post('/api/ai/assistant', {'query': query});
    setState(() {
      _loading = false;
      if (code == 200 && body['code'] == 0) {
        final mode = (body['data']['mode'] ?? 'mock') as String;
        _history.insert(0, {
          'query': query,
          'answer': (body['data']['answer'] ?? '') as String,
          'mode': mode,
        });
      } else {
        _history.insert(0, {
          'query': query,
          'answer': body['message'] ?? '问答失败',
          'mode': 'error',
        });
      }
      _queryCtrl.clear();
    });
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Row(
          children: [
            Expanded(
              child: TextField(
                key: const Key('ai-query'),
                controller: _queryCtrl,
                decoration: const InputDecoration(
                    labelText: '差旅政策问题（可问：差标/报销/审批）'),
              ),
            ),
            const SizedBox(width: 12),
            FilledButton.icon(
              key: const Key('ai-ask-btn'),
              onPressed: _loading ? null : _ask,
              icon: const Icon(Icons.send),
              label: Text(_loading ? '思考中...' : '提问'),
            ),
          ],
        ),
        const SizedBox(height: 16),
        ..._history.map((item) => Card(
              key: Key('ai-item-${_history.indexOf(item)}'),
              child: Padding(
                padding: const EdgeInsets.all(12),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('问：${item['query']}',
                        style: const TextStyle(fontWeight: FontWeight.bold)),
                    const SizedBox(height: 6),
                    Text('答：${item['answer']}'),
                    const SizedBox(height: 6),
                    Text('模式：${item['mode']}',
                        style: const TextStyle(
                            color: Colors.blueGrey, fontSize: 12)),
                  ],
                ),
              ),
            )),
      ],
    );
  }
}
