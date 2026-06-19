"""
修复建议生成模块
Fix Suggester Module
分析测试错误并生成修复建议报告
"""
import os
import re
from datetime import datetime
from typing import Optional, List, Dict


class FixSuggester:
    """
    修复建议生成器类
    
    分析错误类型和错误信息，提供常见修复方案建议
    """
    
    # 常见错误类型与修复建议映射
    ERROR_SOLUTIONS = {
        "AssertionError": {
            "description": "断言失败，预期结果与实际结果不符",
            "solutions": [
                "检查断言条件是否正确，预期值是否符合实际业务逻辑",
                "使用 print() 或调试工具查看实际值",
                "检查测试数据是否正确初始化",
                "验证被测试函数的返回值是否符合预期",
                "检查是否存在浮点数精度问题，考虑使用近似比较"
            ]
        },
        "AttributeError": {
            "description": "属性错误，对象没有指定的属性或方法",
            "solutions": [
                "检查对象是否正确初始化",
                "确认属性名拼写是否正确",
                "使用 hasattr() 检查属性是否存在",
                "检查是否在正确的对象上调用方法",
                "查看类定义，确认属性是否在 __init__ 中定义"
            ]
        },
        "TypeError": {
            "description": "类型错误，操作或函数应用于不适当类型的对象",
            "solutions": [
                "检查函数参数类型是否正确",
                "确认是否传递了正确数量的参数",
                "检查是否对 None 值进行了操作",
                "验证数据类型转换是否正确",
                "检查是否混用了不兼容的类型"
            ]
        },
        "ValueError": {
            "description": "值错误，操作或函数接收到正确类型但不合适的值",
            "solutions": [
                "检查输入值是否在有效范围内",
                "验证数据格式是否正确",
                "检查字符串转换是否有效",
                "确认数值参数是否符合约束条件"
            ]
        },
        "KeyError": {
            "description": "键错误，字典中不存在指定的键",
            "solutions": [
                "检查键名拼写是否正确",
                "使用 dict.get() 方法并提供默认值",
                "使用 'in' 操作符检查键是否存在",
                "验证字典是否正确初始化",
                "检查数据来源是否正确"
            ]
        },
        "IndexError": {
            "description": "索引错误，序列索引超出范围",
            "solutions": [
                "检查索引值是否在有效范围内",
                "验证列表/数组长度",
                "使用 len() 检查序列长度",
                "考虑使用负索引或切片操作",
                "检查循环边界条件"
            ]
        },
        "ImportError": {
            "description": "导入错误，无法导入模块或对象",
            "solutions": [
                "检查模块名拼写是否正确",
                "确认模块是否已安装（pip install）",
                "检查 Python 路径配置",
                "验证 __init__.py 文件是否存在",
                "检查相对导入和绝对导入的使用"
            ]
        },
        "ModuleNotFoundError": {
            "description": "模块未找到错误",
            "solutions": [
                "使用 pip install 安装缺失的模块",
                "检查模块名是否正确",
                "确认虚拟环境是否激活",
                "检查 requirements.txt 是否包含该依赖"
            ]
        },
        "FileNotFoundError": {
            "description": "文件未找到错误",
            "solutions": [
                "检查文件路径是否正确",
                "确认文件是否存在",
                "使用 os.path.exists() 验证路径",
                "检查工作目录是否正确",
                "考虑使用绝对路径"
            ]
        },
        "PermissionError": {
            "description": "权限错误，操作需要更高权限",
            "solutions": [
                "检查文件/目录权限设置",
                "确认是否有写入权限",
                "检查文件是否被其他程序占用",
                "考虑使用管理员权限运行"
            ]
        },
        "NameError": {
            "description": "名称错误，变量或函数未定义",
            "solutions": [
                "检查变量名拼写是否正确",
                "确认变量是否在使用前已定义",
                "检查作用域问题（局部/全局变量）",
                "验证导入语句是否正确"
            ]
        },
        "ZeroDivisionError": {
            "description": "除零错误",
            "solutions": [
                "添加除数为零的检查",
                "使用 try-except 捕获异常",
                "验证输入数据的有效性",
                "考虑使用默认值或特殊处理"
            ]
        },
        "RecursionError": {
            "description": "递归错误，超过最大递归深度",
            "solutions": [
                "检查递归终止条件是否正确",
                "考虑使用迭代替代递归",
                "优化递归逻辑，减少调用深度",
                "使用 functools.lru_cache 优化递归"
            ]
        }
    }
    
    def __init__(self, report_dir: str = None, report_file: str = "fix_suggestions.md"):
        """
        初始化修复建议生成器
        
        Args:
            report_dir: 报告文件存储目录，默认为 tests/logs
            report_file: 报告文件名，默认为 fix_suggestions.md
        """
        # 设置报告目录路径
        if report_dir is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.report_dir = os.path.join(current_dir, "logs")
        else:
            self.report_dir = report_dir
        
        # 确保报告目录存在
        os.makedirs(self.report_dir, exist_ok=True)
        
        # 报告文件完整路径
        self.report_file = os.path.join(self.report_dir, report_file)
        
        # 存储错误记录
        self.error_records: List[Dict] = []
    
    def analyze_error(
        self,
        test_name: str,
        error_type: str,
        error_message: str,
        stack_trace: Optional[str] = None
    ) -> Dict:
        """
        分析错误并生成修复建议
        
        Args:
            test_name: 测试名称
            error_type: 错误类型
            error_message: 错误消息
            stack_trace: 堆栈跟踪信息，可选
        
        Returns:
            Dict: 包含错误分析和修复建议的字典
        """
        # 获取错误类型的解决方案
        solution_info = self.ERROR_SOLUTIONS.get(
            error_type,
            {
                "description": f"未知错误类型: {error_type}",
                "solutions": [
                    "检查错误消息了解具体原因",
                    "查看堆栈跟踪定位问题位置",
                    "搜索相关文档或社区解决方案",
                    "考虑添加更详细的日志输出"
                ]
            }
        )
        
        # 构建分析结果
        analysis = {
            "test_name": test_name,
            "error_type": error_type,
            "error_message": error_message,
            "description": solution_info["description"],
            "solutions": solution_info["solutions"],
            "stack_trace": stack_trace,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # 添加额外分析
        analysis["additional_hints"] = self._generate_additional_hints(
            error_type,
            error_message,
            stack_trace
        )
        
        # 记录错误
        self.error_records.append(analysis)
        
        return analysis
    
    def _generate_additional_hints(
        self,
        error_type: str,
        error_message: str,
        stack_trace: Optional[str] = None
    ) -> List[str]:
        """
        根据错误详情生成额外的修复提示
        
        Args:
            error_type: 错误类型
            error_message: 错误消息
            stack_trace: 堆栈跟踪信息
        
        Returns:
            List[str]: 额外的修复提示列表
        """
        hints = []
        
        # 分析错误消息中的关键信息
        if error_message:
            # 检查是否涉及 None 值
            if "None" in str(error_message) or "none" in str(error_message).lower():
                hints.append("检测到可能涉及 None 值，建议添加空值检查")
            
            # 检查是否涉及类型问题
            if "type" in str(error_message).lower():
                hints.append("检测到类型相关问题，建议使用 type() 或 isinstance() 检查类型")
            
            # 检查是否涉及参数问题
            if "argument" in str(error_message).lower() or "parameter" in str(error_message).lower():
                hints.append("检测到参数相关问题，建议检查函数签名和调用参数")
        
        # 分析堆栈信息
        if stack_trace:
            # 提取文件名和行号
            file_matches = re.findall(r'File "([^"]+)", line (\d+)', stack_trace)
            if file_matches:
                hints.append(f"错误位置: 文件 {file_matches[0][0]}, 第 {file_matches[0][1]} 行")
        
        return hints
    
    def generate_report(self) -> str:
        """
        生成修复建议报告文件
        
        Returns:
            str: 报告文件路径
        """
        if not self.error_records:
            return ""
        
        # 构建报告内容
        report_lines = [
            "# 测试错误修复建议报告",
            f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n",
            f"错误总数: {len(self.error_records)}\n",
            "---\n"
        ]
        
        # 添加每个错误的详细信息
        for i, record in enumerate(self.error_records, 1):
            report_lines.extend([
                f"\n## 错误 {i}: {record['test_name']}\n",
                f"- **错误类型**: `{record['error_type']}`",
                f"- **错误描述**: {record['description']}",
                f"- **错误消息**: {record['error_message']}",
                f"- **发生时间**: {record['timestamp']}\n",
                "### 修复建议\n"
            ])
            
            # 添加解决方案
            for j, solution in enumerate(record['solutions'], 1):
                report_lines.append(f"{j}. {solution}")
            
            # 添加额外提示
            if record['additional_hints']:
                report_lines.append("\n### 额外提示\n")
                for hint in record['additional_hints']:
                    report_lines.append(f"- {hint}")
            
            # 添加堆栈信息
            if record['stack_trace']:
                report_lines.extend([
                    "\n### 堆栈跟踪\n",
                    "```\n" + record['stack_trace'] + "\n```\n"
                ])
            
            report_lines.append("\n---\n")
        
        # 添加统计摘要
        report_lines.extend([
            "\n## 错误统计摘要\n"
        ])
        
        # 统计各类错误数量
        error_counts = {}
        for record in self.error_records:
            error_type = record['error_type']
            error_counts[error_type] = error_counts.get(error_type, 0) + 1
        
        for error_type, count in sorted(error_counts.items(), key=lambda x: x[1], reverse=True):
            report_lines.append(f"- {error_type}: {count} 次")
        
        # 写入报告文件
        report_content = "\n".join(report_lines)
        with open(self.report_file, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        return os.path.abspath(self.report_file)
    
    def get_error_count(self) -> int:
        """
        获取记录的错误总数
        
        Returns:
            int: 错误记录数量
        """
        return len(self.error_records)
    
    def clear_records(self) -> None:
        """
        清空错误记录
        """
        self.error_records.clear()
    
    def get_report_path(self) -> str:
        """
        获取报告文件路径
        
        Returns:
            str: 报告文件的绝对路径
        """
        return os.path.abspath(self.report_file)


# 创建全局默认实例
default_fix_suggester = FixSuggester()