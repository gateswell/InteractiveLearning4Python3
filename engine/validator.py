import re
import ast

class ResultValidator:
    def check(self, output, expected, validation_type='output'):
        if validation_type == 'output':
            return self._check_output(output, expected)
        elif validation_type == 'contains':
            return self._check_contains(output, expected)
        elif validation_type == 'regex':
            return self._check_regex(output, expected)
        elif validation_type == 'function':
            return self._check_function(output, expected)
        return False
    
    def _check_output(self, output, expected):
        output_clean = output.strip().lower()
        if isinstance(expected, str):
            expected_clean = expected.strip().lower()
        elif isinstance(expected, list):
            expected_clean = [str(e).strip().lower() for e in expected]
            output_lines = [l.strip().lower() for l in output_clean.split('\n') if l.strip()]
            return output_lines == expected_clean
        else:
            expected_clean = str(expected).strip().lower()
        return output_clean == expected_clean
    
    def _check_contains(self, output, expected):
        output_clean = output.strip().lower()
        if isinstance(expected, list):
            return all(str(e).strip().lower() in output_clean for e in expected)
        return str(expected).strip().lower() in output_clean
    
    def _check_regex(self, output, expected):
        if isinstance(expected, list):
            return all(re.search(pattern, output, re.IGNORECASE | re.MULTILINE) for pattern in expected)
        return bool(re.search(expected, output, re.IGNORECASE | re.MULTILINE))
    
    def _check_function(self, output, expected):
        try:
            result = eval(output.strip())
            if isinstance(expected, (int, float)):
                return abs(float(result) - float(expected)) < 0.001
            return str(result).strip().lower() == str(expected).strip().lower()
        except:
            return False
    
    def analyze_error(self, code, error_msg, error_type):
        analysis = {
            'type': error_type,
            'message': error_msg,
            'suggestions': []
        }
        
        if error_type == 'syntaxerror':
            analysis['suggestions'] = self._analyze_syntax_error(code, error_msg)
        elif error_type == 'indentationerror':
            analysis['suggestions'] = ['Python使用缩进来组织代码块', '确保同一代码块内的缩进一致', '建议使用4个空格作为缩进']
        elif error_type == 'nameerror':
            analysis['suggestions'] = self._analyze_name_error(code, error_msg)
        elif error_type == 'typeerror':
            analysis['suggestions'] = self._analyze_type_error(code, error_msg)
        
        return analysis
    
    def _analyze_syntax_error(self, code, error_msg):
        suggestions = []
        if 'EOF' in error_msg:
            suggestions.append('代码未完整，检查是否有未闭合的括号、引号或三引号')
        if 'invalid syntax' in error_msg:
            suggestions.append('语法错误，检查冒号、括号、引号是否正确配对')
        if ':' in error_msg.lower():
            suggestions.append('确保if/for/while/def/class等语句末尾有冒号')
        return suggestions if suggestions else ['检查错误提示的行号附近的语法']
    
    def _analyze_name_error(self, code, error_msg):
        match = re.search(r"name '(\w+)' is not defined", error_msg)
        if match:
            var_name = match.group(1)
            return [
                f"变量 '{var_name}' 未定义",
                f"检查是否拼写错误，或者在使用 '{var_name}' 之前已经赋值",
                f"如果是函数名，确认是否已正确定义该函数"
            ]
        return ['变量名未定义，检查拼写和定义顺序']
    
    def _analyze_type_error(self, code, error_msg):
        return [
            '类型不匹配，检查操作数的数据类型',
            '例如：不能将字符串和数字直接相加',
            '使用 type() 函数可以查看变量的类型'
        ]
