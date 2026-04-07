import json
import os
import tkinter as tk
from tkinter import messagebox, ttk


class DistillProfileApp:
    """个人档案蒸馏程序主界面。"""

    def __init__(self, root):
        self.root = root
        self.root.title("个人档案蒸馏程序")
        self.root.geometry("1180x820")
        self.root.minsize(980, 700)

        # 固定保存路径：始终与程序放在同一目录。
        self.profile_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "my_distill_profile.json",
        )

        # 15 类核心字段：键名、显示名称、提示说明。
        self.fields = [
            ("personality_traits", "性格特质", "例如：理性、耐心、讨厌模糊表达"),
            ("thinking_style", "思维方式", "例如：先看整体结构，再看细节"),
            ("learning_habits", "学习习惯", "例如：喜欢分步骤、带示例、先原理后实践"),
            ("communication_preferences", "沟通偏好", "例如：结论先行、简洁明确、少寒暄"),
            ("disliked_content", "厌恶的内容", "例如：空话、套话、无重点、鸡汤表达"),
            ("preferred_style", "喜欢的风格", "例如：结构化、专业、严谨、可执行"),
            ("usage_scenarios", "使用场景", "例如：向 AI 提问、学习、工作拆解、写方案"),
            ("core_identity", "核心身份", "例如：在校计算机专业学生、全栈开发者、AI 算法工程师、产品经理"),
            ("tech_stack", "技术栈/知识领域", "例如：Java 后端、Python 机器学习、Linux 运维、前端 Vue、线性代数"),
            ("output_format_requirements", "输出格式要求", "例如：Markdown 结构化、分章节、列表/表格/代码块、公式用 LaTeX"),
            ("content_depth_requirements", "内容深度要求", "例如：深入底层原理、公式推导、源码实现、拒绝表层解释"),
            ("efficiency_requirements", "效率要求", "例如：结论先行、直接给可执行方案、少铺垫、优先给代码/命令"),
            ("multi_turn_requirements", "多轮对话要求", "例如：记住历史上下文、支持连续提问、不重复已讲内容"),
            ("risk_requirements", "风险/避坑要求", "例如：主动补充避坑指南、边界条件、潜在风险、错误排查"),
            ("example_preferences", "示例偏好", "例如：需要完整代码示例、计算示例、真实项目案例、可复用模板"),
        ]

        # 保存所有输入框控件，方便统一读取与回填。
        self.input_boxes = {}
        self.status_var = tk.StringVar(value="准备就绪")

        self._configure_styles()
        self._build_layout()
        self._bind_shortcuts()
        self._show_default_text()

    def _configure_styles(self):
        """配置简洁界面样式。"""
        self.root.configure(bg="#eef2f7")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Shell.TFrame", background="#eef2f7")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Header.TLabel", background="#eef2f7", foreground="#111827", font=("Microsoft YaHei UI", 19, "bold"))
        style.configure("SubHeader.TLabel", background="#eef2f7", foreground="#4b5563", font=("Microsoft YaHei UI", 10))
        style.configure("CardTitle.TLabel", background="#ffffff", foreground="#111827", font=("Microsoft YaHei UI", 11, "bold"))
        style.configure("CardHint.TLabel", background="#ffffff", foreground="#6b7280", font=("Microsoft YaHei UI", 9))
        style.configure("Primary.TButton", font=("Microsoft YaHei UI", 10, "bold"), padding=(12, 8))
        style.configure("Action.TButton", font=("Microsoft YaHei UI", 10), padding=(10, 8))
        style.configure("Status.TLabel", background="#eef2f7", foreground="#334155", font=("Microsoft YaHei UI", 9))

    def _build_layout(self):
        """创建整体布局：标题、左侧输入、右侧输出、底部状态栏。"""
        outer = ttk.Frame(self.root, style="Shell.TFrame", padding=18)
        outer.pack(fill="both", expand=True)
        outer.grid_columnconfigure(0, weight=5)
        outer.grid_columnconfigure(1, weight=4)
        outer.grid_rowconfigure(1, weight=1)

        header = ttk.Frame(outer, style="Shell.TFrame")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        ttk.Label(header, text="个人档案蒸馏程序", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="记录你的长期偏好，自动生成可直接复制给 AI 的系统提示词。",
            style="SubHeader.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        left = ttk.Frame(outer, style="Card.TFrame", padding=16)
        left.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        right = ttk.Frame(outer, style="Card.TFrame", padding=16)
        right.grid(row=1, column=1, sticky="nsew")

        self._build_input_area(left)
        self._build_output_area(right)

        status = ttk.Frame(outer, style="Shell.TFrame")
        status.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        ttk.Label(status, textvariable=self.status_var, style="Status.TLabel").pack(anchor="w")

    def _build_input_area(self, parent):
        """创建输入区和按钮区。"""
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)

        ttk.Label(parent, text="信息录入区", style="CardTitle.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(parent, text="支持多行输入，建议使用短句、分点或关键词。当前共 15 类档案信息。", style="CardHint.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(26, 10))

        canvas = tk.Canvas(parent, bg="#ffffff", highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scroll_frame = ttk.Frame(canvas, style="Card.TFrame")
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        window_id = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window_id, width=e.width))
        canvas.grid(row=1, column=0, sticky="nsew")
        scrollbar.grid(row=1, column=1, sticky="ns")

        for key, label, hint in self.fields:
            block = ttk.Frame(scroll_frame, style="Card.TFrame")
            block.pack(fill="x", expand=True, pady=(0, 12))
            ttk.Label(block, text=label, style="CardTitle.TLabel").pack(anchor="w")
            ttk.Label(block, text=hint, style="CardHint.TLabel").pack(anchor="w", pady=(2, 5))
            box = tk.Text(block, height=4, wrap="word", undo=True, font=("Microsoft YaHei UI", 10), bg="#f8fafc", fg="#111827", relief="solid", bd=1, padx=8, pady=8, insertbackground="#111827")
            box.pack(fill="x", expand=True)
            self.input_boxes[key] = box

        buttons = ttk.Frame(parent, style="Card.TFrame")
        buttons.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        ttk.Button(buttons, text="生成提示词", style="Primary.TButton", command=self.generate_prompt).pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="保存档案", style="Action.TButton", command=self.save_profile).pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="读取档案", style="Action.TButton", command=self.load_profile).pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="清空输入", style="Action.TButton", command=self.clear_inputs).pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="复制提示词", style="Action.TButton", command=self.copy_prompt).pack(side="left")

    def _build_output_area(self, parent):
        """创建提示词展示区。"""
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)
        ttk.Label(parent, text="提示词展示区", style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(parent, text="点击“生成提示词”后，这里会输出标准化内容；支持 Ctrl+A 全选。", style="CardHint.TLabel").grid(row=0, column=0, sticky="w", pady=(26, 10))

        self.output_text = tk.Text(parent, wrap="word", font=("Consolas", 10), bg="#f8fafc", fg="#111827", relief="solid", bd=1, padx=10, pady=10, insertbackground="#111827")
        self.output_text.grid(row=1, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.output_text.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.output_text.configure(yscrollcommand=scrollbar.set)

        ttk.Label(parent, text="固定档案文件名：my_distill_profile.json（保存在程序同目录）", style="CardHint.TLabel").grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))

    def _bind_shortcuts(self):
        """绑定 Ctrl+A 全选。"""
        for widget in list(self.input_boxes.values()) + [self.output_text]:
            widget.bind("<Control-a>", self._select_all)
            widget.bind("<Control-A>", self._select_all)

    def _select_all(self, event):
        """让文本框支持 Ctrl+A。"""
        event.widget.tag_add("sel", "1.0", "end-1c")
        return "break"

    def _show_default_text(self):
        """默认提示内容。"""
        text = (
            "欢迎使用个人档案蒸馏程序。\n\n"
            "建议操作顺序：\n"
            "1. 填写左侧 15 类个人信息；\n"
            "2. 点击“生成提示词”；\n"
            "3. 点击“复制提示词”并粘贴给 AI；\n"
            "4. 如需长期保存，再点击“保存档案”。\n\n"
            f"档案保存路径：\n{self.profile_path}"
        )
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", text)

    def _set_status(self, text):
        """更新底部状态文字。"""
        self.status_var.set(text)

    def _get_input_data(self):
        """读取输入框内容。"""
        data = {}
        for key, _label, _hint in self.fields:
            data[key] = self.input_boxes[key].get("1.0", "end-1c").strip()
        return data

    def _set_input_data(self, data):
        """回填档案内容。"""
        for key, _label, _hint in self.fields:
            self.input_boxes[key].delete("1.0", "end")
            self.input_boxes[key].insert("1.0", data.get(key, ""))

    def _format_section(self, title, content):
        """格式化提示词字段。"""
        return f"【{title}】\n{content if content else '未填写'}"

    def _build_prompt_text(self, data):
        """生成标准化系统提示词。"""
        sections = []
        for key, label, _hint in self.fields:
            sections.append(self._format_section(label, data.get(key, "")))
        return (
            "你现在需要基于以下个人档案信息来理解我，并在后续所有回复中持续参考这些偏好。\n\n"
            "请把以下内容视为我的长期个人画像与协作说明。除非我明确提出新的要求，否则你应优先遵循这些信息来组织回答。\n\n"
            "一、我的完整个人档案\n"
            + "\n\n".join(sections)
            + "\n\n二、你在回应我时必须遵守的要求\n"
            "1. 回答要直接、严谨、讲逻辑，不要空话、套话、废话。\n"
            "2. 优先给结论，再给步骤、原因、实现方式或展开说明。\n"
            "3. 结合我的【核心身份】、【技术栈/知识领域】和【使用场景】判断回答角度，默认贴近我的真实背景。\n"
            "4. 严格遵守我的【输出格式要求】，优先使用我指定的结构、列表、表格、代码块或 LaTeX 公式形式。\n"
            "5. 严格匹配我的【内容深度要求】和【效率要求】，避免表层解释与冗余铺垫。\n"
            "6. 在多轮对话中，持续参考我的【多轮对话要求】，承接上下文，不重复已经讲清楚的内容。\n"
            "7. 主动满足我的【风险/避坑要求】，补充边界条件、常见错误、排查路径和优化方向。\n"
            "8. 尽量按照我的【示例偏好】提供案例、模板、代码、推导或真实项目示例。\n"
            "9. 请尽量匹配我的沟通偏好、学习习惯和喜欢的风格，并主动避开我厌恶的内容与表达方式。\n\n"
            "三、你的工作目标\n"
            "在我之后提出任何问题时，请先理解我的个人特征、能力背景、输出要求与使用场景，再给出高质量、可执行、贴合我的回答。"
        )

    def generate_prompt(self):
        """生成并展示提示词。"""
        prompt = self._build_prompt_text(self._get_input_data())
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", prompt)
        self._set_status("提示词已生成，可直接复制给 AI 使用。")

    def save_profile(self):
        """保存档案到本地 JSON。"""
        payload = {
            "app_name": "个人档案蒸馏程序",
            "version": "1.0",
            "profile_file": "my_distill_profile.json",
            "data": self._get_input_data(),
        }
        try:
            with open(self.profile_path, "w", encoding="utf-8") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)
            self._set_status("档案保存成功。")
            messagebox.showinfo("保存成功", f"档案已保存到：\n{self.profile_path}")
        except OSError as error:
            self._set_status("档案保存失败。")
            messagebox.showerror("保存失败", f"无法保存档案。\n原因：{error}")

    def load_profile(self):
        """读取本地 JSON 档案并回填。"""
        if not os.path.exists(self.profile_path):
            self._set_status("未找到档案文件。")
            messagebox.showwarning("未找到档案", f"当前目录下未找到档案文件：\n{self.profile_path}")
            return
        try:
            with open(self.profile_path, "r", encoding="utf-8") as file:
                payload = json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            self._set_status("读取档案失败。")
            messagebox.showerror("读取失败", f"无法读取档案。\n原因：{error}")
            return
        self._set_input_data(payload.get("data", {}))
        self._set_status("档案读取成功。")
        messagebox.showinfo("读取成功", "档案内容已自动填充到输入框。")

    def clear_inputs(self):
        """清空所有输入框。"""
        if not messagebox.askyesno("确认清空", "确定要清空所有输入内容吗？"):
            return
        for text_box in self.input_boxes.values():
            text_box.delete("1.0", "end")
        self._set_status("输入内容已清空。")

    def copy_prompt(self):
        """复制右侧提示词到剪贴板。"""
        prompt = self.output_text.get("1.0", "end-1c").strip()
        if not prompt:
            self._set_status("当前没有可复制内容。")
            messagebox.showwarning("暂无内容", "请先生成提示词，再执行复制。")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(prompt)
        self.root.update()
        self._set_status("提示词已复制到剪贴板。")
        messagebox.showinfo("复制成功", "提示词已复制到剪贴板。")


def main():
    """程序入口。"""
    root = tk.Tk()
    DistillProfileApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
