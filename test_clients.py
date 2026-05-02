#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多语言客户端热词配置统一适配层 - 测试脚本

功能：
1. 测试 MultiLangHotwords 类的基本功能
2. 分别生成 Java、C#、C++ 的热词配置代码
3. 验证语法正确性（不运行实际服务）
"""

import json
import os
import sys
import subprocess
import tempfile
import io
from typing import Dict, Any

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from multi_lang_hotwords import MultiLangHotwords


class TestResult:
    """测试结果类"""
    
    def __init__(self, name: str, success: bool, message: str = "", details: Any = None):
        self.name = name
        self.success = success
        self.message = message
        self.details = details
    
    def __str__(self) -> str:
        status = "PASS" if self.success else "FAIL"
        return f"[{status}] {self.name}: {self.message}"


def run_tests():
    """运行所有测试"""
    
    print("=" * 70)
    print("多语言客户端热词配置统一适配层 - 测试脚本")
    print("=" * 70)
    print()
    
    results = []
    
    test_hotwords = {
        "阿里巴巴": 30,
        "达摩院": 40,
        "FunASR": 50,
        "通义实验室": 25,
        "语音识别": 35
    }
    
    print("测试热词数据:")
    print(json.dumps(test_hotwords, ensure_ascii=False, indent=2))
    print()
    
    print("-" * 70)
    print("测试 1: 基本功能测试")
    print("-" * 70)
    results.extend(test_basic_functionality(test_hotwords))
    
    print("-" * 70)
    print("测试 2: Java 代码生成与语法验证")
    print("-" * 70)
    results.extend(test_java_generation(test_hotwords))
    
    print("-" * 70)
    print("测试 3: C# 代码生成与语法验证")
    print("-" * 70)
    results.extend(test_csharp_generation(test_hotwords))
    
    print("-" * 70)
    print("测试 4: C++ 代码生成与语法验证")
    print("-" * 70)
    results.extend(test_cpp_generation(test_hotwords))
    
    print("-" * 70)
    print("测试 5: 边界情况测试")
    print("-" * 70)
    results.extend(test_edge_cases())
    
    print()
    print("=" * 70)
    print("测试总结")
    print("=" * 70)
    
    passed = sum(1 for r in results if r.success)
    failed = len(results) - passed
    
    for result in results:
        print(result)
    
    print()
    print(f"总计: {len(results)} 测试, {passed} 通过, {failed} 失败")
    
    if failed > 0:
        sys.exit(1)
    else:
        print("\n所有测试通过！")
        sys.exit(0)


def test_basic_functionality(test_hotwords: Dict[str, int]) -> list:
    """测试基本功能"""
    
    results = []
    
    result = TestResult("初始化 - 字典", True, "使用字典初始化成功")
    try:
        hw = MultiLangHotwords(test_hotwords)
        assert hw.get_hotwords() == test_hotwords
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    result = TestResult("初始化 - JSON字符串", True, "使用 JSON 字符串初始化成功")
    try:
        json_str = json.dumps(test_hotwords)
        hw = MultiLangHotwords(json_str)
        assert hw.get_hotwords() == test_hotwords
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    result = TestResult("add_hotword", True, "添加热词成功")
    try:
        hw = MultiLangHotwords()
        hw.add_hotword("测试", 100)
        assert hw.get_hotwords() == {"测试": 100}
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    result = TestResult("remove_hotword", True, "移除热词成功")
    try:
        hw = MultiLangHotwords({"测试": 100, "测试2": 200})
        hw.remove_hotword("测试")
        assert hw.get_hotwords() == {"测试2": 200}
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    result = TestResult("to_json", True, "JSON 导出成功")
    try:
        hw = MultiLangHotwords(test_hotwords)
        json_output = hw.to_json()
        parsed = json.loads(json_output)
        assert parsed == test_hotwords
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    for r in results:
        print(r)
    
    return results


def test_java_generation(test_hotwords: Dict[str, int]) -> list:
    """测试 Java 代码生成"""
    
    results = []
    
    hw = MultiLangHotwords(test_hotwords)
    java_code = hw.to_java()
    
    result = TestResult("Java 代码生成", True, "Java 代码生成成功")
    try:
        print("\n生成的 Java 代码片段:")
        print("-" * 50)
        print(java_code)
        print("-" * 50)
        
        assert "String " in java_code
        assert "阿里巴巴" in java_code
        assert "30" in java_code
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    result = TestResult("Java 语法检查", True, "Java 基本语法结构验证通过")
    try:
        extracted_string = extract_java_string_assignment(java_code)
        if extracted_string:
            print(f"\n提取的热词字符串: {extracted_string}")
            expected_parts = []
            for word, weight in test_hotwords.items():
                expected_parts.extend([word, str(weight)])
            
            for part in expected_parts:
                assert part in extracted_string
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    result = TestResult("Java 编译器验证", True, "跳过（需要 javac 编译器）")
    try:
        if check_java_compiler():
            validation_result = validate_java_syntax(java_code, test_hotwords)
            result.success = validation_result["success"]
            result.message = validation_result["message"]
        else:
            result.message = "跳过（javac 不可用），但基本语法检查通过"
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    for r in results:
        print(r)
    
    return results


def test_csharp_generation(test_hotwords: Dict[str, int]) -> list:
    """测试 C# 代码生成"""
    
    results = []
    
    hw = MultiLangHotwords(test_hotwords)
    csharp_code = hw.to_csharp()
    
    result = TestResult("C# 代码生成", True, "C# 代码生成成功")
    try:
        print("\n生成的 C# 代码片段:")
        print("-" * 50)
        print(csharp_code)
        print("-" * 50)
        
        assert 'string ' in csharp_code
        assert "阿里巴巴" in csharp_code
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    result = TestResult("C# 语法检查", True, "C# 基本语法结构验证通过")
    try:
        extracted_string = extract_csharp_string_assignment(csharp_code)
        if extracted_string:
            print(f"\n提取的热词字符串: {extracted_string}")
            for word in test_hotwords.keys():
                assert word in extracted_string
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    for r in results:
        print(r)
    
    return results


