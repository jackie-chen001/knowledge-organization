# 第 6 章 模块、文件、JSON 与异常

> 本章目标：会用别人写好的库，会读写文件，会处理 JSON，会看懂报错。
> 预计时间：2 小时

---

## 6.1 模块与导入

Python 的一大优势是有海量的第三方库。用 `import` 引入：

```python
import math

print(math.sqrt(16))    # 4.0
print(math.pi)          # 3.141592653589793
```

只导入需要的部分：

```python
from math import sqrt, pi

print(sqrt(25))   # 5.0
print(pi)         # 3.141592653589793
```

起别名：

```python
import datetime as dt

now = dt.datetime.now()
print(now)
```

### 常用标准库

```python
import random
import datetime
import json
import re
import os

print(random.randint(1, 10))          # 1~10 随机整数
print(datetime.date.today())          # 今天日期
print(os.getcwd())                    # 当前工作目录
```

### 安装第三方库

```bash
pip install requests
```

装完后 `import requests` 就能用。

> 第 8 章会用到 `requests` 调用 HTTP 接口。

---

## 6.2 读写文件

### 读文件

```python
with open("notes.txt", "r", encoding="utf-8") as f:
    content = f.read()

print(content)
```

- `"r"` 表示读取
- `encoding="utf-8"` 处理中文必须加
- `with` 会自动关闭文件，推荐写法

逐行读取：

```python
with open("notes.txt", "r", encoding="utf-8") as f:
    for line in f:
        print(line.strip())
```

### 写文件

```python
with open("output.txt", "w", encoding="utf-8") as f:
    f.write("第一行\n")
    f.write("第二行\n")
```

- `"w"` 表示写入，**会清空原文件**
- `"a"` 表示追加，保留原内容
- 文件不存在会自动创建

---

## 6.3 JSON

JSON 是 API 世界通用的数据格式。Python 用 `json` 模块转换。

### 字典/列表 → JSON 字符串

```python
import json

user = {"name": "小明", "age": 25, "skills": ["Python", "SQL"]}

text = json.dumps(user, ensure_ascii=False, indent=2)
print(text)
```

输出：

```json
{
  "name": "小明",
  "age": 25,
  "skills": [
    "Python",
    "SQL"
  ]
}
```

- `ensure_ascii=False` 让中文正常显示；默认 `True` 会输出 Unicode 转义，例如 `"小明"`（不是乱码，只是转义形式）
- `indent=2` 格式化缩进，方便阅读

### JSON 字符串 → 字典/列表

```python
import json

text = '{"name": "小明", "age": 25}'
data = json.loads(text)

print(data["name"])   # 小明
print(type(data))     # <class 'dict'>
```

### 读写 JSON 文件

```python
import json

# 写入
data = {"users": [{"name": "小明"}, {"name": "小红"}]}
with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# 读取
with open("data.json", "r", encoding="utf-8") as f:
    loaded = json.load(f)

print(loaded["users"][0]["name"])   # 小明
```

记忆口诀：

- 带 `s` 的处理**字符串**：`dumps` / `loads`
- 不带 `s` 的处理**文件**：`dump` / `load`

---

## 6.4 异常处理

程序出错时会「抛出异常」。不处理的话程序会崩溃。

### 看懂报错

```python
print(10 / 0)
```

输出：

```
Traceback (most recent call last):
  File "test.py", line 1, in <module>
    print(10 / 0)
          ~~^~~
ZeroDivisionError: division by zero
```

看最后一行：`ZeroDivisionError: division by zero`，意思是「除以零」。

常见异常：

| 异常 | 含义 |
| --- | --- |
| `SyntaxError` | 语法错误，少括号、少冒号等 |
| `NameError` | 变量名写错或没定义 |
| `TypeError` | 类型不匹配，比如字符串加数字 |
| `KeyError` | 字典里没有这个键 |
| `IndexError` | 列表索引越界 |
| `ValueError` | 值不合法，比如 `int("abc")` |
| `FileNotFoundError` | 文件不存在 |
| `json.JSONDecodeError` | JSON 格式错误 |

### try / except

```python
try:
    number = int("abc")
except ValueError:
    print("转换失败，输入的不是数字")
```

捕获多种异常：

```python
try:
    result = 10 / 0
except ZeroDivisionError:
    print("除数不能为 0")
except Exception as e:
    print(f"其他错误：{e}")
```

`Exception` 是所有普通异常的父类，放最后兜底。

### else 与 finally

```python
try:
    number = int("123")
except ValueError:
    print("转换失败")
else:
    print(f"转换成功：{number}")   # 没出错时执行
finally:
    print("无论如何都会执行")       # 常用于清理资源
```

### 主动抛出异常

```python
def set_age(age):
    if age < 0:
        raise ValueError("年龄不能为负数")
    return age

try:
    set_age(-5)
except ValueError as e:
    print(f"出错了：{e}")
```

### 什么时候该捕获异常

- 能处理的错误才捕获，比如用户输入非法、网络请求失败
- 不要用 `except: pass` 把错误吞掉，否则出了问题完全不知道
- 拿不准时先让程序报错，看清楚再决定怎么处理

---

## 6.5 实际场景：读取配置

```python
import os
from pathlib import Path

# 当前文件所在目录
BASE_DIR = Path(__file__).resolve().parent

# 读取同目录下的文件
config_path = BASE_DIR / "config.json"

if config_path.exists():
    import json
    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)
    print(config)
else:
    print("配置文件不存在：", config_path)
```

`Path` 比字符串拼接路径更安全，跨平台。

---

## 练习

### 练习 1：保存待办事项

把列表保存到 `todos.json`：

```python
todos = [
    {"task": "学习 Python", "done": True},
    {"task": "写 Agent", "done": False},
]
```

然后读回来，打印所有未完成的任务。

### 练习 2：安全除法

写函数 `safe_divide(a, b)`：

- 正常返回结果
- 除数为 0 时返回 `"除数不能为 0"`
- 参数不是数字时返回 `"参数必须是数字"`

### 练习 3：统计文件行数

读取一个文本文件，输出总行数、非空行数。

### 练习 4：解析 JSON 并容错

```python
texts = [
    '{"name": "小明", "age": 25}',
    '不是 JSON',
    '{"name": "小红"}',
]
```

遍历，能解析的打印姓名，不能解析的打印「解析失败」。

---

## 本章小结

- `import` 引入模块，`pip install` 安装第三方库
- `with open(...)` 读写文件，记得 `encoding="utf-8"`
- `json.dumps/loads` 处理字符串，`json.dump/load` 处理文件
- `try/except` 捕获异常，看报错先看最后一行
- 不要用 `except: pass` 掩盖问题

下一章：[类与对象](07-类与对象.md)
