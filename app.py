# -*- coding: utf-8 -*-
"""
情景案例题生成器 - GUI主程序
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import os

from generator import CaseQuestionGenerator
from config import JOB_SCENARIOS, TRAINING_OBJECTIVES, CASE_TYPES, DIFFICULTY_LEVELS, COLORS


class CaseQuestionApp:
    """情景案例题生成器主应用"""

    def __init__(self, root):
        self.root = root
        self.root.title("📋 情景案例题生成器 v1.0")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)

        # 初始化生成器
        self.generator = CaseQuestionGenerator()

        # 当前选中的案例
        self.current_case = None

        # 创建UI
        self._create_ui()

    def _create_ui(self):
        """创建主界面"""
        # 顶部标题栏
        self._create_header()

        # 创建主内容区（Notebook）
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=(0, 10))

        # Tab 1: 生成案例
        self.generate_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.generate_frame, text="✨ 生成案例")
        self._create_generate_tab()

        # Tab 2: 案例库
        self.library_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.library_frame, text="📚 案例库")
        self._create_library_tab()

        # Tab 3: 案例预览
        self.preview_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.preview_frame, text="👁 案例预览")
        self._create_preview_tab()

    def _create_header(self):
        """创建顶部标题栏"""
        header = tk.Frame(self.root, bg=COLORS['primary'], height=60)
        header.pack(fill='x')
        header.pack_propagate(False)

        title = tk.Label(header, text="📋 情景案例题生成器",
                         font=("Arial", 20, "bold"),
                         bg=COLORS['primary'], fg="white")
        title.pack(side="left", padx=20, pady=15)

        # 统计信息
        stats = self.generator.get_stats()
        stats_label = tk.Label(header, text=f"📊 共 {stats['total']} 道案例",
                               font=("Arial", 11),
                               bg=COLORS['primary'], fg="white")
        stats_label.pack(side="left", padx=30)

        # 演示数据按钮
        demo_btn = tk.Button(header, text="📊 演示数据",
                             command=self._inject_demo_data,
                             bg=COLORS['success'], fg="white",
                             font=("Arial", 10), padx=15, pady=5,
                             relief="flat", cursor="hand2")
        demo_btn.pack(side="right", padx=20, pady=10)

    def _create_generate_tab(self):
        """创建案例生成Tab"""
        # 左右分栏
        left_panel = tk.Frame(self.generate_frame)
        left_panel.pack(side="left", fill="both", padx=10, pady=10)
        left_panel.config(width=320)

        right_panel = tk.Frame(self.generate_frame)
        right_panel.pack(side="right", fill="both", expand=True, padx=(0, 10), pady=10)

        # ========== 左侧：输入表单 ==========
        form_frame = tk.LabelFrame(left_panel, text="📝 案例设置",
                                   font=("Arial", 12, "bold"),
                                   padx=15, pady=10)
        form_frame.pack(fill="x", pady=(0, 10))

        # 岗位场景
        tk.Label(form_frame, text="岗位场景:", font=("Arial", 10, "bold")).pack(anchor="w")
        self.scenario_var = tk.StringVar(value="客户服务")
        scenario_combo = ttk.Combobox(form_frame, textvariable=self.scenario_var,
                                       values=list(JOB_SCENARIOS.keys()),
                                       font=("Arial", 10), state="readonly")
        scenario_combo.pack(fill="x", pady=(5, 10))
        scenario_combo.bind("<<ComboboxSelected>>", self._on_scenario_selected)

        # 场景描述
        self.scenario_desc = tk.Label(form_frame, text="💬 处理客户投诉、咨询、售后服务等场景",
                                      font=("Arial", 9), fg=COLORS['text_light'],
                                      wraplength=280, justify="left")
        self.scenario_desc.pack(anchor="w", pady=(0, 10))

        # 培训目标
        tk.Label(form_frame, text="培训目标:", font=("Arial", 10, "bold")).pack(anchor="w")
        self.objective_var = tk.StringVar(value="沟通能力")
        objective_combo = ttk.Combobox(form_frame, textvariable=self.objective_var,
                                        values=list(TRAINING_OBJECTIVES.keys()),
                                        font=("Arial", 10), state="readonly")
        objective_combo.pack(fill="x", pady=(5, 10))

        # 案例类型
        tk.Label(form_frame, text="案例类型:", font=("Arial", 10, "bold")).pack(anchor="w")
        self.case_type_var = tk.StringVar(value="情境判断")
        case_type_combo = ttk.Combobox(form_frame, textvariable=self.case_type_var,
                                       values=list(CASE_TYPES.keys()),
                                       font=("Arial", 10), state="readonly")
        case_type_combo.pack(fill="x", pady=(5, 15))

        # 生成按钮
        generate_btn = tk.Button(left_panel, text="🚀 生成单道案例",
                                 command=self._generate_single_case,
                                 bg=COLORS['primary'], fg="white",
                                 font=("Arial", 11, "bold"), pady=10,
                                 relief="flat", cursor="hand2")
        generate_btn.pack(fill="x", pady=(5, 10))

        # 批量生成
        batch_frame = tk.LabelFrame(left_panel, text="📦 批量生成",
                                    font=("Arial", 11, "bold"),
                                    padx=10, pady=5)
        batch_frame.pack(fill="x")

        tk.Label(batch_frame, text="数量:", font=("Arial", 10)).pack(side="left", padx=(0, 5))
        self.batch_count_var = tk.StringVar(value="5")
        tk.Entry(batch_frame, textvariable=self.batch_count_var,
                font=("Arial", 10), width=5).pack(side="left")

        tk.Button(batch_frame, text="📋 批量生成",
                  command=self._batch_generate_cases,
                  bg=COLORS['secondary'], fg="white",
                  font=("Arial", 10), relief="flat").pack(pady=8, fill="x")

        # ========== 右侧：预览 ==========
        preview_frame = tk.LabelFrame(right_panel, text="📄 案例预览",
                                      font=("Arial", 12, "bold"),
                                      padx=10, pady=10)
        preview_frame.pack(fill="both", expand=True)

        # 工具栏
        toolbar = tk.Frame(preview_frame)
        toolbar.pack(fill="x", pady=(0, 10))

        tk.Button(toolbar, text="📝 导出试题",
                  command=lambda: self._export_cases(False),
                  bg=COLORS['primary'], fg="white",
                  font=("Arial", 9), padx=10, relief="flat").pack(side="left", padx=3)

        tk.Button(toolbar, text="✅ 导出答案",
                  command=lambda: self._export_cases(True),
                  bg=COLORS['success'], fg="white",
                  font=("Arial", 9), padx=10, relief="flat").pack(side="left", padx=3)

        tk.Button(toolbar, text="📋 导出全部",
                  command=lambda: self._export_all(),
                  bg=COLORS['gray'], fg="white",
                  font=("Arial", 9), padx=10, relief="flat").pack(side="left", padx=3)

        # 案例列表
        list_frame = tk.Frame(preview_frame)
        list_frame.pack(fill="both", expand=True)

        scroll_y = ttk.Scrollbar(list_frame)
        scroll_y.pack(side="right", fill="y")

        self.cases_listbox = tk.Listbox(list_frame,
                                       font=("Arial", 10),
                                       yscrollcommand=scroll_y.set,
                                       selectmode="single")
        self.cases_listbox.pack(side="left", fill="both", expand=True)
        scroll_y.config(command=self.cases_listbox.yview)

        self.cases_listbox.bind("<Double-Button-1>", self._on_case_select)

        # 刷新列表
        self._refresh_cases_list()

    def _create_library_tab(self):
        """创建案例库Tab"""
        # 顶部筛选栏
        filter_bar = tk.Frame(self.library_frame, bg=COLORS['light'], height=50)
        filter_bar.pack(fill="x", padx=10, pady=10)
        filter_bar.pack_propagate(False)

        # 场景筛选
        tk.Label(filter_bar, text="场景:", bg=COLORS['light'],
                 font=("Arial", 10)).pack(side="left", padx=(10, 5))
        self.filter_scenario_var = tk.StringVar(value="全部")
        scenario_combo = ttk.Combobox(filter_bar, textvariable=self.filter_scenario_var,
                                       values=["全部"] + list(JOB_SCENARIOS.keys()),
                                       font=("Arial", 9), width=12, state="readonly")
        scenario_combo.pack(side="left", padx=5)
        scenario_combo.bind("<<ComboboxSelected>>", lambda e: self._filter_cases())

        # 目标筛选
        tk.Label(filter_bar, text="目标:", bg=COLORS['light'],
                 font=("Arial", 10)).pack(side="left", padx=(15, 5))
        self.filter_objective_var = tk.StringVar(value="全部")
        objective_combo = ttk.Combobox(filter_bar, textvariable=self.filter_objective_var,
                                        values=["全部"] + list(TRAINING_OBJECTIVES.keys()),
                                        font=("Arial", 9), width=12, state="readonly")
        objective_combo.pack(side="left", padx=5)
        objective_combo.bind("<<ComboboxSelected>>", lambda e: self._filter_cases())

        # 难度筛选
        tk.Label(filter_bar, text="难度:", bg=COLORS['light'],
                 font=("Arial", 10)).pack(side="left", padx=(15, 5))
        self.filter_diff_var = tk.StringVar(value="全部")
        diff_combo = ttk.Combobox(filter_bar, textvariable=self.filter_diff_var,
                                   values=["全部"] + list(DIFFICULTY_LEVELS.keys()),
                                   font=("Arial", 9), width=10, state="readonly")
        diff_combo.pack(side="left", padx=5)
        diff_combo.bind("<<ComboboxSelected>>", lambda e: self._filter_cases())

        # 刷新按钮
        tk.Button(filter_bar, text="🔄 刷新",
                  command=self._refresh_library,
                  bg=COLORS['gray'], fg="white",
                  font=("Arial", 9), relief="flat").pack(side="right", padx=10)

        # 案例列表
        content_frame = tk.Frame(self.library_frame)
        content_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        scroll_y = ttk.Scrollbar(content_frame)
        scroll_y.pack(side="right", fill="y")

        self.library_listbox = tk.Listbox(content_frame,
                                          font=("Arial", 10),
                                          yscrollcommand=scroll_y.set,
                                          selectmode="single")
        self.library_listbox.pack(side="left", fill="both", expand=True)
        scroll_y.config(command=self.library_listbox.yview)

        self.library_listbox.bind("<Double-Button-1>", self._on_library_case_select)

        # 操作按钮
        btn_bar = tk.Frame(self.library_frame)
        btn_bar.pack(fill="x", padx=10, pady=(0, 10))

        tk.Button(btn_bar, text="👁 预览",
                  command=self._view_library_case,
                  bg=COLORS['primary'], fg="white",
                  font=("Arial", 10), padx=15, relief="flat").pack(side="left", padx=5)

        tk.Button(btn_bar, text="🗑 删除",
                  command=self._delete_library_case,
                  bg=COLORS['danger'], fg="white",
                  font=("Arial", 10), padx=15, relief="flat").pack(side="left", padx=5)

        tk.Button(btn_bar, text="📤 导出全部",
                  command=lambda: self._export_all(),
                  bg=COLORS['success'], fg="white",
                  font=("Arial", 10), padx=15, relief="flat").pack(side="right", padx=5)

        # 加载案例库
        self._refresh_library()

    def _create_preview_tab(self):
        """创建案例预览Tab"""
        # 顶部操作栏
        toolbar = tk.Frame(self.preview_frame, bg=COLORS['light'], height=50)
        toolbar.pack(fill="x", padx=10, pady=10)
        toolbar.pack_propagate(False)

        tk.Button(toolbar, text="← 返回案例库",
                  command=lambda: self.notebook.select(1),
                  bg=COLORS['gray'], fg="white",
                  font=("Arial", 10), relief="flat").pack(side="left", padx=10)

        tk.Button(toolbar, text="🗑 删除",
                  command=self._delete_preview_case,
                  bg=COLORS['danger'], fg="white",
                  font=("Arial", 10), padx=15, relief="flat").pack(side="right", padx=5)

        tk.Button(toolbar, text="📋 导出此案例",
                  command=self._export_single_case,
                  bg=COLORS['primary'], fg="white",
                  font=("Arial", 10), padx=15, relief="flat").pack(side="right", padx=5)

        # 案例内容
        content = tk.Frame(self.preview_frame)
        content.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # 题目区域
        question_frame = tk.LabelFrame(content, text="📋 题目",
                                        font=("Arial", 12, "bold"),
                                        padx=15, pady=10)
        question_frame.pack(fill="both", expand=True)

        self.preview_question = scrolledtext.ScrolledText(question_frame,
                                                          font=("Arial", 11),
                                                          height=6, wrap="word")
        self.preview_question.pack(fill="both", expand=True)

        # 选项区域
        options_frame = tk.LabelFrame(content, text="📝 选项",
                                      font=("Arial", 12, "bold"),
                                      padx=15, pady=10)
        options_frame.pack(fill="x", pady=(10, 0))

        self.preview_options = scrolledtext.ScrolledText(options_frame,
                                                         font=("Arial", 10),
                                                         height=8, wrap="word")
        self.preview_options.pack(fill="both")

        # 答案解析区域
        analysis_frame = tk.LabelFrame(content, text="📖 答案与解析",
                                        font=("Arial", 12, "bold"),
                                        padx=15, pady=10)
        analysis_frame.pack(fill="both", expand=True, pady=(10, 0))

        self.preview_analysis = scrolledtext.ScrolledText(analysis_frame,
                                                          font=("Arial", 10),
                                                          height=10, wrap="word")
        self.preview_analysis.pack(fill="both", expand=True)

    # ============== 事件处理 ==============

    def _on_scenario_selected(self, event=None):
        """场景选择事件"""
        scenario = self.scenario_var.get()
        if scenario in JOB_SCENARIOS:
            info = JOB_SCENARIOS[scenario]
            self.scenario_desc.config(text=f"{info.get('icon')} {info.get('描述', '')}")

    def _generate_single_case(self):
        """生成单道案例"""
        scenario = self.scenario_var.get()
        objective = self.objective_var.get()
        case_type = self.case_type_var.get()

        try:
            case = self.generator.generate_case(scenario, objective, case_type)
            self.current_case = case
            self._show_case_preview(case)
            self._refresh_cases_list()
            messagebox.showinfo("成功", "✅ 案例生成成功！")
            self.notebook.select(2)  # 切换到预览Tab
        except Exception as e:
            messagebox.showerror("错误", f"生成失败：{str(e)}")

    def _batch_generate_cases(self):
        """批量生成案例"""
        try:
            count = int(self.batch_count_var.get())
            if count < 1 or count > 50:
                messagebox.showwarning("提示", "数量应在1-50之间")
                return

            cases = self.generator.batch_generate(count)
            self._refresh_cases_list()
            messagebox.showinfo("成功", f"✅ 成功生成 {len(cases)} 道案例！")
        except ValueError:
            messagebox.showwarning("提示", "请输入有效的数量")

    def _refresh_cases_list(self):
        """刷新案例列表"""
        self.cases_listbox.delete(0, tk.END)
        cases = self.generator.get_all_cases()[-20:]

        for case in reversed(cases):
            icon = case.get('scenario_icon', '📋')
            title = f"{icon} {case['scenario']} - {case['objective']}"
            self.cases_listbox.insert(tk.END, title)

    def _on_case_select(self, event=None):
        """案例列表选中"""
        selection = self.cases_listbox.curselection()
        if not selection:
            return

        idx = selection[0]
        cases = self.generator.get_all_cases()[-20:]
        case = cases[len(cases) - 1 - idx]
        self._show_case_preview(case)
        self.notebook.select(2)

    def _show_case_preview(self, case):
        """显示案例预览"""
        self.preview_question.delete("1.0", tk.END)
        self.preview_options.delete("1.0", tk.END)
        self.preview_analysis.delete("1.0", tk.END)

        # 题干
        header = f"【{case['scenario_icon']} {case['scenario']}】 "
        header += f"【{case['objective_icon']} {case['objective']}】 "
        header += f"【{case['difficulty']}】\n\n"
        self.preview_question.insert("1.0", header + case['question'])

        # 选项
        options_text = "\n".join(case['options'])
        self.preview_options.insert("1.0", options_text)

        # 答案解析
        analysis = f"✅ 正确答案：{case['answer']}（{case['score']}分）\n\n"
        analysis += f"📖 解析：\n{case['analysis']}\n\n"
        analysis += f"💡 知识点：{case['knowledge_point']}\n\n"
        analysis += "❌ 错误选项分析：\n" + "\n".join(case.get('wrong_analysis', []))
        self.preview_analysis.insert("1.0", analysis)

        self.current_case = case

    # ============== 案例库 ==============

    def _refresh_library(self):
        """刷新案例库"""
        self._filter_cases()

    def _filter_cases(self):
        """筛选案例"""
        filters = {}
        if self.filter_scenario_var.get() != "全部":
            filters['scenario'] = self.filter_scenario_var.get()
        if self.filter_objective_var.get() != "全部":
            filters['objective'] = self.filter_objective_var.get()
        if self.filter_diff_var.get() != "全部":
            filters['difficulty'] = self.filter_diff_var.get()

        if filters:
            filtered = self.generator.filter_cases(filters)
        else:
            filtered = self.generator.get_all_cases()

        self._update_library_list(filtered)

    def _update_library_list(self, cases):
        """更新案例库列表"""
        self.library_listbox.delete(0, tk.END)

        for case in reversed(cases):
            icon = case.get('scenario_icon', '📋')
            title = f"{icon} {case['scenario']} - {case['objective']} - {case['difficulty']}"
            self.library_listbox.insert(tk.END, title)

    def _on_library_case_select(self, event=None):
        """案例库选中"""
        self._view_library_case()

    def _view_library_case(self):
        """查看案例"""
        selection = self.library_listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请选择要查看的案例")
            return

        cases = self.generator.get_all_cases()
        idx = selection[0]
        case = cases[len(cases) - 1 - idx]

        self._show_case_preview(case)
        self.notebook.select(2)

    def _delete_library_case(self):
        """删除案例"""
        selection = self.library_listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请选择要删除的案例")
            return

        if messagebox.askyesno("确认", "确定要删除这道案例吗？"):
            cases = self.generator.get_all_cases()
            idx = selection[0]
            case = cases[len(cases) - 1 - idx]
            self.generator.delete_case(case['id'])
            messagebox.showinfo("成功", "✅ 案例已删除")
            self._filter_cases()

    def _delete_preview_case(self):
        """删除预览中的案例"""
        if not self.current_case:
            return

        if messagebox.askyesno("确认", "确定要删除这道案例吗？"):
            self.generator.delete_case(self.current_case['id'])
            messagebox.showinfo("成功", "✅ 案例已删除")
            self._refresh_library()
            self.notebook.select(1)  # 返回案例库

    # ============== 导出 ==============

    def _export_cases(self, include_answers):
        """导出案例"""
        cases = self.generator.get_all_cases()
        if not cases:
            messagebox.showwarning("提示", "没有可导出的案例")
            return

        if include_answers:
            content = self.generator.export_to_markdown(cases, include_answers=True)
            title = "导出答案解析"
            ext = "Markdown文件"
            ft = [("Markdown文件", "*.md")]
        else:
            content = self.generator.export_to_markdown(cases, include_answers=False)
            title = "导出试题"
            ext = "Markdown文件"
            ft = [("Markdown文件", "*.md")]

        filepath = filedialog.asksaveasfilename(
            title=title,
            defaultextension=".md",
            filetypes=ft
        )

        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            messagebox.showinfo("成功", f"✅ 已导出：\n{filepath}")

    def _export_all(self):
        """导出全部（试题+答案）"""
        cases = self.generator.get_all_cases()
        if not cases:
            messagebox.showwarning("提示", "没有可导出的案例")
            return

        # 导出试题
        questions = self.generator.export_to_markdown(cases, include_answers=False)
        answers = self.generator.export_to_markdown(cases, include_answers=True)

        filepath_q = filedialog.asksaveasfilename(
            title="导出试题",
            defaultextension=".md",
            filetypes=[("Markdown文件", "*.md")]
        )

        if filepath_q:
            with open(filepath_q, 'w', encoding='utf-8') as f:
                f.write(questions)

            filepath_a = filepath_q.replace('.md', '_答案解析.md')
            with open(filepath_a, 'w', encoding='utf-8') as f:
                f.write(answers)

            messagebox.showinfo("成功", f"✅ 已导出：\n试题：{filepath_q}\n答案：{filepath_a}")

    def _export_single_case(self):
        """导出当前案例"""
        if not self.current_case:
            messagebox.showwarning("提示", "没有选中的案例")
            return

        content = self.generator.export_to_markdown([self.current_case], include_answers=True)

        filepath = filedialog.asksaveasfilename(
            title="导出案例",
            defaultextension=".md",
            filetypes=[("Markdown文件", "*.md")]
        )

        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            messagebox.showinfo("成功", f"✅ 已导出：\n{filepath}")

    # ============== 演示数据 ==============

    def _inject_demo_data(self):
        """注入演示数据"""
        count = self.generator.inject_demo_data()
        messagebox.showinfo("成功", f"✅ 已注入 {count} 道演示案例")
        self._refresh_cases_list()
        self._refresh_library()


def main():
    """主函数"""
    root = tk.Tk()

    # 设置样式
    style = ttk.Style()
    style.theme_use('clam')

    # 运行应用
    app = CaseQuestionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
