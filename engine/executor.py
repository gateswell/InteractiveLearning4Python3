import sys
import io
import traceback
import re
from contextlib import redirect_stdout, redirect_stderr
import threading

class CodeExecutor:
    DANGEROUS_MODULES = [
        'os', 'subprocess', 'sys', 'shutil', 'socket', 
        'http', 'urllib', 'requests', 'pickle', 'marshal',
        'ctypes', 'importlib', 'multiprocessing', 'threading'
    ]
    
    DANGEROUS_FUNCTIONS = [
        'eval', 'exec', 'compile', '__import__', 'open',
        'input', 'globals', 'locals', 'vars', 'dir'
    ]
    
    MAX_EXECUTION_TIME = 5
    MAX_OUTPUT_LENGTH = 10000
    
    def execute(self, code):
        result = {
            'output': '',
            'error': None,
            'error_type': None
        }
        
        safety_check = self._check_safety(code)
        if not safety_check['safe']:
            result['error'] = safety_check['message']
            result['error_type'] = 'security_error'
            return result
        
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        try:
            safe_globals = self._build_safe_globals()
            
            thread_result: dict[str, Exception | None] = {'exception': None}
            
            def run_code():
                try:
                    with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                        exec(code, safe_globals, {})
                except Exception as e:
                    thread_result['exception'] = e
            
            thread = threading.Thread(target=run_code)
            thread.daemon = True
            thread.start()
            thread.join(timeout=self.MAX_EXECUTION_TIME)
            
            if thread.is_alive():
                result['error'] = '代码执行超时，可能存在无限循环'
                result['error_type'] = 'timeout'
                return result
            
            if thread_result['exception']:
                exc = thread_result['exception']
                exc_type = type(exc).__name__
                exc_msg = str(exc)
                
                tb_lines = traceback.format_exception(type(exc), exc, exc.__traceback__)
                line_info = self._extract_line_info(tb_lines)
                
                result['error'] = f'{exc_type}: {exc_msg}'
                result['error_type'] = exc_type.lower()
                result['line'] = line_info
            else:
                output = stdout_capture.getvalue()
                if len(output) > self.MAX_OUTPUT_LENGTH:
                    output = output[:self.MAX_OUTPUT_LENGTH] + '\n...（输出已截断）'
                result['output'] = output
                
        except Exception as e:
            result['error'] = str(e)
            result['error_type'] = 'unknown'
        
        return result
    
    def _check_safety(self, code):
        dangerous_imports = []
        for mod in self.DANGEROUS_MODULES:
            patterns = [
                rf'import\s+{mod}',
                rf'from\s+{mod}\s+import',
            ]
            for pattern in patterns:
                if re.search(pattern, code):
                    dangerous_imports.append(mod)
        
        if dangerous_imports:
            return {
                'safe': False,
                'message': f'出于安全考虑，不允许导入以下模块: {", ".join(dangerous_imports)}'
            }
        
        return {'safe': True}
    
    def _build_safe_globals(self):
        safe_dict = {
            '__builtins__': {
                'abs': abs,
                'all': all,
                'any': any,
                'ascii': ascii,
                'bin': bin,
                'bool': bool,
                'bytearray': bytearray,
                'bytes': bytes,
                'callable': callable,
                'chr': chr,
                'complex': complex,
                'dict': dict,
                'dir': dir,
                'divmod': divmod,
                'enumerate': enumerate,
                'filter': filter,
                'float': float,
                'format': format,
                'frozenset': frozenset,
                'getattr': getattr,
                'hasattr': hasattr,
                'hash': hash,
                'hex': hex,
                'id': id,
                'int': int,
                'isinstance': isinstance,
                'issubclass': issubclass,
                'iter': iter,
                'len': len,
                'list': list,
                'map': map,
                'max': max,
                'min': min,
                'next': next,
                'object': object,
                'oct': oct,
                'ord': ord,
                'pow': pow,
                'print': print,
                'range': range,
                'repr': repr,
                'reversed': reversed,
                'round': round,
                'set': set,
                'slice': slice,
                'sorted': sorted,
                'str': str,
                'sum': sum,
                'tuple': tuple,
                'type': type,
                'zip': zip,
                'True': True,
                'False': False,
                'None': None,
                'Exception': Exception,
                'ValueError': ValueError,
                'TypeError': TypeError,
                'KeyError': KeyError,
                'IndexError': IndexError,
                'AttributeError': AttributeError,
                'NameError': NameError,
                'RuntimeError': RuntimeError,
                'StopIteration': StopIteration,
            }
        }
        
        import math
        import random
        import datetime
        import json
        import collections
        import itertools
        import functools
        import operator
        
        safe_dict['__builtins__']['math'] = math
        safe_dict['__builtins__']['random'] = random
        safe_dict['__builtins__']['datetime'] = datetime
        safe_dict['__builtins__']['json'] = json
        safe_dict['__builtins__']['collections'] = collections
        safe_dict['__builtins__']['itertools'] = itertools
        safe_dict['__builtins__']['functools'] = functools
        safe_dict['__builtins__']['operator'] = operator
        
        return safe_dict
    
    def _extract_line_info(self, tb_lines):
        for line in tb_lines:
            match = re.search(r'line (\d+)', line)
            if match:
                return int(match.group(1))
        return None
