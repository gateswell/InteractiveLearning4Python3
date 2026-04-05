import random

class ExerciseGenerator:
    EXERCISE_TEMPLATES = {
        'variables': [
            {
                'title': '变量赋值',
                'description': '创建一个变量并赋值',
                'task': '创建一个名为 name 的变量，将你的姓名赋值给它，然后打印出来',
                'expected_contains': ['print'],
                'validation_type': 'contains'
            },
            {
                'title': '变量运算',
                'description': '使用变量进行数学运算',
                'task': '定义两个变量 a=10 和 b=20，计算它们的和并打印结果',
                'expected_output': '30',
                'validation_type': 'output'
            }
        ],
        'strings': [
            {
                'title': '字符串拼接',
                'description': '使用 + 运算符连接字符串',
                'task': '定义两个字符串变量 first="Hello" 和 second="World"，将它们拼接后用空格分隔并打印',
                'expected_output': 'Hello World',
                'validation_type': 'output'
            },
            {
                'title': '字符串方法',
                'description': '使用字符串的内置方法',
                'task': '定义一个字符串 s="python"，将其转换为大写并打印',
                'expected_output': 'PYTHON',
                'validation_type': 'output'
            }
        ],
        'lists': [
            {
                'title': '列表创建和访问',
                'description': '创建列表并访问元素',
                'task': '创建一个包含数字 1, 2, 3, 4, 5 的列表，打印第一个和最后一个元素',
                'expected_output': '1\n5',
                'validation_type': 'output'
            },
            {
                'title': '列表操作',
                'description': '使用 append 和 len 方法',
                'task': '创建一个空列表，依次添加 "apple", "banana", "orange"，然后打印列表长度',
                'expected_output': '3',
                'validation_type': 'output'
            }
        ],
        'loops': [
            {
                'title': 'for 循环',
                'description': '使用 for 循环遍历序列',
                'task': '使用 for 循环打印数字 1 到 5，每个数字占一行',
                'expected_output': '1\n2\n3\n4\n5',
                'validation_type': 'output'
            },
            {
                'title': 'while 循环',
                'description': '使用 while 循环进行重复操作',
                'task': '使用 while 循环计算 1+2+3+...+10 的和并打印',
                'expected_output': '55',
                'validation_type': 'output'
            }
        ],
        'functions': [
            {
                'title': '定义函数',
                'description': '使用 def 关键字定义函数',
                'task': '定义一个函数 greet(name)，返回 "Hello, {name}!"，然后调用 greet("Python") 并打印结果',
                'expected_output': 'Hello, Python!',
                'validation_type': 'output'
            },
            {
                'title': '带默认参数的函数',
                'description': '为函数参数设置默认值',
                'task': '定义一个函数 power(base, exp=2)，返回 base 的 exp 次方，打印 power(3) 和 power(2, 3) 的结果',
                'expected_output': '9\n8',
                'validation_type': 'output'
            }
        ],
        'classes': [
            {
                'title': '创建类',
                'description': '使用 class 关键字定义类',
                'task': '定义一个 Dog 类，包含 name 和 age 属性，以及一个 speak() 方法返回 "Woof!"。创建一个名为 "Buddy"、年龄为 3 的实例，打印它的名字和调用 speak() 的结果',
                'expected_contains': ['class Dog', 'Woof!'],
                'validation_type': 'contains'
            },
            {
                'title': '继承',
                'description': '类的继承机制',
                'task': '定义一个 Animal 类（有 name 属性和 speak 方法），再定义一个 Cat 类继承 Animal，重写 speak 方法返回 "Meow!"。创建 Cat 实例 "Whiskers" 并打印它的名字和叫声',
                'expected_contains': ['class Cat', 'class Animal', 'Meow!'],
                'validation_type': 'contains'
            }
        ],
        'decorators': [
            {
                'title': '简单装饰器',
                'description': '使用装饰器增强函数功能',
                'task': '编写一个装饰器 @timer，计算并打印函数执行时间。用它装饰一个计算 1 到 1000000 求和的函数，并调用该函数',
                'expected_contains': ['def timer', '@timer'],
                'validation_type': 'contains'
            }
        ],
        'generators': [
            {
                'title': '生成器函数',
                'description': '使用 yield 创建生成器',
                'task': '编写一个生成器函数 fibonacci(n)，生成前 n 个斐波那契数。使用它生成前 8 个斐波那契数并打印',
                'expected_output': '0\n1\n1\n2\n3\n5\n8\n13',
                'validation_type': 'output'
            }
        ]
    }
    
    def generate(self, topic, difficulty='easy', attempts=0):
        templates = self.EXERCISE_TEMPLATES.get(topic, [])
        if not templates:
            return self._generate_fallback(topic)
        
        index = min(attempts, len(templates) - 1)
        exercise = templates[index].copy()
        exercise['topic'] = topic
        exercise['difficulty'] = difficulty
        exercise['attempts'] = attempts
        
        if attempts > 0:
            exercise['hint'] = self._get_hint(topic, attempts)
        
        return exercise
    
    def _get_hint(self, topic, attempts):
        hints = {
            'variables': ['使用 = 运算符进行赋值', '使用 print() 函数输出变量值', '变量名要区分大小写'],
            'strings': ['使用 + 拼接字符串', '使用 .upper() 转大写，.lower() 转小写', '使用 f-string 格式化：f"Hello {name}"'],
            'lists': ['使用 [] 创建列表', '使用 append() 添加元素', '索引从 0 开始'],
            'loops': ['for 循环遍历序列', 'while 循环需要条件表达式', '使用 range(start, end) 生成数字序列'],
            'functions': ['使用 def 定义函数', '使用 return 返回值', '参数可以有默认值'],
            'classes': ['使用 class 定义类', '__init__ 是构造方法', 'self 代表实例本身'],
            'decorators': ['装饰器是一个返回函数的函数', '使用 @ 语法糖应用装饰器', '使用 functools.wraps 保留原函数信息'],
            'generators': ['使用 yield 返回值而不是 return', '生成器惰性求值，节省内存', '可以用 for 循环遍历生成器']
        }
        topic_hints = hints.get(topic, ['仔细阅读题目要求', '检查语法是否正确', '尝试分步解决问题'])
        hint_index = min(attempts - 1, len(topic_hints) - 1)
        return topic_hints[hint_index]
    
    def _generate_fallback(self, topic):
        return {
            'title': f'{topic} 练习',
            'description': f'练习 {topic} 相关概念',
            'task': f'编写一段代码展示你对 {topic} 的理解',
            'expected_contains': [],
            'validation_type': 'contains',
            'topic': topic,
            'difficulty': 'medium',
            'hint': '自由发挥，展示你对这个概念的理解'
        }