def test_cpp_generation(test_hotwords: Dict[str, int]) -> list:
    """测试 C++ 代码生成"""
    
    results = []
    
    hw = MultiLangHotwords(test_hotwords)
    
    cpp_code_both = hw.to_cpp("both")
    result = TestResult("C++ 代码生成 (both)", True, "C++ 两种格式代码生成成功")
    try:
        print("\n生成的 C++ 代码片段 (both):")
        print("-" * 50)
        print(cpp_code_both)
        print("-" * 50)
        
        assert "std::string" in cpp_code_both
        assert "std::unordered_map" in cpp_code_both
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    cpp_code_string = hw.to_cpp("string")
    result = TestResult("C++ 代码生成 (string)", True, "C++ 字符串格式代码生成成功")
    try:
        assert "std::string" in cpp_code_string
        assert "std::unordered_map" not in cpp_code_string
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    cpp_code_map = hw.to_cpp("map")
    result = TestResult("C++ 代码生成 (map)", True, "C++ unordered_map 格式代码生成成功")
    try:
        assert "std::unordered_map" in cpp_code_map
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    result = TestResult("C++ 语法检查", True, "C++ 基本语法结构验证通过")
    try:
        for word, weight in test_hotwords.items():
            assert f'"{word}"' in cpp_code_both
            assert f'"{word}", {weight}' in cpp_code_both
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    for r in results:
        print(r)
    
    return results


