import 'package:flutter/semantics.dart';
import 'package:material_ui/material_ui.dart';

import 'pages/ai_page.dart';
import 'pages/application_page.dart';
import 'pages/approval_page.dart';
import 'pages/booking_page.dart';
import 'pages/settlement_page.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  // 强制开启语义树：Web 端（Wasm 渲染）将语义节点输出为 DOM 元素（aria-label），
  // 供 Playwright 通过 get_by_label / get_by_role 定位，是 UI 自动化可行性的前提。
  SemanticsBinding.instance.ensureSemantics();
  runApp(const CorporateTravelApp());
}

/// 应用根组件：主题 + 五 Tab 首页。
class CorporateTravelApp extends StatelessWidget {
  const CorporateTravelApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Smart Corporate Travel',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.teal),
        useMaterial3: true,
      ),
      home: const HomePage(),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  int _index = 0;

  static const _tabs = <Widget>[
    ApplicationPage(),
    ApprovalPage(),
    BookingPage(),
    SettlementPage(),
    AiPage(),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Smart Corporate Travel')),
      body: IndexedStack(index: _index, children: _tabs),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index,
        onDestinationSelected: (i) => setState(() => _index = i),
        destinations: const [
          NavigationDestination(
            key: Key('nav-application'),
            icon: Icon(Icons.assignment),
            label: '申请',
          ),
          NavigationDestination(
            key: Key('nav-approval'),
            icon: Icon(Icons.fact_check),
            label: '审批',
          ),
          NavigationDestination(
            key: Key('nav-booking'),
            icon: Icon(Icons.book_online),
            label: '预订',
          ),
          NavigationDestination(
            key: Key('nav-settlement'),
            icon: Icon(Icons.receipt_long),
            label: '结算',
          ),
          NavigationDestination(
            key: Key('nav-ai'),
            icon: Icon(Icons.smart_toy),
            label: 'AI 助手',
          ),
        ],
      ),
    );
  }
}
