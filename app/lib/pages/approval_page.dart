import 'package:material_ui/material_ui.dart';

import '../services/api.dart';

/// 审批页：按申请单号审批（支持超标 force 特批）。
class ApprovalPage extends StatefulWidget {
  const ApprovalPage({super.key});

  @override
  State<ApprovalPage> createState() => _ApprovalPageState();
}

class _ApprovalPageState extends State<ApprovalPage> {
  final _idCtrl = TextEditingController(text: 'AP-1000');
  final _approverCtrl = TextEditingController(text: '李经理');
  final _commentCtrl = TextEditingController(text: '');

  bool _force = false;
  String _message = '';
  String _status = '';
  bool _loading = false;

  Future<void> _query() async {
    setState(() {
      _loading = true;
      _status = '';
    });
    final (code, body) =
        await ApiClient.instance.get('/api/application/${_idCtrl.text}');
    setState(() {
      _loading = false;
      if (code == 200 && body['code'] == 0) {
        final data = body['data'] as Map<String, dynamic>;
        _status = '申请单 ${data['application_id']}：${data['employee']} → '
            '${data['dest_city']}，状态 ${data['status']}，'
            '${data['need_higher_approval'] == true ? '需升级审批' : '正常审批流'}';
        _message = '';
      } else {
        _message = body['message'] ?? '查询失败';
      }
    });
  }

  Future<void> _approve(String result) async {
    final (code, body) = await ApiClient.instance.post(
        '/api/application/${_idCtrl.text}/approve', {
      'approver': _approverCtrl.text,
      'result': result,
      'comment': _commentCtrl.text,
      if (_force) 'force': true,
    });
    setState(() {
      if (code == 200 && body['code'] == 0) {
        _message = '审批完成：${body['data']['status']}';
      } else {
        _message = body['message'] ?? '审批失败';
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        TextField(
          key: const Key('approve-id'),
          controller: _idCtrl,
          decoration: const InputDecoration(labelText: '申请单号'),
        ),
        TextField(
          key: const Key('approve-approver'),
          controller: _approverCtrl,
          decoration: const InputDecoration(labelText: '审批人'),
        ),
        TextField(
          key: const Key('approve-comment'),
          controller: _commentCtrl,
          decoration: const InputDecoration(labelText: '审批意见'),
        ),
        SwitchListTile(
          key: const Key('approve-force'),
          title: const Text('升级审批（force 特批）'),
          value: _force,
          onChanged: (v) => setState(() => _force = v),
        ),
        const SizedBox(height: 8),
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceEvenly,
          children: [
            OutlinedButton(
              key: const Key('approve-query-btn'),
              onPressed: _loading ? null : _query,
              child: const Text('查询状态'),
            ),
            FilledButton(
              key: const Key('approve-ok-btn'),
              onPressed: () => _approve('APPROVE'),
              child: const Text('通过'),
            ),
            FilledButton(
              key: const Key('approve-reject-btn'),
              style: FilledButton.styleFrom(backgroundColor: Colors.redAccent),
              onPressed: () => _approve('REJECT'),
              child: const Text('驳回'),
            ),
          ],
        ),
        if (_status.isNotEmpty) ...[
          const SizedBox(height: 12),
          Text(_status,
              key: const Key('approve-status'),
              style: const TextStyle(color: Colors.blueGrey)),
        ],
        if (_message.isNotEmpty) ...[
          const SizedBox(height: 8),
          Text(_message,
              key: const Key('approve-message'),
              style: const TextStyle(color: Colors.deepOrange)),
        ],
      ],
    );
  }
}
