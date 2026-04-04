import customtkinter as ctk
from tkinter import filedialog
import os

import Backend as bk
import PDF_textExtraction as pdf
import DOCX_textExtraction as docx

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

class DocDiffApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Data Diff")
        self.geometry("860x680")
        self.minsize(700, 560)
        self.configure(fg_color="#f5f5f0")
        self.iconbitmap(r"C:\PythonPrograms\Projects\FileComparisonApp\FILE_DIFF\icon.ico")

        self.initial_file = None
        self.changed_file = None
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        # ── Header ────────────────────────────────────────────────────────────
        ctk.CTkLabel(self, text="Data Diff",
                     font=ctk.CTkFont(size=22, weight="bold"),
                     text_color="#111", fg_color="transparent").grid(
            row=0, column=0, sticky="w", padx=36, pady=(32, 2))

        ctk.CTkLabel(self, text="Upload two files to compare what changed",
                     font=ctk.CTkFont(size=13),
                     text_color="#999", fg_color="transparent").grid(
            row=1, column=0, sticky="w", padx=36, pady=(0, 24))

        # ── Upload Row ────────────────────────────────────────────────────────
        upload_row = ctk.CTkFrame(self, fg_color="transparent")
        upload_row.grid(row=2, column=0, sticky="ew", padx=36, pady=(0, 16))
        upload_row.grid_columnconfigure((0, 1), weight=1)
        self._upload_slot(upload_row, "Initial file", "initial", 0)
        self._upload_slot(upload_row, "Changed file", "changed", 1)

        # ── Compare Button ────────────────────────────────────────────────────
        self.compare_btn = ctk.CTkButton(
            self, text="Compare",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=40, corner_radius=8,
            fg_color="#111", hover_color="#333",
            text_color="white", state="disabled",
            command=self.run_diff)
        self.compare_btn.grid(row=3, column=0, sticky="ew", padx=36, pady=(0, 20))

        # ── Output ────────────────────────────────────────────────────────────
        output_wrap = ctk.CTkFrame(self, fg_color="#fff", corner_radius=12,
                                   border_width=1, border_color="#e5e5e5")
        output_wrap.grid(row=4, column=0, sticky="nsew", padx=36, pady=(0, 28))
        output_wrap.grid_columnconfigure(0, weight=1)
        output_wrap.grid_rowconfigure(2, weight=1)

        # toolbar
        toolbar = ctk.CTkFrame(output_wrap, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 0))
        toolbar.grid_columnconfigure(0, weight=1)

        self.output_title = ctk.CTkLabel(
            toolbar, text="No comparison run yet",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#555", anchor="w")
        self.output_title.grid(row=0, column=0, sticky="w")

        badges = ctk.CTkFrame(toolbar, fg_color="transparent")
        badges.grid(row=0, column=1, sticky="e")
        self.badge_change = self._badge(badges, "0 modified", "#fff7ed", "#92400e", 0)
        self.badge_delete = self._badge(badges, "0 deleted",  "#fef2f2", "#991b1b", 1)
        self.badge_insert = self._badge(badges, "0 inserted", "#f0fdf4", "#166534", 2)

        ctk.CTkFrame(output_wrap, height=1, fg_color="#e5e5e5").grid(
            row=1, column=0, sticky="ew", pady=(12, 0))

        self.output_scroll = ctk.CTkScrollableFrame(
            output_wrap, fg_color="transparent",
            scrollbar_button_color="#ddd",
            scrollbar_button_hover_color="#bbb")
        self.output_scroll.grid(row=2, column=0, sticky="nsew")
        self.output_scroll.grid_columnconfigure(0, weight=1)

        self._show_placeholder()

    def _upload_slot(self, parent, label, key, col):
        frame = ctk.CTkFrame(parent, fg_color="#fff", corner_radius=10,
                             border_width=1, border_color="#e5e5e5")
        frame.grid(row=0, column=col, sticky="ew",
                   padx=(0, 8) if col == 0 else (8, 0))
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(frame, text=label,
                     font=ctk.CTkFont(size=11, weight="bold"),
                     text_color="#999", fg_color="transparent").grid(
            row=0, column=0, sticky="w", padx=14, pady=(12, 4))

        name_lbl = ctk.CTkLabel(frame, text="No file selected",
                                font=ctk.CTkFont(size=12),
                                text_color="#bbb", fg_color="transparent", anchor="w")
        name_lbl.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 12))

        ctk.CTkButton(frame, text="Browse",
                      font=ctk.CTkFont(size=12), height=32, corner_radius=6,
                      fg_color="transparent", border_width=1, border_color="#ddd",
                      text_color="#444", hover_color="#f5f5f0",
                      command=lambda: self._pick_file(key, name_lbl)).grid(
            row=2, column=0, sticky="ew", padx=14, pady=(0, 14))

    def _badge(self, parent, text, bg, fg, col):
        lbl = ctk.CTkLabel(parent, text=text,
                           font=ctk.CTkFont(size=11, weight="bold"),
                           fg_color=bg, text_color=fg, corner_radius=6)
        lbl.grid(row=0, column=col, padx=(4, 0), ipadx=8, ipady=3)
        return lbl

    def _pick_file(self, key, label_widget):
        path = filedialog.askopenfilename(
            filetypes=[("Documents", "*.pdf *.docx"), ("PDF", "*.pdf"), ("Word", "*.docx")])
        if not path:
            return
        if key == "initial":
            self.initial_file = path
        else:
            self.changed_file = path
        label_widget.configure(text=os.path.basename(path), text_color="#111")
        self._update_btn()

    def _update_btn(self):
        if self.initial_file and self.changed_file:
            self.compare_btn.configure(state="normal")

    def _show_placeholder(self):
        for w in self.output_scroll.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.output_scroll,
                     text="Upload both files and click Compare",
                     font=ctk.CTkFont(size=13),
                     text_color="#ccc", fg_color="transparent").grid(
            row=0, column=0, pady=60)

    def run_diff(self):
        self.compare_btn.configure(state="disabled", text="Analysing...")
        self.after(120, self._do_diff)

    def _do_diff(self):
        # ── plug your backend here ─────────────────────────────────────────
        # import sys
        # sys.path.append("path/to/your/project")
        # from Backend import ReadPdf, ReadDocx, LCS, TraceBack, DetectChanges, Pass2
        #
        # 
        #
        # og    = read_file(self.initial_file)
        # new   = read_file(self.changed_file)
        # dp    = LCS(og, new)
        # res   = TraceBack(dp, og, new)
        # final = DetectChanges(res)
        # Pass2(final)
        # ──────────────────────────────────────────────────────────────────
        

        def read_file(path):
            if path.endswith(".pdf"):
                return pdf.Extract_text_from_pdf(path)
            return docx.Extract_text_from_docx(path)
        
        ogLines = read_file(self.initial_file)
        newLines = read_file(self.changed_file)
        final = bk.CheckFiles(ogLines, newLines)
        # mock result
        # final = [
        #     ["KEEP",   "The quick brown fox jumps over the lazy dog.", ""],
        #     ["CHANGE", "The weather today is quite pleasant and sunny.",
        #                "The weather today is extremely hot and humid.",
        #                [["KEEP","The",""],["KEEP","weather",""],["KEEP","today",""],
        #                 ["KEEP","is",""],["DELETE","quite",""],["DELETE","pleasant",""],
        #                 ["DELETE","and",""],["DELETE","sunny.",""],
        #                 ["INSERT","extremely",""],["INSERT","hot",""],
        #                 ["INSERT","and",""],["INSERT","humid.",""]]],
        #     ["KEEP",   "Python is a versatile programming language.", ""],
        #     ["CHANGE", "The stock market showed significant gains today.",
        #                "The stock market showed significant losses today.",
        #                [["KEEP","The",""],["KEEP","stock",""],["KEEP","market",""],
        #                 ["KEEP","showed",""],["KEEP","significant",""],
        #                 ["DELETE","gains",""],["INSERT","losses",""],["KEEP","today.",""]]],
        #     ["DELETE", "Cybersecurity threats posed a significant challenge worldwide.", ""],
        #     ["KEEP",   "Consumer spending showed a moderate decline of eight percent.", ""],
        #     ["INSERT", "A brand new shopping mall has opened in the city center.", ""],
        #     ["KEEP",   "Regular exercise and a balanced diet are essential for good health.", ""],
        # ]

        self._render_results(final)
        self.compare_btn.configure(state="normal", text="Compare")

    def _render_results(self, final):
        for w in self.output_scroll.winfo_children():
            w.destroy()

        changed  = sum(1 for x in final if x[0] == "CHANGE")
        deleted  = sum(1 for x in final if x[0] == "DELETE")
        inserted = sum(1 for x in final if x[0] == "INSERT")

        self.output_title.configure(
            text=f"{os.path.basename(self.initial_file)}  →  {os.path.basename(self.changed_file)}")
        self.badge_change.configure(text=f"{changed} modified")
        self.badge_delete.configure(text=f"{deleted} deleted")
        self.badge_insert.configure(text=f"{inserted} inserted")

        row = 0
        for item in final:
            op = item[0]

            # if op == "KEEP":
            #     self._keep_line(row, item[1])
            #     row += 1

            if op == "DELETE":
                self._labeled_line(row, "REMOVED", item[1], "#991b1b", "#fff5f5")
                row += 1

            elif op == "INSERT":
                self._labeled_line(row, "ADDED", item[1], "#166534", "#f0fdf4")
                row += 1

            elif op == "CHANGE":
                lineResult = bk.Word_LCS(item)
                old_str:str = ''
                new_str:str = ''
                for operation in lineResult:
                    match(operation[0]):
                        case "KEEP":
                            old_str += " " + operation[1]
                            new_str += " " + operation[1]
                            
                        case "DELETE":
                            old_str += " **[" + operation[1] +"]**"
                            
                        case "INSERT":
                            new_str += " **[" + operation[1] +"]**"
                # print(f"OG: {old_str}\nNEW: {new_str}")
                # word_diff = item[3] if len(item) > 3 else None
                # old_str, new_str = self._word_strings(word_diff, item[1], item[2])
                self._change_block(row, old_str, new_str)
                row += 1

    def _keep_line(self, row, text):
        frame = ctk.CTkFrame(self.output_scroll, fg_color="transparent", corner_radius=0)
        frame.grid(row=row, column=0, sticky="ew", padx=16, pady=(6, 0))
        frame.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(frame, text=text,
                     font=ctk.CTkFont(size=12),
                     text_color="#777", anchor="w",
                     wraplength=760, justify="left",
                     fg_color="transparent").grid(row=0, column=0, sticky="ew")

    def _labeled_line(self, row, label, text, fg, bg):
        outer = ctk.CTkFrame(self.output_scroll, fg_color=bg, corner_radius=8)
        outer.grid(row=row, column=0, sticky="ew", padx=16, pady=(8, 0))
        outer.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(outer, text=label,
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color=fg, fg_color="transparent",
                     width=60, anchor="center").grid(
            row=0, column=0, padx=(10, 6), pady=10)

        ctk.CTkFrame(outer, width=1, fg_color=fg).grid(
            row=0, column=1, sticky="ns", pady=8)

        ctk.CTkLabel(outer, text=text,
                     font=ctk.CTkFont(size=12),
                     text_color=fg, anchor="w",
                     wraplength=680, justify="left",
                     fg_color="transparent").grid(
            row=0, column=2, sticky="ew", padx=12, pady=10)

    def _change_block(self, row, old_str, new_str):
        outer = ctk.CTkFrame(self.output_scroll, fg_color="#fafafa",
                             corner_radius=8, border_width=1, border_color="#e5e5e5")
        outer.grid(row=row, column=0, sticky="ew", padx=16, pady=(8, 0))
        outer.grid_columnconfigure(1, weight=1)

        # BEFORE row
        ctk.CTkLabel(outer, text="BEFORE",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color="#92400e", fg_color="transparent",
                     width=60, anchor="center").grid(
            row=0, column=0, padx=(10, 6), pady=(10, 4))

        ctk.CTkLabel(outer, text=old_str,
                     font=ctk.CTkFont(size=12),
                     text_color="#92400e", anchor="w",
                     wraplength=680, justify="left",
                     fg_color="transparent").grid(
            row=0, column=1, sticky="ew", padx=12, pady=(10, 4))

        # divider
        ctk.CTkFrame(outer, height=1, fg_color="#e5e5e5").grid(
            row=1, column=0, columnspan=2, sticky="ew", padx=10)

        # AFTER row
        ctk.CTkLabel(outer, text="AFTER",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color="#166534", fg_color="transparent",
                     width=60, anchor="center").grid(
            row=2, column=0, padx=(10, 6), pady=(4, 10))

        ctk.CTkLabel(outer, text=new_str,
                     font=ctk.CTkFont(size=12),
                     text_color="#166534", anchor="w",
                     wraplength=680, justify="left",
                     fg_color="transparent").grid(
            row=2, column=1, sticky="ew", padx=12, pady=(4, 10))

    def _word_strings(self, word_diff, fallback_old, fallback_new):
        if not word_diff:
            return fallback_old, fallback_new
        old, new = "", ""
        for word in word_diff:
            op, w = word[0], word[1]
            if op == "KEEP":
                old += w + " "
                new += w + " "
            elif op == "DELETE":
                old += f"[{w}] "
            elif op == "INSERT":
                new += f"[{w}] "
        return old.strip(), new.strip()
    
    


if __name__ == "__main__":
    app = DocDiffApp()
    app.mainloop()