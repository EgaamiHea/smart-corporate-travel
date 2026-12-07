import 'package:material_ui/material_ui.dart';

import '../services/api.dart';

/// 预订页：差标校验 → 企业月结预订（超标拦截）。
class BookingPage extends StatefulWidget {
  const BookingPage({super.key});

  @override
  State<BookingPage> createState() => _BookingPageState();
}

class _BookingPageState extends State<BookingPage> {
  final _idCtrl = TextEditingController(text: 'AP-1000');
  final _typeCtrl = TextEditingController(text: 'FLIGHT');
  final _productCtrl = TextEditingController(text: 'CA1831 经济舱');
  final _amountCtrl = TextEditingController(text: '600');

  String _message = '';
  String _bookingNo = '';
  bool _loading = false;

  Future<void> _check() async {
    final (code, body) = await ApiClient.instance.post('/api/policy/check', {
      'application_id': _idCtrl.text,
      'product_type': _typeCtrl.text,
      'amount': int.tryParse(_amountCtrl.text) ?? 0,
    });
    setState(() {
      if (code == 200 && body['code'] == 0) {
        final data = body['data'] as Map<String, dynamic>;
        _message = data['within_policy'] == true
            ? '差标校验通过（日限 ${data['daily_limit']} 元）'
            : '超出差标 ${data['exceed_amount']} 元（日限 ${data['daily_limit']} 元），无法预订';
      } else {
        _message = body['message'] ?? '校验失败';
      }
    });
  }

  Future<void> _book() async {
    setState(() => _loading = true);
    final (code, body) = await ApiClient.instance.post('/api/booking', {
      'application_id': _idCtrl.text,
      'product_type': _typeCtrl.text,
      'product_name': _productCtrl.text,
      'amount': int.tryParse(_amountCtrl.text) ?? 0,
    });
    setState(() {
      _loading = false;
      if (code == 200 && body['code'] == 0) {
        _bookingNo = (body['data']['booking_no'] ?? '') as String;
        _message = '预订成功：$_bookingNo（${body['data']['charge']} 支付）';
      } else {
        _message = body['message'] ?? '预订失败';
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        TextField(
          key: const Key('booking-app-id'),
          controller: _idCtrl,
          decoration: const InputDecoration(labelText: '申请单号'),
        ),
        TextField(
          key: const Key('booking-type'),
          controller: _typeCtrl,
          decoration: const InputDecoration(labelText: '产品类型（FLIGHT/HOTEL/TRAIN/CAR）'),
        ),
        TextField(
          key: const Key('booking-product'),
          controller: _productCtrl,
          decoration: const InputDecoration(labelText: '产品名称'),
        ),
        TextField(
          key: const Key('booking-amount'),
          controller: _amountCtrl,
          decoration: const InputDecoration(labelText: '金额（元）'),
        ),
        const SizedBox(height: 12),
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceEvenly,
          children: [
            OutlinedButton(
              key: const Key('booking-check-btn'),
              onPressed: _check,
              child: const Text('差标校验'),
            ),
            FilledButton(
              key: const Key('booking-submit-btn'),
              onPressed: _loading ? null : _book,
              child: Text(_loading ? '预订中...' : '企业预订'),
            ),
          ],
        ),
        if (_message.isNotEmpty) ...[
          const SizedBox(height: 12),
          Text(_message,
              key: const Key('booking-message'),
              style: const TextStyle(color: Colors.deepOrange)),
        ],
      ],
    );
  }
}
