import math
from dataclasses import field

import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


@ft.control
class ScientificButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.GREY_800
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.scientific_mode = False
        self.width = 350
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=32)

        # 科学計算用のボタン行（初期状態は非表示）
        self.scientific_rows = [
            ft.Row(
                controls=[
                    ScientificButton(content="sin", on_click=self.button_clicked),
                    ScientificButton(content="cos", on_click=self.button_clicked),
                    ScientificButton(content="tan", on_click=self.button_clicked),
                    ScientificButton(content="√x", on_click=self.button_clicked),
                ]
            ),
            ft.Row(
                controls=[
                    ScientificButton(content="log", on_click=self.button_clicked),
                    ScientificButton(content="ln", on_click=self.button_clicked),
                    ScientificButton(content="x²", on_click=self.button_clicked),
                    ScientificButton(content="x!", on_click=self.button_clicked),
                ]
            ),
            ft.Row(
                controls=[
                    ScientificButton(content="π", on_click=self.button_clicked),
                    ScientificButton(content="e", on_click=self.button_clicked),
                    ScientificButton(content="1/x", on_click=self.button_clicked),
                    ScientificButton(content="|x|", on_click=self.button_clicked),
                ]
            ),
        ]

        self.scientific_container = ft.Column(
            controls=self.scientific_rows,
            visible=self.scientific_mode,
        )

        # モード切替ボタン
        self.mode_button = ft.TextButton(
            content="科学計算モードに切替",
            on_click=self.toggle_mode,
            style=ft.ButtonStyle(color=ft.Colors.ORANGE),
        )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.mode_button],
                    alignment=ft.MainAxisAlignment.START,
                ),
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),
                self.scientific_container,
                ft.Row(
                    controls=[
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    def toggle_mode(self, e):
        self.scientific_mode = not self.scientific_mode
        self.scientific_container.visible = self.scientific_mode
        self.mode_button.content = (
            "通常モードに戻す" if self.scientific_mode else "科学計算モードに切替"
        )
        self.update()

    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")

        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                self.result.value = "0." if data == "." else data
                self.new_operand = False
            elif not (data == "." and "." in str(self.result.value)):
                self.result.value = str(self.result.value) + data

        elif data in ("+", "-", "*", "/"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = 0
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data == "=":
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()

        elif data == "%":
            self.result.value = str(self.format_number(float(self.result.value) / 100))
            self.reset()

        elif data == "+/-":
            val = float(self.result.value)
            if val > 0:
                self.result.value = "-" + str(self.result.value)
            elif val < 0:
                self.result.value = str(self.format_number(abs(val)))

        # --- 科学計算機能 ---
        elif data in ("sin", "cos", "tan", "√x", "log", "ln", "x²", "x!", "1/x", "|x|"):
            self.result.value = str(
                self.calculate_scientific(float(self.result.value), data)
            )
            self.new_operand = True

        elif data == "π":
            self.result.value = str(self.format_number(math.pi))
            self.new_operand = False

        elif data == "e":
            self.result.value = str(self.format_number(math.e))
            self.new_operand = False

        self.update()

    def calculate_scientific(self, value, func):
        try:
            if func == "sin":
                # 度数法(deg)として計算
                res = math.sin(math.radians(value))
            elif func == "cos":
                res = math.cos(math.radians(value))
            elif func == "tan":
                res = math.tan(math.radians(value))
            elif func == "√x":
                if value < 0:
                    return "Error"
                res = math.sqrt(value)
            elif func == "log":
                if value <= 0:
                    return "Error"
                res = math.log10(value)
            elif func == "ln":
                if value <= 0:
                    return "Error"
                res = math.log(value)
            elif func == "x²":
                res = value ** 2
            elif func == "x!":
                if value < 0 or value % 1 != 0:
                    return "Error"
                res = math.factorial(int(value))
            elif func == "1/x":
                if value == 0:
                    return "Error"
                res = 1 / value
            elif func == "|x|":
                res = abs(value)
            else:
                return value

            # 浮動小数点の微小誤差を丸めて整形
            return self.format_number(round(res, 10))
        except Exception:
            return "Error"

    def format_number(self, num):
        if num % 1 == 0:
            return int(num)
        else:
            return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)
        elif operator == "-":
            return self.format_number(operand1 - operand2)
        elif operator == "*":
            return self.format_number(operand1 * operand2)
        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ（科学計算対応）"
    calc = CalculatorApp()
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)