from __future__ import annotations

import json
import os
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk

from aom_locator import AoMLocator
from analysis_tuning import AnalysisTuning, PRESETS
from balance_checker import BalanceChecker
from feedback_loop import FeedbackLoop
from generation_pipeline import GenerationPipeline
from i18n import I18N
from candidate_gallery import CandidateGallery
from image_stage_generator import ImageStageGenerator
from image_analyzer import ImageAnalyzer
from installer import Installer
from install_support import InstallSupport
from load_test_helper import LOAD_RESULTS, LoadTestHelper
from map_schema import MapData
from mod_cleanup_checker import ModCleanupChecker
from map_registration_cleaner import MapRegistrationCleaner
from selected_variant_installer import SelectedVariantInstaller
from text_extractor import TextExtractor
from user_corrections import UserCorrections, EXAMPLE_CORRECTIONS
from xs_generator import XSGenerator
from xs_debugger import XSDebugger
from xs_template_manager import XSTemplateManager


APP_TITLE = "AoM MapForge"
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
TEMPLATE_DIR = BASE_DIR / "templates"
LANGUAGE_DIR = BASE_DIR / "language"


class MapForgeApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.i18n = I18N(LANGUAGE_DIR, default_locale="ko_KR")
        self.title(APP_TITLE)
        self.geometry("1040x720")
        self.minsize(920, 640)
        self._configure_korean_fonts()

        self.image_path: Path | None = None
        self.current_map: MapData | None = None
        self.current_xs: str = ""
        self.current_files: dict[str, Path] = {}
        self.translatable_widgets: list[tuple[tk.Widget, str, str]] = []
        self.locale_codes = self.i18n.available_locales()
        self.locale_var = tk.StringVar()
        self.aom_path: Path | None = None

        self.analyzer = ImageAnalyzer(TEMPLATE_DIR)
        self.extractor = TextExtractor(TEMPLATE_DIR)
        self.balance_checker = BalanceChecker(self.i18n)
        self.generator = XSGenerator(TEMPLATE_DIR, self.i18n)
        self.pipeline = GenerationPipeline(TEMPLATE_DIR, OUTPUT_DIR, self.i18n)
        self.template_manager = XSTemplateManager(TEMPLATE_DIR, OUTPUT_DIR)
        self.image_stage_generator = ImageStageGenerator(OUTPUT_DIR)
        self.xs_debugger = XSDebugger()
        self.installer = Installer()
        self.install_support = InstallSupport(OUTPUT_DIR)
        self.cleanup_checker = ModCleanupChecker()
        self.registration_cleaner = MapRegistrationCleaner(OUTPUT_DIR)
        self.aom_locator = AoMLocator(OUTPUT_DIR / "settings.json")
        self.load_helper = LoadTestHelper(OUTPUT_DIR)
        self.feedback_loop = FeedbackLoop()
        self.user_corrections = UserCorrections(OUTPUT_DIR / "user_corrections.json")
        self.tuning_vars: dict[str, tk.DoubleVar] = {}
        self.preset_var = tk.StringVar(value="hand_drawn")
        self.candidate_gallery = CandidateGallery(OUTPUT_DIR / "candidates")
        self.selected_installer = SelectedVariantInstaller(OUTPUT_DIR)
        self.selected_variant: Path | None = None
        self.candidate_images: list[ImageTk.PhotoImage] = []
        self.developer_mode_var = tk.BooleanVar(value=False)

        OUTPUT_DIR.mkdir(exist_ok=True)
        self._build_ui()
        self._refresh_language()

    def _configure_korean_fonts(self) -> None:
        default_font = ("Malgun Gothic", 10)
        title_font = ("Malgun Gothic", 18, "bold")
        self.option_add("*Font", default_font)
        style = ttk.Style(self)
        style.configure(".", font=default_font)
        style.configure("Title.TLabel", font=title_font)

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=12)
        root.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(root, text=APP_TITLE, style="Title.TLabel")
        title.pack(anchor=tk.W)

        header = ttk.Frame(root)
        header.pack(fill=tk.X, pady=(2, 12))

        subtitle = ttk.Label(header, wraplength=720)
        subtitle.pack(side=tk.LEFT, anchor=tk.W, fill=tk.X, expand=True)
        self._track(subtitle, "text", "app.subtitle")

        language_frame = ttk.Frame(header)
        language_frame.pack(side=tk.RIGHT, anchor=tk.E)
        language_label = ttk.Label(language_frame)
        language_label.pack(side=tk.LEFT, padx=(0, 6))
        self._track(language_label, "text", "labels.language")

        self.language_combo = ttk.Combobox(language_frame, textvariable=self.locale_var, state="readonly", width=16)
        self.language_combo.pack(side=tk.LEFT)
        self.language_combo.bind("<<ComboboxSelected>>", self._on_language_changed)

        top = ttk.Frame(root)
        top.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(top)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10))

        right = ttk.Frame(top)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        choose_button = ttk.Button(left, command=self.choose_image)
        choose_button.pack(fill=tk.X)
        self._track(choose_button, "text", "buttons.import_image")

        self.image_label = ttk.Label(left, wraplength=300)
        self.image_label.pack(fill=tk.X, pady=(6, 14))
        self._track(self.image_label, "text", "labels.no_image_selected")

        map_name_label = ttk.Label(left)
        map_name_label.pack(anchor=tk.W)
        self._track(map_name_label, "text", "labels.map_name")
        self.map_name_var = tk.StringVar(value="custom_map")
        ttk.Entry(left, textvariable=self.map_name_var).pack(fill=tk.X, pady=(2, 10))

        players_label = ttk.Label(left)
        players_label.pack(anchor=tk.W)
        self._track(players_label, "text", "labels.player_count")
        self.players_var = tk.IntVar(value=2)
        ttk.Combobox(
            left,
            textvariable=self.players_var,
            values=[2, 4, 6, 8],
            state="readonly",
            width=8,
        ).pack(anchor=tk.W, pady=(2, 10))

        balance_mode_label = ttk.Label(left)
        balance_mode_label.pack(anchor=tk.W)
        self._track(balance_mode_label, "text", "labels.balance_mode")
        self.balance_mode_var = tk.StringVar(value="1v1")
        ttk.Combobox(
            left,
            textvariable=self.balance_mode_var,
            values=["1v1", "2v2", "3v3", "4v4"],
            state="readonly",
            width=8,
        ).pack(anchor=tk.W, pady=(2, 10))

        notes_label = ttk.Label(left)
        notes_label.pack(anchor=tk.W)
        self._track(notes_label, "text", "labels.design_notes")
        self.notes_text = tk.Text(left, height=11, width=38, wrap=tk.WORD)
        self.notes_text.pack(fill=tk.X, pady=(2, 10))

        analyze_button = ttk.Button(left, command=self.analyze_map)
        analyze_button.pack(fill=tk.X, pady=(4, 0))
        self._track(analyze_button, "text", "buttons.analyze_json")

        generate_button = ttk.Button(left, command=self.generate_xs)
        generate_button.pack(fill=tk.X, pady=(6, 0))
        self._track(generate_button, "text", "buttons.generate_xs")

        full_generate_button = ttk.Button(left, command=self.generate_full_map)
        full_generate_button.pack(fill=tk.X, pady=(6, 0))
        self._track(full_generate_button, "text", "buttons.generate_full_map")

        minimal_button = ttk.Button(left, command=self.generate_minimal_map)
        minimal_button.pack(fill=tk.X, pady=(6, 0))
        self._track(minimal_button, "text", "buttons.generate_minimal_map")

        safe_button = ttk.Button(left, command=self.generate_safe_map)
        safe_button.pack(fill=tk.X, pady=(6, 0))
        self._track(safe_button, "text", "buttons.generate_safe_map")

        debug_button = ttk.Button(left, command=self.debug_xs)
        debug_button.pack(fill=tk.X, pady=(6, 0))
        self._track(debug_button, "text", "buttons.debug_xs")

        install_choice_label = ttk.Label(left)
        install_choice_label.pack(anchor=tk.W, pady=(10, 0))
        self._track(install_choice_label, "text", "labels.install_map_type")
        self.install_map_var = tk.StringVar(value="safe")
        ttk.Combobox(left, textvariable=self.install_map_var, values=["minimal", "safe", "image"], state="readonly").pack(fill=tk.X, pady=(2, 0))

        install_button = ttk.Button(left, command=self.install_mod)
        install_button.pack(fill=tk.X, pady=(6, 0))
        self._track(install_button, "text", "buttons.install_to_aom")

        install_safe_button = ttk.Button(left, command=self.install_safe_map)
        install_safe_button.pack(fill=tk.X, pady=(6, 0))
        self._track(install_safe_button, "text", "buttons.install_safe_map")

        manual_button = ttk.Button(left, command=self.create_manual_install_package)
        manual_button.pack(fill=tk.X, pady=(6, 0))
        self._track(manual_button, "text", "buttons.create_manual_install")

        developer_mode_check = ttk.Checkbutton(left, variable=self.developer_mode_var)
        developer_mode_check.pack(fill=tk.X, pady=(6, 0))
        self._track(developer_mode_check, "text", "labels.developer_mode")

        admin_button = ttk.Button(left, command=self.relaunch_as_admin)
        admin_button.pack(fill=tk.X, pady=(6, 0))
        self._track(admin_button, "text", "buttons.relaunch_admin")

        test_minimal_button = ttk.Button(left, command=self.install_test_minimal)
        test_minimal_button.pack(fill=tk.X, pady=(6, 0))
        self._track(test_minimal_button, "text", "buttons.install_test_minimal")

        verify_sha_button = ttk.Button(left, command=self.verify_game_sha)
        verify_sha_button.pack(fill=tk.X, pady=(6, 0))
        self._track(verify_sha_button, "text", "buttons.verify_game_sha")

        cleanup_button = ttk.Button(left, command=self.check_duplicate_mods)
        cleanup_button.pack(fill=tk.X, pady=(6, 0))
        self._track(cleanup_button, "text", "buttons.check_duplicate_mods")

        cleanup_maps_button = ttk.Button(left, command=self.cleanup_duplicate_maps)
        cleanup_maps_button.pack(fill=tk.X, pady=(6, 0))
        self._track(cleanup_maps_button, "text", "buttons.cleanup_duplicate_maps")

        commands_button = ttk.Button(left, command=self.open_install_commands)
        commands_button.pack(fill=tk.X, pady=(6, 0))
        self._track(commands_button, "text", "buttons.open_install_commands")

        registration_button = ttk.Button(left, command=self.check_game_registration)
        registration_button.pack(fill=tk.X, pady=(6, 0))
        self._track(registration_button, "text", "buttons.check_registration")

        locate_button = ttk.Button(left, command=self.locate_aom)
        locate_button.pack(fill=tk.X, pady=(6, 0))
        self._track(locate_button, "text", "buttons.locate_aom")

        feedback_label = ttk.Label(left)
        feedback_label.pack(anchor=tk.W, pady=(10, 0))
        self._track(feedback_label, "text", "labels.load_test_result")
        self.feedback_var = tk.StringVar(value=LOAD_RESULTS[0])
        self.feedback_combo = ttk.Combobox(left, textvariable=self.feedback_var, state="readonly")
        self.feedback_combo.pack(fill=tk.X, pady=(2, 4))
        self.feedback_text = tk.Text(left, height=3, width=38, wrap=tk.WORD)
        self.feedback_text.pack(fill=tk.X)
        feedback_button = ttk.Button(left, command=self.save_load_feedback)
        feedback_button.pack(fill=tk.X, pady=(6, 0))
        self._track(feedback_button, "text", "buttons.save_load_feedback")

        readme_button = ttk.Button(left, command=self.show_readme)
        readme_button.pack(fill=tk.X, pady=(6, 0))
        self._track(readme_button, "text", "buttons.open_readme")

        self.notebook = ttk.Notebook(right)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.json_text = tk.Text(self.notebook, wrap=tk.NONE)
        self.xs_text = tk.Text(self.notebook, wrap=tk.NONE)
        self.report_text = tk.Text(self.notebook, wrap=tk.WORD)
        self.tuning_frame = ttk.Frame(self.notebook, padding=10)
        self.corrections_text = tk.Text(self.tuning_frame, height=10, wrap=tk.NONE)
        self.candidate_frame = ttk.Frame(self.notebook, padding=10)
        self.candidate_detail = tk.Text(self.candidate_frame, wrap=tk.WORD)

        self.notebook.add(self.json_text)
        self.notebook.add(self.xs_text)
        self.notebook.add(self.report_text)
        self.notebook.add(self.tuning_frame)
        self.notebook.add(self.candidate_frame)
        self._build_tuning_tab()
        self._build_candidate_tab()

    def choose_image(self) -> None:
        path = filedialog.askopenfilename(
            title=self.i18n.t("dialogs.select_image_title"),
            filetypes=[
                (self.i18n.t("filetypes.image_files"), "*.png *.jpg *.jpeg *.bmp *.webp"),
                (self.i18n.t("filetypes.all_files"), "*.*"),
            ],
        )
        if not path:
            return
        self.image_path = Path(path)
        self.image_label.config(text=str(self.image_path))

    def analyze_map(self) -> None:
        try:
            notes = self.notes_text.get("1.0", tk.END).strip()
            map_name = self.map_name_var.get().strip() or "custom_map"
            players = int(self.players_var.get())

            image_notes = self.extractor.extract(self.image_path)
            combined_notes = "\n".join(part for part in [notes, image_notes] if part)
            self.current_map = self.analyzer.analyze(
                image_path=self.image_path,
                map_name=map_name,
                players=players,
                notes=combined_notes,
            )
            self.current_map.balance_mode = self.balance_mode_var.get()

            report = self.balance_checker.check(self.current_map)
            self.current_map.balance_rules.extend(report.rules)

            self._write_json(self.current_map)
            self._write_report(report.to_text())
        except Exception as exc:
            messagebox.showerror(self.i18n.t("dialogs.error"), self.i18n.t("messages.analysis_failed", error=exc))

    def generate_xs(self) -> None:
        try:
            if self.current_map is None:
                self.analyze_map()
            if self.current_map is None:
                return

            self.current_xs = self.generator.generate(self.current_map)
            xs_path = OUTPUT_DIR / f"{self.current_map.map_name}.xs"
            json_path = OUTPUT_DIR / f"{self.current_map.map_name}.json"

            xs_path.write_text(self.current_xs, encoding="utf-8")
            json_path.write_text(json.dumps(self.current_map.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")

            self.xs_text.delete("1.0", tk.END)
            self.xs_text.insert("1.0", self.current_xs)
            self._append_report(self.i18n.t("messages.generated_files", xs_path=xs_path, json_path=json_path))
            messagebox.showinfo(self.i18n.t("dialogs.success"), self.i18n.t("messages.map_generated"))
        except Exception as exc:
            messagebox.showerror(self.i18n.t("dialogs.error"), self.i18n.t("messages.generation_failed", error=exc))

    def generate_full_map(self) -> None:
        try:
            notes = self.notes_text.get("1.0", tk.END).strip()
            map_name = self.map_name_var.get().strip() or "generated_map"
            players = int(self.players_var.get())
            result = self.pipeline.run(
                image_path=self.image_path,
                map_name=map_name,
                players=players,
                notes=notes,
                balance_mode=self.balance_mode_var.get(),
            )
            self.current_map = result.map_data
            self.current_xs = result.xs_code
            self.current_files = result.files
            self._write_json(self.current_map)
            self.xs_text.delete("1.0", tk.END)
            self.xs_text.insert("1.0", self.current_xs)
            file_lines = "\n".join(str(path) for path in result.files.values())
            self._write_report(result.balance_text + self.i18n.t("messages.full_generation_complete", files=file_lines))
            messagebox.showinfo(self.i18n.t("dialogs.success"), self.i18n.t("messages.full_generation_success"))
        except Exception as exc:
            messagebox.showerror(self.i18n.t("dialogs.error"), self.i18n.t("messages.full_generation_failed", error=exc))

    def _build_tuning_tab(self) -> None:
        preset_row = ttk.Frame(self.tuning_frame)
        preset_row.pack(fill=tk.X)
        preset_label = ttk.Label(preset_row)
        preset_label.pack(side=tk.LEFT)
        self._track(preset_label, "text", "labels.analysis_preset")
        preset_combo = ttk.Combobox(preset_row, textvariable=self.preset_var, values=list(PRESETS.keys()), state="readonly", width=24)
        preset_combo.pack(side=tk.LEFT, padx=8)
        preset_combo.bind("<<ComboboxSelected>>", lambda _event: self.apply_tuning_preset())

        sliders = ttk.Frame(self.tuning_frame)
        sliders.pack(fill=tk.X, pady=8)
        tuning = AnalysisTuning.load(OUTPUT_DIR / "analysis_tuning.json")
        self.preset_var.set(tuning.preset)
        slider_defs = [
            ("water_tolerance", "labels.water_color_range"),
            ("forest_tolerance", "labels.forest_color_range"),
            ("mountain_tolerance", "labels.mountain_color_range"),
            ("road_tolerance", "labels.road_color_range"),
            ("gold_tolerance", "labels.gold_marker_color"),
            ("player_tolerance", "labels.player_marker_color"),
            ("settlement_tolerance", "labels.settlement_marker_color"),
            ("noise_removal", "labels.noise_removal"),
            ("min_area", "labels.min_area"),
            ("coordinate_correction", "labels.coordinate_correction"),
        ]
        for index, (field, label_key) in enumerate(slider_defs):
            label = ttk.Label(sliders)
            label.grid(row=index, column=0, sticky=tk.W, pady=2)
            self._track(label, "text", label_key)
            var = tk.DoubleVar(value=float(getattr(tuning, field)))
            self.tuning_vars[field] = var
            scale = ttk.Scale(sliders, from_=0, to=100, variable=var, command=lambda _v: self.save_tuning_settings(silent=True))
            scale.grid(row=index, column=1, sticky=tk.EW, padx=8)
            sliders.columnconfigure(1, weight=1)

        buttons = ttk.Frame(self.tuning_frame)
        buttons.pack(fill=tk.X, pady=6)
        for key, command in [
            ("buttons.save_tuning", self.save_tuning_settings),
            ("buttons.refresh_preview", self.refresh_preview_now),
            ("buttons.recalculate_similarity", self.recalculate_similarity),
            ("buttons.analyze_diff", self.analyze_difference),
            ("buttons.suggest_autocorrect", self.suggest_autocorrect),
            ("buttons.apply_suggestions", self.apply_suggestions),
            ("buttons.compare_before_after", self.compare_before_after),
            ("buttons.save_corrections", self.save_user_corrections),
        ]:
            button = ttk.Button(buttons, command=command)
            button.pack(side=tk.LEFT, padx=3, pady=2)
            self._track(button, "text", key)

        correction_label = ttk.Label(self.tuning_frame)
        correction_label.pack(anchor=tk.W, pady=(8, 2))
        self._track(correction_label, "text", "labels.manual_corrections")
        self.corrections_text.pack(fill=tk.BOTH, expand=True)
        self.load_user_corrections()

    def _build_candidate_tab(self) -> None:
        toolbar = ttk.Frame(self.candidate_frame)
        toolbar.pack(fill=tk.X, pady=(0, 8))
        for key, command in [
            ("buttons.refresh_candidates", self.refresh_candidate_gallery),
            ("buttons.select_candidate", self.select_current_candidate),
            ("buttons.open_candidate_preview", self.open_selected_candidate_preview),
            ("buttons.install_selected_candidate", self.install_selected_candidate),
            ("buttons.package_selected_candidate", self.package_selected_candidate),
        ]:
            button = ttk.Button(toolbar, command=command)
            button.pack(side=tk.LEFT, padx=3)
            self._track(button, "text", key)
        content = ttk.Frame(self.candidate_frame)
        content.pack(fill=tk.BOTH, expand=True)
        self.candidate_cards = ttk.Frame(content)
        self.candidate_cards.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.candidate_detail.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        self.refresh_candidate_gallery()

    def refresh_candidate_gallery(self) -> None:
        for child in self.candidate_cards.winfo_children():
            child.destroy()
        self.candidate_images.clear()
        cards = self.candidate_gallery.load()
        if not cards:
            label = ttk.Label(self.candidate_cards, text=self.i18n.t("messages.no_candidates"))
            label.pack(anchor=tk.W)
            return
        for index, card in enumerate(cards):
            frame = ttk.Frame(self.candidate_cards, padding=8, relief=tk.RIDGE)
            frame.grid(row=index // 2, column=index % 2, sticky=tk.NSEW, padx=6, pady=6)
            image_label = ttk.Label(frame)
            image_label.pack()
            image = self._candidate_thumbnail(Path(card["preview"]))
            if image:
                self.candidate_images.append(image)
                image_label.configure(image=image)
            title = ttk.Label(frame, text=card["name"])
            title.pack(anchor=tk.W)
            scores = card["scores"]
            info = (
                f"{self.i18n.t('labels.total_score')}: {card['total']}\n"
                f"{self.i18n.t('labels.original_similarity')}: {scores.get('similarity', 0)}\n"
                f"{self.i18n.t('labels.balance_score')}: {scores.get('resource_balance', 0)}\n"
                f"{self.i18n.t('labels.team_fit')}: {scores.get('team_fit', 0)}\n"
                f"{self.i18n.t('labels.safety_score')}: {scores.get('load_stability', 0)}\n"
                f"{self.i18n.t('labels.recommendation_tags')}: {', '.join(card['tags'])}"
            )
            ttk.Label(frame, text=info, wraplength=220).pack(anchor=tk.W)
            frame.bind("<Button-1>", lambda _event, c=card: self.show_candidate_detail(c))
            for child in frame.winfo_children():
                child.bind("<Button-1>", lambda _event, c=card: self.show_candidate_detail(c))

    def show_candidate_detail(self, card: dict[str, object]) -> None:
        self.selected_variant = Path(str(card["folder"]))
        detail = {
            "selected": card["name"],
            "scores": card.get("scores", {}),
            "tags": card.get("tags", []),
            "similarity": card.get("similarity", {}),
            "balance": card.get("balance", {}),
            "meta_balance": card.get("meta", {}),
            "variant_map_summary": self._variant_summary(card.get("variant_map", {})),
        }
        self.candidate_detail.delete("1.0", tk.END)
        self.candidate_detail.insert("1.0", json.dumps(detail, ensure_ascii=False, indent=2))

    def select_current_candidate(self) -> None:
        if self.selected_variant is None:
            messagebox.showwarning(self.i18n.t("dialogs.warning"), self.i18n.t("messages.select_candidate_first"))
            return
        path = OUTPUT_DIR / "selected_candidate.json"
        path.write_text(json.dumps({"selected": self.selected_variant.name, "folder": str(self.selected_variant)}, ensure_ascii=False, indent=2), encoding="utf-8")
        self.candidate_gallery.write_report(OUTPUT_DIR / "candidates" / "candidate_gallery_report.html", selected=self.selected_variant.name)
        self._append_report(self.i18n.t("messages.candidate_selected", name=self.selected_variant.name) + "\n")

    def open_selected_candidate_preview(self) -> None:
        if self.selected_variant is None:
            messagebox.showwarning(self.i18n.t("dialogs.warning"), self.i18n.t("messages.select_candidate_first"))
            return
        preview = self.selected_variant / "preview.png"
        if preview.exists():
            os.startfile(preview)

    def package_selected_candidate(self) -> None:
        if self.selected_variant is None:
            messagebox.showwarning(self.i18n.t("dialogs.warning"), self.i18n.t("messages.select_candidate_first"))
            return
        package = self.selected_installer.create_manual_package(self.selected_variant)
        command = self.selected_installer.create_install_commands(self._game_root_or_prompt() or Path("E:/ststst/steamapps/common/Age of Mythology"), package, self.selected_variant)
        self.candidate_gallery.write_report(OUTPUT_DIR / "candidates" / "candidate_gallery_report.html", selected=self.selected_variant.name, install_status={"package": str(package), "commands": str(command)})
        self._append_report(self.i18n.t("messages.selected_package_created", package=package, command=command) + "\n")

    def install_selected_candidate(self) -> None:
        if self.selected_variant is None:
            messagebox.showwarning(self.i18n.t("dialogs.warning"), self.i18n.t("messages.select_candidate_first"))
            return
        result = self.selected_installer.install_or_package(self.selected_variant, self._game_root_or_prompt())
        (OUTPUT_DIR / "selected_variant_install_result.json").write_text(json.dumps(result.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        self.candidate_gallery.write_report(OUTPUT_DIR / "candidates" / "candidate_gallery_report.html", selected=self.selected_variant.name, install_status=result.to_dict())
        self._append_report(json.dumps(result.to_dict(), ensure_ascii=False, indent=2) + "\n")

    def _candidate_thumbnail(self, path: Path) -> ImageTk.PhotoImage | None:
        if not path.exists():
            return None
        try:
            image = Image.open(path).resize((220, 220))
            return ImageTk.PhotoImage(image)
        except Exception:
            return None

    def _variant_summary(self, data: object) -> dict[str, object]:
        if not isinstance(data, dict):
            return {}
        return {
            "players": len(data.get("player_starts", [])),
            "water": len(data.get("water", [])),
            "forests": len(data.get("forests", [])),
            "gold_mines": len(data.get("gold_mines", [])),
            "animals": len(data.get("animals", [])),
            "settlements": len(data.get("settlements", [])),
            "chokepoints": len(data.get("chokepoints", [])),
        }

    def apply_tuning_preset(self) -> None:
        tuning = AnalysisTuning.from_preset(self.preset_var.get())
        for field, var in self.tuning_vars.items():
            var.set(float(getattr(tuning, field)))
        self.save_tuning_settings()

    def save_tuning_settings(self, silent: bool = False) -> None:
        tuning = AnalysisTuning(preset=self.preset_var.get(), **{key: var.get() for key, var in self.tuning_vars.items()})
        path = tuning.save(OUTPUT_DIR / "analysis_tuning.json")
        if not silent:
            self._append_report(self.i18n.t("messages.tuning_saved", path=path) + "\n")

    def load_user_corrections(self) -> None:
        path = self.user_corrections.ensure_example()
        self.corrections_text.delete("1.0", tk.END)
        self.corrections_text.insert("1.0", path.read_text(encoding="utf-8"))

    def save_user_corrections(self) -> None:
        try:
            data = json.loads(self.corrections_text.get("1.0", tk.END))
            path = self.user_corrections.save(data)
            self._append_report(self.i18n.t("messages.corrections_saved", path=path) + "\n")
        except Exception as exc:
            messagebox.showerror(self.i18n.t("dialogs.error"), self.i18n.t("messages.corrections_failed", error=exc))

    def refresh_preview_now(self) -> None:
        self.save_tuning_settings(silent=True)
        self.save_user_corrections()
        self.generate_full_map()

    def recalculate_similarity(self) -> None:
        self.refresh_preview_now()
        self._append_report(self.i18n.t("messages.similarity_recalculated") + "\n")

    def analyze_difference(self) -> None:
        path = OUTPUT_DIR / "generated_comparison.png"
        self._append_report(self.i18n.t("messages.diff_analyzed", path=path) + "\n")

    def suggest_autocorrect(self) -> None:
        suggestion = {
            "suggestions": [
                "차이 이미지에서 붉은 영역이 물/숲 주변에 많으면 해당 색상 범위를 넓혀보세요.",
                "시작 위치가 어긋나면 player_starts를 user_corrections.json에 직접 입력하세요.",
                "작은 표식이 누락되면 최소 영역 크기와 노이즈 제거 강도를 낮추세요.",
            ],
            "safe": "제안 적용 전 generated_map.xs 검증 실패 시 safe_generated_map.xs로 롤백됩니다.",
        }
        path = OUTPUT_DIR / "autocorrect_suggestions.json"
        path.write_text(json.dumps(suggestion, ensure_ascii=False, indent=2), encoding="utf-8")
        self._append_report(self.i18n.t("messages.suggestions_created", path=path) + "\n")

    def apply_suggestions(self) -> None:
        if self.tuning_vars:
            self.tuning_vars["min_area"].set(max(5, self.tuning_vars["min_area"].get() - 4))
            self.tuning_vars["noise_removal"].set(max(10, self.tuning_vars["noise_removal"].get() - 5))
            self.save_tuning_settings()
            self.refresh_preview_now()

    def compare_before_after(self) -> None:
        before = OUTPUT_DIR / "generated_comparison.png"
        after = OUTPUT_DIR / "generated_comparison_after.png"
        if before.exists():
            after.write_bytes(before.read_bytes())
        self.refresh_preview_now()
        self._append_report(self.i18n.t("messages.before_after_ready", before=before, after=after) + "\n")

    def install_mod(self) -> None:
        try:
            self._ensure_template_outputs()
            manual_root, command_path = self._prepare_manual_install_assets()
            install_mode = self.install_map_var.get()
            xs_path = self._xs_path_for_install_mode(install_mode)
            self.current_xs = xs_path.read_text(encoding="utf-8")

            target_root = self.aom_path
            if target_root is None:
                found, notes = self.aom_locator.locate()
                self._append_report("\n".join(notes) + "\n")
                target_root = found
            if target_root is None:
                selected = filedialog.askdirectory(title=self.i18n.t("dialogs.select_mods_folder"))
                if not selected:
                    return
                target_root = Path(selected)

            try:
                installed = self.installer.install_xs(
                    xs_code=self.current_xs,
                    map_name="generated_map",
                    mods_root=Path(target_root),
                )
            except PermissionError:
                self._append_report(self.i18n.t("messages.install_permission_failed", manual=manual_root, commands=command_path) + "\n")
                messagebox.showwarning(self.i18n.t("dialogs.warning"), self.i18n.t("messages.install_permission_failed", manual=manual_root, commands=command_path))
                return
            self.aom_path = Path(target_root)
            allowed = self._template_object_names()
            summary = self.load_helper.inspect_install(installed, allowed)
            registration = self.installer.validate_registration(Path(target_root))
            self._append_report(self.i18n.t("messages.installed_file", installed=installed))
            self._append_report("\n" + "\n".join(f"{key}: {value}" for key, value in summary.checks.items()) + "\n")
            self._append_report(self._format_registration_result(registration))
            messagebox.showinfo(self.i18n.t("dialogs.success"), self.i18n.t("messages.install_complete", installed=installed))
        except Exception as exc:
            messagebox.showerror(self.i18n.t("dialogs.error"), self.i18n.t("messages.install_failed", error=exc))

    def generate_minimal_map(self) -> None:
        outputs = self.template_manager.write_outputs("minimal")
        self.current_xs = outputs["generated"].read_text(encoding="utf-8")
        self.xs_text.delete("1.0", tk.END)
        self.xs_text.insert("1.0", self.current_xs)
        self._append_report(self.i18n.t("messages.minimal_generated", path=outputs["minimal"]) + "\n")

    def generate_safe_map(self) -> None:
        outputs = self.template_manager.write_outputs("safe")
        self.current_xs = outputs["generated"].read_text(encoding="utf-8")
        self.xs_text.delete("1.0", tk.END)
        self.xs_text.insert("1.0", self.current_xs)
        self._append_report(self.i18n.t("messages.safe_generated", path=outputs["safe"]) + "\n")

    def debug_xs(self) -> None:
        self._ensure_template_outputs()
        target = OUTPUT_DIR / "generated_map.xs"
        result = self.xs_debugger.inspect(target)
        report_path = OUTPUT_DIR / "xs_debug_report.txt"
        report_path.write_text(result.to_text(), encoding="utf-8")
        self._append_report("\n" + result.to_text() + "\n")

    def install_safe_map(self) -> None:
        self.install_map_var.set("safe")
        self.generate_safe_map()
        self.install_mod()

    def create_manual_install_package(self) -> None:
        try:
            manual_root, command_path = self._prepare_manual_install_assets()
            self._append_report(self.i18n.t("messages.manual_install_created", manual=manual_root, commands=command_path) + "\n")
            messagebox.showinfo(self.i18n.t("dialogs.success"), self.i18n.t("messages.manual_install_created", manual=manual_root, commands=command_path))
        except Exception as exc:
            messagebox.showerror(self.i18n.t("dialogs.error"), self.i18n.t("messages.manual_install_failed", error=exc))

    def relaunch_as_admin(self) -> None:
        if self.install_support.is_admin():
            messagebox.showinfo(self.i18n.t("dialogs.success"), self.i18n.t("messages.already_admin"))
            return
        if self.install_support.relaunch_as_admin():
            self._append_report(self.i18n.t("messages.admin_relaunch_started") + "\n")
        else:
            messagebox.showwarning(self.i18n.t("dialogs.warning"), self.i18n.t("messages.admin_relaunch_failed"))

    def install_test_minimal(self) -> None:
        try:
            manual_root, command_path = self._prepare_manual_install_assets()
            game_root = self._game_root_or_prompt()
            if game_root is None:
                return
            try:
                verification = self.install_support.install_test_minimal(game_root, manual_root)
            except PermissionError:
                self._append_report(self.i18n.t("messages.install_permission_failed", manual=manual_root, commands=command_path) + "\n")
                messagebox.showwarning(self.i18n.t("dialogs.warning"), self.i18n.t("messages.install_permission_failed", manual=manual_root, commands=command_path))
                return
            self._append_report(self._format_install_verification(verification))
        except Exception as exc:
            messagebox.showerror(self.i18n.t("dialogs.error"), self.i18n.t("messages.install_failed", error=exc))

    def verify_game_sha(self) -> None:
        try:
            self._ensure_template_outputs()
            game_root = self._game_root_or_prompt()
            if game_root is None:
                return
            verification = self.install_support.verify_install(game_root, OUTPUT_DIR / "generated_map.xs")
            cleanup = self.cleanup_checker.inspect(game_root)
            self.install_support.append_validation_report(
                OUTPUT_DIR / "validation_report.html",
                verification,
                cleanup,
                self.install_support.is_admin(),
                self.install_support.can_write(game_root / "mods"),
            )
            self._append_report(self._format_install_verification(verification))
        except Exception as exc:
            messagebox.showerror(self.i18n.t("dialogs.error"), self.i18n.t("messages.registration_failed", error=exc))

    def check_duplicate_mods(self) -> None:
        try:
            game_root = self._game_root_or_prompt()
            if game_root is None:
                return
            report = self.cleanup_checker.inspect(game_root)
            (OUTPUT_DIR / "mod_cleanup_report.txt").write_text(report.to_text(), encoding="utf-8")
            self._append_report("\n" + report.to_text() + "\n")
        except Exception as exc:
            messagebox.showerror(self.i18n.t("dialogs.error"), self.i18n.t("messages.registration_failed", error=exc))

    def cleanup_duplicate_maps(self) -> None:
        try:
            game_root = self._game_root_or_prompt()
            if game_root is None:
                return
            result = self.registration_cleaner.cleanup(game_root, self.developer_mode_var.get())
            self._append_report("\n" + result.to_text() + "\n")
            if result.errors or (result.warnings and not result.direct_cleanup):
                messagebox.showwarning(self.i18n.t("dialogs.warning"), self.i18n.t("messages.cleanup_maps_needs_action", commands=result.command_path))
            else:
                messagebox.showinfo(self.i18n.t("dialogs.success"), self.i18n.t("messages.cleanup_maps_complete", count=result.active_map_count_after, commands=result.command_path))
        except Exception as exc:
            messagebox.showerror(self.i18n.t("dialogs.error"), self.i18n.t("messages.cleanup_maps_failed", error=exc))

    def open_install_commands(self) -> None:
        command_path = OUTPUT_DIR / "install_commands.txt"
        if not command_path.exists():
            self.create_manual_install_package()
        if command_path.exists():
            os.startfile(command_path)

    def check_game_registration(self) -> None:
        try:
            if self.current_map is None or not self.current_xs:
                self.generate_full_map()
            if not self.current_xs:
                return

            target_root = self.aom_path
            if target_root is None:
                found, notes = self.aom_locator.locate()
                self._append_report("\n".join(notes) + "\n")
                target_root = found
            if target_root is None:
                selected = filedialog.askdirectory(title=self.i18n.t("dialogs.select_mods_folder"))
                if not selected:
                    return
                target_root = Path(selected)

            self.installer.install_xs(self.current_xs, "generated_map", Path(target_root))
            result = self.installer.validate_registration(Path(target_root))
            self._append_report(self._format_registration_result(result))
            if result.get("likely_visible"):
                messagebox.showinfo(self.i18n.t("dialogs.success"), self.i18n.t("messages.registration_yes"))
            else:
                messagebox.showwarning(self.i18n.t("dialogs.warning"), self.i18n.t("messages.registration_no"))
        except Exception as exc:
            messagebox.showerror(self.i18n.t("dialogs.error"), self.i18n.t("messages.registration_failed", error=exc))

    def locate_aom(self) -> None:
        found, notes = self.aom_locator.locate()
        if found is None:
            selected = filedialog.askdirectory(title=self.i18n.t("dialogs.select_aom_folder"))
            if selected:
                found = Path(selected)
                self.aom_locator.save(found)
                notes.append(self.i18n.t("messages.manual_aom_path_saved", path=found))
        self.aom_path = found
        self._append_report("\n" + "\n".join(notes) + "\n")

    def save_load_feedback(self) -> None:
        result = self.feedback_var.get()
        result = self._feedback_canonical(result)
        details = self.feedback_text.get("1.0", tk.END).strip()
        path = self.load_helper.save_feedback(result, details)
        recommendations = self.feedback_loop.recommendations({"result": result, "details": details})
        self._append_report(self.i18n.t("messages.feedback_saved", path=path) + "\n")
        if recommendations:
            self._append_report("\n".join(recommendations) + "\n")

    def show_readme(self) -> None:
        readme = BASE_DIR / "README.md"
        if readme.exists():
            self._append_report(self.i18n.t("messages.readme_header") + readme.read_text(encoding="utf-8"))
        else:
            messagebox.showwarning(self.i18n.t("dialogs.warning"), self.i18n.t("messages.readme_missing"))

    def _on_language_changed(self, _event: tk.Event) -> None:
        selected_name = self.locale_var.get()
        for locale in self.locale_codes:
            if self.i18n.display_name(locale) == selected_name:
                self.i18n.set_locale(locale)
                self.balance_checker = BalanceChecker(self.i18n)
                self.generator = XSGenerator(TEMPLATE_DIR, self.i18n)
                self.pipeline = GenerationPipeline(TEMPLATE_DIR, OUTPUT_DIR, self.i18n)
                self._refresh_language()
                break

    def _refresh_language(self) -> None:
        self.locale_codes = self.i18n.available_locales()
        language_names = [self.i18n.display_name(locale) for locale in self.locale_codes]
        self.language_combo.config(values=language_names)
        self.locale_var.set(self.i18n.display_name(self.i18n.locale))

        for widget, option, key in self.translatable_widgets:
            widget.config(**{option: self.i18n.t(key)})

        self.notebook.tab(0, text=self.i18n.t("tabs.coordinate_json"))
        self.notebook.tab(1, text=self.i18n.t("tabs.xs_code"))
        self.notebook.tab(2, text=self.i18n.t("tabs.balance_help"))
        self.notebook.tab(3, text=self.i18n.t("tabs.image_tuning"))
        self.notebook.tab(4, text=self.i18n.t("tabs.candidate_gallery"))
        feedback_options = self._feedback_display_values()
        self.feedback_combo.config(values=feedback_options)
        if self.feedback_var.get() not in feedback_options:
            self.feedback_var.set(feedback_options[0])

        if not self.image_path:
            self.image_label.config(text=self.i18n.t("labels.no_image_selected"))

        current_notes = self.notes_text.get("1.0", tk.END).strip()
        examples = self.i18n.t("defaults.design_notes")
        if not current_notes or current_notes in self._all_default_notes():
            self.notes_text.delete("1.0", tk.END)
            self.notes_text.insert("1.0", examples)

    def _all_default_notes(self) -> set[str]:
        notes = set()
        for locale in self.locale_codes:
            previous = self.i18n.locale
            self.i18n.set_locale(locale)
            notes.add(self.i18n.t("defaults.design_notes"))
            self.i18n.set_locale(previous)
        return notes

    def _track(self, widget: tk.Widget, option: str, key: str) -> None:
        self.translatable_widgets.append((widget, option, key))

    def _write_json(self, map_data: MapData) -> None:
        self.json_text.delete("1.0", tk.END)
        self.json_text.insert("1.0", json.dumps(map_data.to_dict(), ensure_ascii=False, indent=2))

    def _write_report(self, text: str) -> None:
        self.report_text.delete("1.0", tk.END)
        self.report_text.insert("1.0", text)

    def _append_report(self, text: str) -> None:
        self.report_text.insert(tk.END, text)
        self.report_text.see(tk.END)

    def _template_object_names(self) -> list[str]:
        path = TEMPLATE_DIR / "aom_objects.txt"
        values: list[str] = []
        try:
            for line in path.read_text(encoding="utf-8").splitlines():
                if "=" in line and not line.strip().startswith("#"):
                    values.append(line.split("=", 1)[1].strip())
        except Exception:
            pass
        return values

    def _ensure_template_outputs(self) -> None:
        if not (OUTPUT_DIR / "generated_map.xs").exists() or not (OUTPUT_DIR / "safe_generated_map.xs").exists() or not (OUTPUT_DIR / "minimal_load_test.xs").exists():
            self.template_manager.write_outputs("safe")

    def _xs_path_for_install_mode(self, mode: str) -> Path:
        if mode == "minimal":
            return OUTPUT_DIR / "minimal_load_test.xs"
        if mode == "image":
            return OUTPUT_DIR / "generated_map.xs"
        return OUTPUT_DIR / "safe_generated_map.xs"

    def _format_registration_result(self, result: dict[str, object]) -> str:
        status = self.i18n.t("messages.registration_yes") if result.get("likely_visible") else self.i18n.t("messages.registration_no")
        lines = ["", self.i18n.t("labels.registration_result"), status, f"mod_root: {result.get('mod_root')}"]
        errors = result.get("errors") or []
        warnings = result.get("warnings") or []
        if errors:
            lines.append(self.i18n.t("labels.registration_errors"))
            lines.extend(f"- {item}" for item in errors)
        if warnings:
            lines.append(self.i18n.t("labels.registration_warnings"))
            lines.extend(f"- {item}" for item in warnings)
        lines.append("")
        return "\n".join(lines)

    def _prepare_manual_install_assets(self) -> tuple[Path, Path]:
        self._ensure_template_outputs()
        json_path = OUTPUT_DIR / "generated_map.json"
        if json_path.exists():
            try:
                self.image_stage_generator.write_outputs(MapData.from_dict(json.loads(json_path.read_text(encoding="utf-8"))))
            except Exception as exc:
                self._append_report(f"image stage generation skipped: {exc}\n")
        manual_root = self.install_support.create_manual_install_package(
            OUTPUT_DIR / "generated_map.xs",
            OUTPUT_DIR / "minimal_load_test.xs",
            developer_mode=self.developer_mode_var.get(),
        )
        game_root = self.aom_path
        if game_root is None:
            found, notes = self.aom_locator.locate()
            self._append_report("\n".join(notes) + "\n")
            game_root = found
        if game_root is None:
            game_root = Path("E:/ststst/steamapps/common/Age of Mythology")
        command_path = self.install_support.create_install_commands(Path(game_root), manual_root, OUTPUT_DIR / "generated_map.xs")
        return manual_root, command_path

    def _game_root_or_prompt(self) -> Path | None:
        target_root = self.aom_path
        if target_root is None:
            found, notes = self.aom_locator.locate()
            self._append_report("\n".join(notes) + "\n")
            target_root = found
        if target_root is None:
            selected = filedialog.askdirectory(title=self.i18n.t("dialogs.select_aom_folder"))
            if not selected:
                return None
            target_root = Path(selected)
        if target_root.name.lower() == "mods":
            return target_root.parent
        if (target_root / "mods").exists() or (target_root / "AoMX.exe").exists() or (target_root / "rm2").exists():
            return target_root
        if target_root.name == "AoM_MapForge" and target_root.parent.name.lower() == "mods":
            return target_root.parent.parent
        return target_root

    def _format_install_verification(self, verification: object) -> str:
        lines = [
            "",
            self.i18n.t("labels.install_verification"),
            f"output: {verification.output_xs}",
            f"installed: {verification.installed_xs}",
            f"output_sha256: {verification.output_sha256}",
            f"installed_sha256: {verification.installed_sha256}",
            f"same: {verification.same}",
            f"TEST_MINIMAL exists: {verification.test_minimal_exists}",
            f"randommaps generated_map: {verification.randommaps_has_generated}",
            f"randommaps TEST_MINIMAL: {verification.randommaps_has_test_minimal}",
            f"mod.xml: {verification.mod_xml_exists}",
            f"version2.8: {verification.version28_exists}",
            f"writeable: {verification.writeable}",
        ]
        if verification.errors:
            lines.append(self.i18n.t("labels.registration_errors"))
            lines.extend(f"- {item}" for item in verification.errors)
        if verification.recommendations:
            lines.append(self.i18n.t("labels.recommendations"))
            lines.extend(f"- {item}" for item in verification.recommendations)
        lines.append("")
        return "\n".join(lines)

    def _feedback_display_values(self) -> list[str]:
        raw = self.i18n.raw("load_results")
        if isinstance(raw, list) and raw:
            return [str(item) for item in raw]
        return LOAD_RESULTS

    def _feedback_canonical(self, display: str) -> str:
        values = self._feedback_display_values()
        if display in values:
            return LOAD_RESULTS[values.index(display)]
        return display


if __name__ == "__main__":
    app = MapForgeApp()
    app.mainloop()
