import math
import re

class Calculator:
    def __init__(self):
        """Инициализация калькулятора и настроек операторов."""
        self.last_result = 0.0
        self.operators_info = {
            '+': (1, 'LEFT'),
            '-': (1, 'LEFT'),
            '*': (2, 'LEFT'),
            '/': (2, 'LEFT'),
            '^': (3, 'RIGHT'),
            'u-': (4, 'RIGHT')
        }

    def _tokenize(self, expression: str) -> list:
        """Разбивает строку на состовляющие."""
        token_pattern = re.compile(r'\d+\.?\d*|[a-zA-Z_]+|[+\-*/^()]')
        raw_tokens = token_pattern.findall(expression)
        
        tokens = []
        for t in raw_tokens:
            t_lower = t.lower()
            if t_lower in ('inf', 'nan', '_'):
                tokens.append(t_lower)
            else:
                tokens.append(t)
        return tokens

    def _to_rpn(self, tokens: list) -> list:
        """
        Преобразует инфиксную запись в обратную польскую (RPN) алгоритмом сортировочной станции.
        """
        output_queue = []
        operator_stack = []
        expect_unary = True

        for token in tokens:
            if self._is_number(token):
                output_queue.append(float(token))
                expect_unary = False
            
            elif token == '_':
                output_queue.append(self.last_result)
                expect_unary = False
                
            elif token in ('inf', 'nan'):
                output_queue.append(float(token))
                expect_unary = False
            
            elif token == '(':
                operator_stack.append(token)
                expect_unary = True
            
            elif token == ')':
                while operator_stack and operator_stack[-1] != '(':
                    output_queue.append(operator_stack.pop())
                
                if not operator_stack:
                    raise ValueError("Несогласованные скобки")
                operator_stack.pop()
                expect_unary = False
            
            elif token in self.operators_info:
                curr_op = 'u-' if token == '-' and expect_unary else token
                p1, assoc = self.operators_info[curr_op]
                while (operator_stack and 
                       operator_stack[-1] in self.operators_info and
                       self._should_pop(p1, assoc, self.operators_info[operator_stack[-1]][1])):
                    output_queue.append(operator_stack.pop())
                
                operator_stack.append(curr_op)
                expect_unary = True
            else:
                raise ValueError(f"Неизвестный токен: {token}")

        while operator_stack:
            op = operator_stack.pop()
            if op == '(':
                raise ValueError("Несогласованные скобки")
            output_queue.append(op)

        return output_queue

    @staticmethod
    def _is_number(token: str) -> bool:
        """Быстрая проверка числа."""
        try:
            float(token)
            return token[0].isdigit() or token[0] == '.'
        except (ValueError, IndexError):
            return False

    @staticmethod
    def _should_pop(p1: int, assoc: str, p2_assoc: str) -> bool:
        """Вспомогательный метод для условия pop'а."""
        p2 = p2_assoc if isinstance(p2_assoc, int) else 0
        return (assoc == 'LEFT' and p1 <= p2) or (assoc == 'RIGHT' and p1 < p2)

    @staticmethod
    def _safe_div(a: float, b: float) -> float:
        """Обработка деления c учетом бесконечностей."""
        if b == 0:
            return float('inf') if a > 0 else (float('-inf') if a < 0 else float('nan'))
        return a / b

    def _evaluate_rpn(self, rpn_queue: list) -> float:
        """Вычисляет результат из очереди RPN."""
        stack = []
        
        operations = {
            '+': lambda a, b: a + b,
            '-': lambda a, b: a - b,
            '*': lambda a, b: a * b,
            '/': self._safe_div,
            '^': lambda a, b: math.pow(a, b) if not (math.isnan(a) or math.isnan(b)) else float('nan'),
            'u-': lambda x: -x
        }

        for token in rpn_queue:
            if isinstance(token, float):
                stack.append(token)
            
            elif token == 'u-':
                if not stack:
                    raise ValueError("Ошибка операции")
                stack.append(-stack.pop())
            
            elif token in operations:
                if len(stack) < 2:
                    raise ValueError("Недостаточно операндов")
                b = stack.pop()
                a = stack.pop()

                if token == '+':
                    stack.append(a + b)
                elif token == '-':
                    stack.append(a - b)
                elif token == '*':
                    stack.append(a * b)
                elif token == '/':
                    stack.append(self._safe_div(a, b))
                elif token == '^':
                    try:
                        stack.append(math.pow(a, b))
                    except ValueError:
                        stack.append(float('nan'))
        
        if len(stack) != 1:
            raise ValueError("Некорректное выражение" if stack else None) or 0.0
            
        return stack[0]

    def calculate(self, expression: str) -> float:
        """Основной метод вычисления."""
        expression = expression.strip()
        if not expression:
            return 0.0
            
        try:
            tokens = self._tokenize(expression)
            rpn_queue = self._to_rpn(tokens)
            result = self._evaluate_rpn(rpn_queue)
            self.last_result = result
            return result
        except Exception as e:
            raise ValueError(str(e))

    def run_interactive(self):
        """Интерактивный режим."""
        print("=== Интерактивный Калькулятор ===")
        print("Операции: +, -, *, /, ^ (степень)")
        print("Скобки, унарный минус, inf, nan, _ (предыдущий результат)")
        print("Введите 'exit' для выхода\n")

        while True:
            try:
                user_input = input(">>> ").strip()
                if not user_input:
                    continue
                if user_input.lower() in ('exit', 'quit'):
                    print("До свидания!")
                    break
                
                result = self.calculate(user_input)
                print(result)

            except ValueError as e:
                print(f"Ошибка: {e}")
            except OverflowError:
                print("Ошибка: Переполнение")
            except KeyboardInterrupt:
                print("\nПрограмма прервана")
                break
            except Exception as e:
                print(f"Ошибка: {e}")

if __name__ == "__main__":
    calc = Calculator()
    calc.run_interactive()