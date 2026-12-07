// 冒烟测试：应用启动后五大业务入口可见。
import 'package:flutter_test/flutter_test.dart';

import 'package:corporate_travel/main.dart';

void main() {
  testWidgets('首页展示五个业务入口', (WidgetTester tester) async {
    await tester.pumpWidget(const CorporateTravelApp());

    expect(find.text('Smart Corporate Travel'), findsOneWidget);
    expect(find.text('申请'), findsOneWidget);
    expect(find.text('审批'), findsOneWidget);
    expect(find.text('预订'), findsOneWidget);
    expect(find.text('结算'), findsOneWidget);
    expect(find.text('AI 助手'), findsOneWidget);
  });
}
