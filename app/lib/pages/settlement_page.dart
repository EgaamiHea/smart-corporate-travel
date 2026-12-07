import 'package:material_ui/material_ui.dart';

import '../services/api.dart';

/// 结算页：月结账单查询 → 企业开票。
class SettlementPage extends StatefulWidget {
  const SettlementPage({super.key});

  @override
  State<SettlementPage> createState() => _SettlementPageState();
}

class _SettlementPageState extends State<SettlementPage> {
  final _monthCtrl = TextEditingController(text: '2026-12');
  final _titleCtrl = TextEditingController(text: '示例科技有限公司');
  final _taxNoCtrl = TextEditingController(text: '91310000MA1K000000');

  String _message = '';
  String _bill = '';
  bool _loading = false;

  Future<void> _query() async {
    setState(() {
      _loading = true;
      _bill = '';
    });
    final (code, body) =
        await ApiClient.instance.get('/api/settlement/${_monthCtrl.text}');
    setState(() {
      _loading = false;
      if (code == 200 && body['code'] == 0) {
        final data = body['data'] as Map<String, dynamic>;
        _bill = '${data['month']} 账单：共 ${data['booking_count']} 笔预订，'
            '总额 ${data['total_amount']} 元，开票状态 ${data['status']}';
        _message = '';
      } else {
        _message = body['message'] ?? '查询失败';
      }
    });
  }

  Future<void> _invoice() async {
    final (code, body) = await ApiClient.instance
        .post('/api/settlement/${_monthCtrl.text}/invoice', {
      'invoice_title': _titleCtrl.text,
      'tax_no': _taxNoCtrl.text,
    });
    setState(() {
      if (code == 200 && body['code'] == 0) {
        _message = '开票成功：${body['data']['invoice_no']}';
      } else {
        _message = body['message'] ?? '开票失败';
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        TextField(
          key: const Key('settle-month'),
          controller: _monthCtrl,
          decoration: const InputDecoration(labelText: '账单月份（YYYY-MM）'),
        ),
        TextField(
          key: const Key('settle-title'),
          controller: _titleCtrl,
          decoration: const InputDecoration(labelText: '发票抬头'),
        ),
        TextField(
          key: const Key('settle-tax-no'),
          controller: _taxNoCtrl,
          decoration: const InputDecoration(labelText: '税号'),
        ),
        const SizedBox(height: 12),
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceEvenly,
          children: [
            OutlinedButton(
              key: const Key('settle-query-btn'),
              onPressed: _loading ? null : _query,
              child: Text(_loading ? '查询中...' : '查询账单'),
            ),
            FilledButton(
              key: const Key('settle-invoice-btn'),
              onPressed: _invoice,
              child: const Text('申请开票'),
            ),
          ],
        ),
        if (_bill.isNotEmpty) ...[
          const SizedBox(height: 12),
          Text(_bill,
              key: const Key('settle-bill'),
              style: const TextStyle(color: Colors.blueGrey)),
        ],
        if (_message.isNotEmpty) ...[
          const SizedBox(height: 8),
          Text(_message,
              key: const Key('settle-message'),
              style: const TextStyle(color: Colors.deepOrange)),
        ],
      ],
    );
  }
}
