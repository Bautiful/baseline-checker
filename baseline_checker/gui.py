"""Tkinter GUI 界面。"""

from __future__ import annotations

import threading
import traceback
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from baseline_checker import __version__
from baseline_checker.app import create_template, execute_check
from baseline_checker.constants import DEFAULT_OUTPUT_DIR, DEFAULT_RULE_SHEET


class BaselineCheckerGUI:
    """网络设备基线检查 GUI。"""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"网络设备基线配置检查工具 v{__version__}")
        self.root.geometry("980x700")
        self.root.minsize(900, 620)

        self.rules_excel_var = tk.StringVar()
        self.sheet_var = tk.StringVar(value=DEFAULT_RULE_SHEET)
        self.config_path_var = tk.StringVar()
        self.output_dir_var = tk.StringVar(value=str(Path.cwd() / DEFAULT_OUTPUT_DIR))
        self.recursive_var = tk.BooleanVar(value=True)

        self.status_total_var = tk.StringVar(value="0")
        self.status_pass_var = tk.StringVar(value="0")
        self.status_fail_var = tk.StringVar(value="0")
        self.status_skip_var = tk.StringVar(value="0")
        self.status_error_var = tk.StringVar(value="0")

        self._build_styles()
        self._build_layout()

    def _build_styles(self) -> None:
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure("Title.TLabel", font=("Microsoft YaHei UI", 15, "bold"))
        style.configure("Hint.TLabel", foreground="#606060")
        style.configure("Card.TLabelframe", padding=10)
        style.configure("Card.TLabelframe.Label", font=("Microsoft YaHei UI", 10, "bold"))
        style.configure("Accent.TButton", font=("Microsoft YaHei UI", 10, "bold"))

    def _build_layout(self) -> None:
        root_frame = ttk.Frame(self.root, padding=12)
        root_frame.pack(fill=tk.BOTH, expand=True)
        root_frame.columnconfigure(0, weight=1)
        root_frame.rowconfigure(3, weight=1)

        header = ttk.Frame(root_frame)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="网络设备基线配置检查", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            header,
            text="Windows 可用 · 支持华为/华三/思科基础基线检查",
            style="Hint.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        self._build_input_panel(root_frame)
        self._build_action_panel(root_frame)
        self._build_output_panel(root_frame)

    def _build_input_panel(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="输入参数", style="Card.TLabelframe")
        frame.grid(row=1, column=0, sticky="ew", pady=(10, 8))
        frame.columnconfigure(1, weight=1)

        ttk.Label(frame, text="规则Excel:").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(frame, textvariable=self.rules_excel_var).grid(
            row=0, column=1, sticky="ew", padx=6, pady=4
        )
        ttk.Button(frame, text="选择文件", command=self._choose_rules_excel).grid(
            row=0, column=2, pady=4
        )

        ttk.Label(frame, text="Sheet名:").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(frame, textvariable=self.sheet_var).grid(
            row=1, column=1, sticky="ew", padx=6, pady=4
        )

        ttk.Label(frame, text="配置路径:").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(frame, textvariable=self.config_path_var).grid(
            row=2, column=1, sticky="ew", padx=6, pady=4
        )
        config_btn_frame = ttk.Frame(frame)
        config_btn_frame.grid(row=2, column=2, sticky="ew")
        ttk.Button(config_btn_frame, text="文件", width=7, command=self._choose_config_file).pack(
            side=tk.LEFT, padx=(0, 4)
        )
        ttk.Button(config_btn_frame, text="目录", width=7, command=self._choose_config_dir).pack(
            side=tk.LEFT
        )

        ttk.Label(frame, text="输出目录:").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Entry(frame, textvariable=self.output_dir_var).grid(
            row=3, column=1, sticky="ew", padx=6, pady=4
        )
        ttk.Button(frame, text="选择目录", command=self._choose_output_dir).grid(
            row=3, column=2, pady=4
        )

        ttk.Checkbutton(
            frame,
            text="当配置路径为目录时，递归扫描子目录",
            variable=self.recursive_var,
        ).grid(row=4, column=1, sticky="w", pady=6)

    def _build_action_panel(self, parent: ttk.Frame) -> None:
        frame = ttk.Frame(parent)
        frame.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        frame.columnconfigure(0, weight=1)

        left = ttk.Frame(frame)
        left.grid(row=0, column=0, sticky="w")
        ttk.Button(left, text="生成规则模板", command=self._handle_create_template).pack(
            side=tk.LEFT
        )

        right = ttk.Frame(frame)
        right.grid(row=0, column=1, sticky="e")
        self.run_button = ttk.Button(
            right,
            text="开始检查",
            style="Accent.TButton",
            command=self._handle_run_check,
        )
        self.run_button.pack(side=tk.LEFT)

    def _build_output_panel(self, parent: ttk.Frame) -> None:
        panel = ttk.LabelFrame(parent, text="执行结果", style="Card.TLabelframe")
        panel.grid(row=3, column=0, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(1, weight=1)

        metrics = ttk.Frame(panel)
        metrics.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        for i in range(5):
            metrics.columnconfigure(i, weight=1)

        self._metric_card(metrics, 0, "TOTAL", self.status_total_var)
        self._metric_card(metrics, 1, "PASS", self.status_pass_var)
        self._metric_card(metrics, 2, "FAIL", self.status_fail_var)
        self._metric_card(metrics, 3, "SKIP", self.status_skip_var)
        self._metric_card(metrics, 4, "ERROR", self.status_error_var)

        log_frame = ttk.Frame(panel)
        log_frame.grid(row=1, column=0, sticky="nsew")
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self.log_text = tk.Text(log_frame, height=20, wrap="word")
        self.log_text.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.log_text.configure(yscrollcommand=scroll.set)
        self.log_text.configure(state=tk.DISABLED)

    def _metric_card(self, parent: ttk.Frame, col: int, title: str, var: tk.StringVar) -> None:
        card = ttk.Frame(parent, padding=8)
        card.grid(row=0, column=col, sticky="ew", padx=4)
        ttk.Label(card, text=title, style="Hint.TLabel").pack(anchor="w")
        ttk.Label(card, textvariable=var, font=("Consolas", 16, "bold")).pack(anchor="w", pady=(2, 0))

    def _choose_rules_excel(self) -> None:
        path = filedialog.askopenfilename(
            title="选择规则Excel",
            filetypes=[("Excel 文件", "*.xlsx *.xls"), ("所有文件", "*.*")],
        )
        if path:
            self.rules_excel_var.set(path)

    def _choose_config_file(self) -> None:
        path = filedialog.askopenfilename(
            title="选择配置文件",
            filetypes=[("配置文本", "*.log *.txt *.cfg *.conf"), ("所有文件", "*.*")],
        )
        if path:
            self.config_path_var.set(path)

    def _choose_config_dir(self) -> None:
        path = filedialog.askdirectory(title="选择配置目录")
        if path:
            self.config_path_var.set(path)

    def _choose_output_dir(self) -> None:
        path = filedialog.askdirectory(title="选择输出目录")
        if path:
            self.output_dir_var.set(path)

    def _handle_create_template(self) -> None:
        path = filedialog.asksaveasfilename(
            title="保存规则模板",
            defaultextension=".xlsx",
            filetypes=[("Excel 文件", "*.xlsx")],
            initialfile="baseline_template.xlsx",
        )
        if not path:
            return

        try:
            output_path = create_template(path)
            self._append_log(f"[OK] 模板已生成: {output_path}")
            messagebox.showinfo("完成", f"模板已生成:\n{output_path}")
        except Exception as exc:  # noqa: BLE001
            self._append_log(f"[ERROR] 生成模板失败: {exc}")
            messagebox.showerror("错误", str(exc))

    def _validate_inputs(self) -> bool:
        if not self.rules_excel_var.get().strip():
            messagebox.showwarning("提示", "请选择规则 Excel 文件")
            return False
        if not self.config_path_var.get().strip():
            messagebox.showwarning("提示", "请选择配置文件或目录")
            return False
        if not self.output_dir_var.get().strip():
            messagebox.showwarning("提示", "请选择输出目录")
            return False
        return True

    def _handle_run_check(self) -> None:
        if not self._validate_inputs():
            return

        self.run_button.configure(state=tk.DISABLED)
        self._append_log("[INFO] 开始执行检查...")

        worker = threading.Thread(target=self._run_check_worker, daemon=True)
        worker.start()

    def _run_check_worker(self) -> None:
        try:
            output = execute_check(
                rules_excel=self.rules_excel_var.get().strip(),
                configs=self.config_path_var.get().strip(),
                sheet=(self.sheet_var.get().strip() or DEFAULT_RULE_SHEET),
                recursive=bool(self.recursive_var.get()),
                output_dir=self.output_dir_var.get().strip(),
            )
            self.root.after(0, lambda: self._on_run_success(output))
        except Exception as exc:  # noqa: BLE001
            tb = traceback.format_exc()
            self.root.after(0, lambda: self._on_run_error(exc, tb))

    def _on_run_success(self, output) -> None:
        counts = output.summary_counts
        self.status_total_var.set(str(counts.get("TOTAL", 0)))
        self.status_pass_var.set(str(counts.get("PASS", 0)))
        self.status_fail_var.set(str(counts.get("FAIL", 0)))
        self.status_skip_var.set(str(counts.get("SKIP", 0)))
        self.status_error_var.set(str(counts.get("ERROR", 0)))

        self._append_log("[OK] 检查完成")
        self._append_log(f"[OK] Summary: {output.summary_path}")
        self._append_log(f"[OK] Detail : {output.detail_path}")
        self.run_button.configure(state=tk.NORMAL)

        messagebox.showinfo(
            "完成",
            "检查完成！\n"
            f"Summary: {output.summary_path}\n"
            f"Detail: {output.detail_path}",
        )

    def _on_run_error(self, exc: Exception, tb: str) -> None:
        self._append_log(f"[ERROR] {exc}")
        self._append_log(tb)
        self.run_button.configure(state=tk.NORMAL)
        messagebox.showerror("执行失败", str(exc))

    def _append_log(self, message: str) -> None:
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)


def start_gui() -> None:
    """启动GUI。"""
    root = tk.Tk()
    app = BaselineCheckerGUI(root)
    app._append_log("[INFO] GUI 已启动，等待执行...")
    root.mainloop()