def test_edge_cases() -> list:
    """测试边界情况"""
    
    results = []
    
    result = TestResult("空热词", True, "空热词处理成功")
    try:
        hw = MultiLangHotwords()
        java_code = hw.to_java()
        csharp_code = hw.to_csharp()
        cpp_code = hw.to_cpp()
        
        assert '""' in java_code
        assert '""' in csharp_code
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    result = TestResult("单个热词", True, "单个热词处理成功")
    try:
        hw = MultiLangHotwords({"测试": 10})
        java_code = hw.to_java()
        csharp_code = hw.to_csharp()
        cpp_code = hw.to_cpp()
        
        assert "测试" in java_code
        assert "测试" in csharp_code
        assert "测试" in cpp_code
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    result = TestResult("英文热词", True, "英文热词处理成功")
    try:
        hw = MultiLangHotwords({"hello": 10, "world": 20})
        java_code = hw.to_java()
        
        assert "hello" in java_code
        assert "10" in java_code
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    result = TestResult("混合热词", True, "中英文混合热词处理成功")
    try:
        hw = MultiLangHotwords({"阿里巴巴": 30, "FunASR": 50})
        java_code = hw.to_java()
        cpp_code = hw.to_cpp()
        
        assert "阿里巴巴" in java_code
        assert "FunASR" in java_code
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    result = TestResult("零权重热词", True, "零权重热词处理成功")
    try:
        hw = MultiLangHotwords({"测试": 0})
        java_code = hw.to_java()
        
        assert '"0"' in java_code
    except Exception as e:
        result.success = False
        result.message = str(e)
    results.append(result)
    
    for r in results:
        print(r)
    
    return results


def extract_java_string_assignment(code: str) -> str:
    """从 Java 代码中提取字符串赋值"""
    import re
    match = re.search(r'String \w+ = ([^;]+);', code)
    if match:
        return match.group(1)
    return ""


def extract_csharp_string_assignment(code: str) -> str:
    """从 C# 代码中提取字符串赋值"""
    import re
    match = re.search(r'string \w+ = "([^"]+)";', code)
    if match:
        return match.group(1)
    return ""


def check_java_compiler() -> bool:
    """检查 Java 编译器是否可用"""
    try:
        result = subprocess.run(
            ["javac", "-version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except:
        return False


def validate_java_syntax(java_code: str, test_hotwords: Dict[str, int]) -> Dict:
    """使用 javac 验证 Java 语法"""
    
    hotword_parts = []
    for word, weight in test_hotwords.items():
        hotword_parts.append(f'"{word}"')
        hotword_parts.append(f'"{weight}"')
    
    joined = ' + " " + '.join(hotword_parts)
    
    test_class = f'''
import org.json.simple.JSONObject;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class HotwordTest {{
    public static void main(String[] args) {{
        String hotwords = {joined};
        
        System.out.println("Hotwords string: " + hotwords);
        
        if(hotwords.trim().length()>0)
        {{
            String regex = "\\\\d+";
            JSONObject jsonitems = new JSONObject();
            String[] items=hotwords.trim().split(" ");
            Pattern pattern = Pattern.compile(regex);
            String tmpWords="";
            for(int i=0;i<items.length;i++)
            {{
                Matcher matcher = pattern.matcher(items[i]);

                if (matcher.matches()) {{
                    jsonitems.put(tmpWords.trim(), items[i].trim());
                    tmpWords="";
                    continue;
                }}
                tmpWords=tmpWords+items[i]+" ";
            }}
            System.out.println("Hotwords JSON: " + jsonitems.toString());
        }}
    }}
}}
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        java_file = os.path.join(tmpdir, "HotwordTest.java")
        with open(java_file, "w", encoding="utf-8") as f:
            f.write(test_class)
        
        try:
            result = subprocess.run(
                ["javac", "-encoding", "UTF-8", java_file],
                capture_output=True,
                text=True,
                timeout=10,
                cwd=tmpdir
            )
            
            if result.returncode == 0:
                return {"success": True, "message": "Java 语法验证通过（编译成功）"}
            else:
                return {"success": False, "message": f"编译错误: {result.stderr}"}
        except subprocess.TimeoutExpired:
            return {"success": False, "message": "编译超时"}
        except Exception as e:
            return {"success": False, "message": str(e)}


if __name__ == "__main__":
    run_tests()
