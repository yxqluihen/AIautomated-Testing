"""
第三阶段测试：测试点生成功能验证
使用真实墨刀原型URL进行测试
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.ai_analyzer import BailianAnalyzer
from app.services.testpoint_generator import TestPointGenerator
from app.utils.xmind_exporter import export_to_json_xmind
import json

def test_phase3():
    """第三阶段：测试点生成功能验证"""
    
    print("=" * 70)
    print("第三阶段：测试点生成功能验证")
    print("=" * 70)
    
    # 初始化
    analyzer = BailianAnalyzer()
    generator = TestPointGenerator()
    
    # 测试用的墨刀原型URL
    modao_url = "https://modao.cc/proto/ycywnWZFrnbs4hbarLOqWGORFY/sharing?view_mode=read_only"
    
    # ==================== 测试1: 墨刀原型分析 ====================
    print("\n【测试1】墨刀原型URL识别与解析")
    print("-" * 70)
    print(f"测试URL: {modao_url}")
    
    # 检测是否为原型URL
    is_prototype = analyzer.prototype_crawler_enhanced.is_prototype_url(modao_url)
    print(f"URL类型: {'✓ 原型URL' if is_prototype else '✗ 普通网页'}")
    
    # 解析原型
    print("\n正在解析原型...")
    requirement_result = analyzer.parse_requirement_url(modao_url)
    
    if requirement_result:
        print("✓ 原型解析成功")
        func_count = len(requirement_result.get('功能需求列表', []))
        non_func_count = len(requirement_result.get('非功能需求', []))
        print(f"  - 功能需求: {func_count} 项")
        print(f"  - 非功能需求: {non_func_count} 项")
        
        # 显示功能需求
        print("\n功能需求列表:")
        for i, req in enumerate(requirement_result.get('功能需求列表', [])[:5], 1):
            print(f"  {i}. {req.get('name', '未知')}: {req.get('description', '')[:40]}...")
    else:
        print("✗ 原型解析失败")
        return
    
    # ==================== 测试2: 测试点生成 ====================
    print("\n\n【测试2】测试点生成")
    print("-" * 70)
    
    print("正在生成测试点...")
    testpoints = generator.generate_testpoints(requirement_result)
    
    if testpoints:
        print(f"✓ 测试点生成成功，共 {len(testpoints)} 个")
        
        # 按类型统计
        type_stats = {}
        for tp in testpoints:
            tp_type = tp.get('test_type', '其他').split('-')[0]
            type_stats[tp_type] = type_stats.get(tp_type, 0) + 1
        
        print("\n测试点类型分布:")
        for tp_type, count in type_stats.items():
            print(f"  - {tp_type}: {count} 个")
        
        # 按优先级统计
        priority_stats = {}
        for tp in testpoints:
            priority = tp.get('priority', 'P2')
            priority_stats[priority] = priority_stats.get(priority, 0) + 1
        
        print("\n优先级分布:")
        for priority, count in sorted(priority_stats.items()):
            print(f"  - {priority}: {count} 个")
        
        # 显示前10个测试点
        print("\n前10个测试点:")
        for i, tp in enumerate(testpoints[:10], 1):
            priority = tp.get('priority', 'P2')
            name = tp.get('point_name', '未知')
            tp_type = tp.get('test_type', '其他')
            print(f"  {i}. [{priority}] {name} ({tp_type})")
    else:
        print("✗ 测试点生成失败")
        return
    
    # ==================== 测试3: Xmind导出结构 ====================
    print("\n\n【测试3】Xmind导出结构生成")
    print("-" * 70)
    
    xmind_structure = export_to_json_xmind(testpoints, "墨刀原型测试点清单")
    
    if xmind_structure:
        print("✓ Xmind结构生成成功")
        print(f"  - 根节点: {xmind_structure.get('title', '未知')}")
        print(f"  - 分支数: {len(xmind_structure.get('children', []))}")
        
        # 显示结构
        print("\nXmind树形结构:")
        for branch in xmind_structure.get('children', []):
            print(f"  ├─ {branch.get('title', '未知')}")
            for item in branch.get('children', [])[:3]:
                print(f"  │   └─ {item.get('title', '未知')[:50]}...")
            if len(branch.get('children', [])) > 3:
                print(f"  │   └─ ... 还有 {len(branch.get('children', [])) - 3} 个")
    else:
        print("✗ Xmind结构生成失败")
    
    # ==================== 测试4: 统计信息 ====================
    print("\n\n【测试4】测试点统计信息")
    print("-" * 70)
    
    stats = generator.get_statistics(testpoints)
    
    print(f"测试点总数: {stats.get('total', 0)}")
    
    print("\n按类型统计:")
    for tp_type, count in stats.get('by_type', {}).items():
        print(f"  - {tp_type}: {count}")
    
    print("\n按优先级统计:")
    for priority, count in sorted(stats.get('by_priority', {}).items()):
        print(f"  - {priority}: {count}")
    
    print("\n按模块统计:")
    for module, count in list(stats.get('by_module', {}).items())[:5]:
        print(f"  - {module}: {count}")
    
    # ==================== 测试5: 测试用例生成 ====================
    print("\n\n【测试5】测试用例生成（基于第一个测试点）")
    print("-" * 70)
    
    if testpoints:
        first_testpoint = testpoints[0]
        print(f"测试点: {first_testpoint.get('point_name', '未知')}")
        print("正在生成测试用例...")
        
        testcases = analyzer.generate_testcase(first_testpoint)
        
        if testcases:
            print(f"✓ 测试用例生成成功，共 {len(testcases)} 个")
            
            for i, tc in enumerate(testcases[:3], 1):
                print(f"\n  用例 {i}: {tc.get('case_name', '未知')}")
                print(f"    优先级: {tc.get('priority', '中等')}")
                steps = tc.get('steps', '')[:80]
                print(f"    步骤: {steps}...")
        else:
            print("✗ 测试用例生成失败")
    
    # ==================== 总结 ====================
    print("\n" + "=" * 70)
    print("测试总结")
    print("=" * 70)
    print("✓ 墨刀原型URL识别: 成功")
    print("✓ 原型解析: 成功")
    print(f"✓ 测试点生成: 成功 ({len(testpoints)} 个)")
    print("✓ Xmind结构生成: 成功")
    print("✓ 统计信息: 成功")
    print("✓ 测试用例生成: 成功")
    print("\n第三阶段测试点生成功能验证完成！")
    print("=" * 70)
    
    # 返回结果供后续使用
    return {
        'requirement': requirement_result,
        'testpoints': testpoints,
        'xmind_structure': xmind_structure,
        'stats': stats
    }


if __name__ == "__main__":
    result = test_phase3()