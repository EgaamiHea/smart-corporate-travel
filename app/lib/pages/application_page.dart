import 'package:material_ui/material_ui.dart';

import '../services/api.dart';

/// 出差申请页：提交申请 → 返回申请单号与差标信息。
class ApplicationPage extends StatefulWidget {
  const ApplicationPage({super.key});

  @override
  State<ApplicationPage> createState() => _ApplicationPageState();
}

class _ApplicationPageState extends State<ApplicationPage> {
  final _employeeCtrl = TextEditingController(text: '张三');
  final _deptCtrl = TextEditingController(text: '研发部');
  final _destCtrl = TextEditingController(text: '北京');
  final _startCtrl = TextEditingController(text: '2026-12-20');
  final _endCtrl = TextEditingController(text: '2026-12-22');
  final _purposeCtrl = TextEditingController(text: '参加技术峰会');
  final _budgetCtrl = TextEditingController(text: '');

  String _message = '';
  String _applicationId = '';
  bool _loading = false;

  Future<void> _submit() async {
    setState(() {
      _loading = true;
      _applicationId = '';
    });
    final payload = <String, dynamic>{
      'employee': _employeeCtrl.text,
      'dept': _deptCtrl.text,
      'dest_city': _destCtrl.text,
      'start_date': _startCtrl.text,
      'end_date': _endCtrl.text,
      'purpose': _purposeCtrl.text,
    };
    if (_budgetCtrl.text.isNotEmpty) {
      payload['budget'] = int.tryParse(_budgetCtrl.text);
    }
    final (code, body) = await ApiClient.instance.post('/api/application', payload);
    setState(() {
      _loading = false;
      if (code == 200 && body['code'] == 0) {
        final data = body['data'] as Map<String, dynamic>;
        _applicationId = (data['application_id'] ?? '') as String;
        _message = '申请提交成功：$_applicationId，差标 ${data['std_budget']} 元，'
            '${data['need_higher_approval'] == true ? '预算超差标需升级审批' : '正常审批流'}';
      } else {
        _message = body['message'] ?? '提交失败';
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        TextField(
          key: const Key('app-employee'),
          controller: _employeeCtrl,
          decoration: const InputDecoration(labelText: '出差人'),
        ),
        TextField(
          key: const Key('app-dept'),
          controller: _deptCtrl,
          decoration: const InputDecoration(labelText: '部门'),
        ),
        TextField(
          key: const Key('app-dest'),
          controller: _destCtrl,
          decoration: const InputDecoration(labelText: '目的地城市'),
        ),
        Row(
          children: [
            Expanded(
              child: TextField(
                key: const Key('app-start'),
                controller: _startCtrl,
                decoration: const InputDecoration(labelText: '开始日期'),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: TextField(
                key: const Key('app-end'),
                controller: _endCtrl,
                decoration: const InputDecoration(labelText: '结束日期'),
              ),
            ),
          ],
        ),
        TextField(
          key: const Key('app-purpose'),
          controller: _purposeCtrl,
          decoration: const InputDecoration(labelText: '出差事由'),
        ),
        TextField(
          key: const Key('app-budget'),
          controller: _budgetCtrl,
          decoration: const InputDecoration(labelText: '预算（留空按差标）'),
        ),
        const SizedBox(height: 12),
        FilledButton(
          key: const Key('app-submit-btn'),
          onPressed: _loading ? null : _submit,
          child: Text(_loading ? '提交中...' : '提交申请'),
        ),
        if (_message.isNotEmpty) ...[
          const SizedBox(height: 12),
          Text(_message,
              key: const Key('app-message'),
              style: const TextStyle(color: Colors.deepOrange)),
        ],
      ],
    );
  }
}
