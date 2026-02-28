"""
╔══════════════════════════════════════════════╗
║   LINGUA QR  ✦  v4 — Fixed & Modern UI      ║
╚══════════════════════════════════════════════╝
pip install qrcode[pil] customtkinter Pillow
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox, colorchooser
from PIL import Image, ImageTk
import qrcode
import os, threading, math

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ── Color Palette ────────────────────────────────────────────
C = {
    "bg":       "#0b0914",
    "surface":  "#110f1e",
    "surface2": "#1a1630",
    "border":   "#1e1a2e",
    "border2":  "#2a2640",
    "pink":     "#ff6482",
    "purple":   "#a66cff",
    "cyan":     "#5ac8fa",
    "yellow":   "#feca57",
    "green":    "#55efc4",
    "red":      "#cc6677",
    "text":     "#ffffff",
    "muted":    "#555570",
    "dim":      "#333350",
}


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


class LinguaQR(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("✦  Lingua QR  —  Modern QR Generator")
        self.geometry("900x680")
        self.resizable(False, False)
        self.configure(fg_color=C["bg"])

        self.qr_pil    = None
        self.qr_photo  = None
        self.fg_hex    = "#000000"
        self.bg_hex    = "#ffffff"
        self.logo_path = None
        self._angle    = 0

        self._build()
        self._pulse()

    # ═══════════════════════════════════════════════════════
    #  BUILD
    # ═══════════════════════════════════════════════════════
    def _build(self):
        self._make_header()
        # Thin divider
        ctk.CTkFrame(self, height=1, fg_color=C["border"]).pack(
            fill="x", padx=22, pady=(10, 0)
        )
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=22, pady=14)
        self._make_left(body)
        self._make_right(body)

    # ── HEADER ──────────────────────────────────────────────
    def _make_header(self):
        h = ctk.CTkFrame(self, fg_color="transparent")
        h.pack(fill="x", padx=22, pady=(16, 0))

        # Icon badge
        badge = ctk.CTkFrame(h, fg_color=C["surface2"],
                             corner_radius=12, width=44, height=44)
        badge.pack(side="left")
        badge.pack_propagate(False)
        self._icon_lbl = ctk.CTkLabel(
            badge, text="✦",
            font=ctk.CTkFont("Helvetica", 20, "bold"),
            text_color=C["pink"],
        )
        self._icon_lbl.place(relx=.5, rely=.5, anchor="center")

        # Title
        tc = ctk.CTkFrame(h, fg_color="transparent")
        tc.pack(side="left", padx=(12, 0))
        ctk.CTkLabel(tc, text="Lingua QR",
                     font=ctk.CTkFont("Helvetica", 24, "bold"),
                     text_color=C["text"]).pack(anchor="w")
        ctk.CTkLabel(tc, text="Modern QR Code Generator",
                     font=ctk.CTkFont(size=11),
                     text_color=C["muted"]).pack(anchor="w")

        # Right pill
        ctk.CTkLabel(
            h, text="🇱🇰  Sinhala Ready",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=C["yellow"],
            fg_color=C["surface2"],
            corner_radius=20,
        ).pack(side="right", ipadx=12, ipady=5)

    # ── LEFT PANEL ──────────────────────────────────────────
    def _make_left(self, parent):
        left = ctk.CTkFrame(parent, fg_color=C["surface"],
                            corner_radius=18,
                            border_width=1, border_color=C["border"])
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))

        # Gradient accent bar at top using Canvas
        self._accent = ctk.CTkCanvas(
            left, height=3, highlightthickness=0,
            bg=C["surface"], bd=0,
        )
        self._accent.pack(fill="x")
        self._accent.bind("<Configure>",
                          lambda e: self._draw_accent(self._accent))

        p = ctk.CTkFrame(left, fg_color="transparent")
        p.pack(fill="both", expand=True, padx=18, pady=(10, 18))

        # ── Input ────────────────────────────────────────────
        self._lbl(p, "✏  Text or URL")
        self.txt = ctk.CTkTextbox(
            p, height=78, font=ctk.CTkFont(size=13),
            fg_color=C["bg"], border_color=C["border2"],
            border_width=1, text_color=C["text"], corner_radius=12,
        )
        self.txt.pack(fill="x", pady=(4, 14))
        self.txt.insert("1.0", "https://github.com/yourusername")

        # ── Style + EC row ───────────────────────────────────
        row2 = ctk.CTkFrame(p, fg_color="transparent")
        row2.pack(fill="x", pady=(0, 4))

        lc = ctk.CTkFrame(row2, fg_color="transparent")
        lc.pack(side="left", expand=True, fill="x", padx=(0, 8))
        self._lbl(lc, "◈  QR Style")
        self.style_var = ctk.StringVar(value="Rounded")
        self._drop(lc, self.style_var,
                   ["Rounded", "Square", "Vertical Bars", "Horizontal Bars"])

        rc = ctk.CTkFrame(row2, fg_color="transparent")
        rc.pack(side="left", expand=True, fill="x")
        self._lbl(rc, "🔐  Error Correction")
        self.ec_var = ctk.StringVar(value="High (H)")
        self._drop(rc, self.ec_var,
                   ["Low (L)", "Medium (M)", "Quartile (Q)", "High (H)"])

        # ── Size slider ──────────────────────────────────────
        self._lbl(p, "⟷  QR Size")
        sr = ctk.CTkFrame(p, fg_color="transparent")
        sr.pack(fill="x", pady=(4, 14))

        self.size_lbl = ctk.CTkLabel(
            sr, text="10",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=C["purple"], width=30,
        )
        self.size_lbl.pack(side="right")

        self.size_sl = ctk.CTkSlider(
            sr, from_=5, to=20, number_of_steps=15,
            command=lambda v: self.size_lbl.configure(text=str(int(v))),
            progress_color=C["purple"],
            button_color=C["purple"],
            button_hover_color=C["cyan"],
            fg_color=C["border2"],
        )
        self.size_sl.set(10)
        self.size_sl.pack(side="left", fill="x", expand=True, padx=(0, 8))

        # ── Colors ──────────────────────────────────────────
        self._lbl(p, "🎨  Colors")
        cr = ctk.CTkFrame(p, fg_color="transparent")
        cr.pack(fill="x", pady=(4, 12))

        self.fg_btn = ctk.CTkButton(
            cr, text="⬛  QR  #000000", command=self._pick_fg,
            fg_color=C["surface2"], hover_color=C["border2"],
            text_color=C["pink"], corner_radius=10, height=36,
            font=ctk.CTkFont(size=11),
        )
        self.fg_btn.pack(side="left", expand=True, fill="x", padx=(0, 8))

        self.bg_btn = ctk.CTkButton(
            cr, text="⬜  BG  #ffffff", command=self._pick_bg,
            fg_color=C["surface2"], hover_color=C["border2"],
            text_color=C["cyan"], corner_radius=10, height=36,
            font=ctk.CTkFont(size=11),
        )
        self.bg_btn.pack(side="left", expand=True, fill="x")

        # ── Logo ─────────────────────────────────────────────
        self._lbl(p, "🖼  Logo (optional)")
        lr = ctk.CTkFrame(p, fg_color="transparent")
        lr.pack(fill="x", pady=(4, 4))

        ctk.CTkButton(
            lr, text="＋  Add Logo", command=self._pick_logo,
            fg_color=C["surface2"], hover_color=C["border2"],
            text_color=C["cyan"], corner_radius=10, height=36,
            font=ctk.CTkFont(size=11),
        ).pack(side="left", expand=True, fill="x", padx=(0, 8))

        ctk.CTkButton(
            lr, text="✕  Remove", command=self._rm_logo,
            fg_color=C["surface2"], hover_color="#2a1020",
            text_color=C["red"], corner_radius=10, height=36,
            font=ctk.CTkFont(size=11),
        ).pack(side="left", expand=True, fill="x")

        self.logo_lbl = ctk.CTkLabel(
            p, text="No logo selected",
            font=ctk.CTkFont(size=10),
            text_color=C["dim"], anchor="w",
        )
        self.logo_lbl.pack(fill="x", pady=(3, 14))

        # ── GENERATE button ──────────────────────────────────
        self.gen_btn = ctk.CTkButton(
            p, text="⚡   GENERATE QR CODE",
            command=self._go,
            fg_color=C["purple"], hover_color="#7744cc",
            text_color="#ffffff", corner_radius=14, height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.gen_btn.pack(fill="x")

    # ── RIGHT PANEL ─────────────────────────────────────────
    def _make_right(self, parent):
        right = ctk.CTkFrame(parent, fg_color=C["surface"],
                             corner_radius=18,
                             border_width=1, border_color=C["border"],
                             width=300)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)

        p = ctk.CTkFrame(right, fg_color="transparent")
        p.pack(fill="both", expand=True, padx=18, pady=18)

        # ── Preview ──────────────────────────────────────────
        self._lbl(p, "👁  Preview")

        self.prev_box = ctk.CTkFrame(
            p, fg_color=C["bg"], corner_radius=16,
            border_width=2, border_color=C["border2"],
            width=258, height=258,
        )
        self.prev_box.pack(pady=(6, 10))
        self.prev_box.pack_propagate(False)

        self.prev_lbl = ctk.CTkLabel(
            self.prev_box,
            text="Click ⚡ GENERATE\nto see QR here",
            font=ctk.CTkFont(size=12), text_color=C["dim"],
        )
        self.prev_lbl.place(relx=.5, rely=.5, anchor="center")

        # ── Status pill ──────────────────────────────────────
        sp = ctk.CTkFrame(p, fg_color=C["surface2"], corner_radius=20)
        sp.pack(fill="x", pady=(0, 14))

        self.st_dot = ctk.CTkLabel(sp, text="●",
                                   font=ctk.CTkFont(size=10),
                                   text_color=C["muted"])
        self.st_dot.pack(side="left", padx=(10, 4), pady=7)

        self.st_lbl = ctk.CTkLabel(sp, text="Ready to generate",
                                   font=ctk.CTkFont(size=11),
                                   text_color=C["muted"])
        self.st_lbl.pack(side="left", pady=7)

        # ── Save PNG ─────────────────────────────────────────
        save_png_frame = ctk.CTkFrame(
            p, fg_color=C["surface2"], corner_radius=12,
            border_width=1, border_color=C["cyan"],
        )
        save_png_frame.pack(fill="x", pady=(0, 8))

        ctk.CTkButton(
            save_png_frame, text="💾  Save as PNG",
            command=self._save_png,
            fg_color="transparent", hover_color=C["surface2"],
            text_color=C["cyan"], corner_radius=12, height=42,
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(fill="x")

        # ── Save SVG ─────────────────────────────────────────
        save_svg_frame = ctk.CTkFrame(
            p, fg_color=C["surface2"], corner_radius=12,
            border_width=1, border_color=C["purple"],
        )
        save_svg_frame.pack(fill="x", pady=(0, 8))

        ctk.CTkButton(
            save_svg_frame, text="🖼  Save as SVG",
            command=self._save_svg,
            fg_color="transparent", hover_color=C["surface2"],
            text_color=C["purple"], corner_radius=12, height=42,
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(fill="x")

        # ── Divider ──────────────────────────────────────────
        ctk.CTkFrame(p, height=1, fg_color=C["border"]).pack(
            fill="x", pady=10
        )

        # ── Info panel ───────────────────────────────────────
        info = ctk.CTkFrame(p, fg_color=C["surface2"], corner_radius=12)
        info.pack(fill="x", pady=(0, 10))

        ip = ctk.CTkFrame(info, fg_color="transparent")
        ip.pack(fill="x", padx=12, pady=10)

        self.i_style = self._info_row(ip, "Style")
        self.i_ec    = self._info_row(ip, "Error Correction")
        self.i_size  = self._info_row(ip, "Box Size")

        # ── Reset ────────────────────────────────────────────
        ctk.CTkButton(
            p, text="🔄  Reset Everything",
            command=self._reset,
            fg_color=C["surface2"], hover_color="#2a1020",
            text_color=C["red"], corner_radius=10, height=36,
            font=ctk.CTkFont(size=12),
        ).pack(fill="x")

    # ═══════════════════════════════════════════════════════
    #  WIDGET HELPERS
    # ═══════════════════════════════════════════════════════
    def _lbl(self, p, text):
        ctk.CTkLabel(p, text=f"  {text}",
                     font=ctk.CTkFont(size=11, weight="bold"),
                     text_color=C["muted"], anchor="w"
                     ).pack(fill="x", pady=(0, 2))

    def _drop(self, p, var, vals):
        ctk.CTkOptionMenu(
            p, variable=var, values=vals,
            fg_color=C["surface2"], button_color=C["border2"],
            button_hover_color="#2a2050",
            text_color=C["text"], dropdown_fg_color="#1a1630",
            corner_radius=10, font=ctk.CTkFont(size=12),
        ).pack(fill="x", pady=(4, 14))

    def _info_row(self, parent, key):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=2)
        ctk.CTkLabel(row, text=key,
                     font=ctk.CTkFont(size=10),
                     text_color=C["muted"], anchor="w").pack(side="left")
        val = ctk.CTkLabel(row, text="—",
                           font=ctk.CTkFont(size=10, weight="bold"),
                           text_color=C["cyan"], anchor="e")
        val.pack(side="right")
        return val

    # ═══════════════════════════════════════════════════════
    #  GRADIENT ACCENT BAR
    # ═══════════════════════════════════════════════════════
    def _draw_accent(self, canvas):
        w = canvas.winfo_width()
        if w < 2:
            return
        canvas.delete("all")
        cols = [hex_to_rgb(C["pink"]),
                hex_to_rgb(C["purple"]),
                hex_to_rgb(C["cyan"])]
        for x in range(w):
            t  = x / w
            i  = min(int(t * (len(cols) - 1)), len(cols) - 2)
            lt = t * (len(cols) - 1) - i
            c1, c2 = cols[i], cols[i + 1]
            r = int(c1[0] + (c2[0] - c1[0]) * lt)
            g = int(c1[1] + (c2[1] - c1[1]) * lt)
            b = int(c1[2] + (c2[2] - c1[2]) * lt)
            canvas.create_line(x, 0, x, 3, fill=f"#{r:02x}{g:02x}{b:02x}")

    # ═══════════════════════════════════════════════════════
    #  PULSE ANIMATION (icon + preview border)
    # ═══════════════════════════════════════════════════════
    def _pulse(self):
        self._angle = (self._angle + 2) % 360
        t  = (math.sin(math.radians(self._angle)) + 1) / 2
        c1, c2 = hex_to_rgb(C["pink"]), hex_to_rgb(C["cyan"])
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        glow = f"#{r:02x}{g:02x}{b:02x}"

        try:
            self._icon_lbl.configure(text_color=glow)
            if self.qr_pil is None:
                self.prev_box.configure(border_color=glow)
        except Exception:
            pass

        self.after(30, self._pulse)

    # ═══════════════════════════════════════════════════════
    #  COLOR PICKERS
    # ═══════════════════════════════════════════════════════
    def _pick_fg(self):
        c = colorchooser.askcolor(title="QR Dot Color", color=self.fg_hex)
        if c[1]:
            self.fg_hex = c[1]
            self.fg_btn.configure(text=f"⬛  QR  {self.fg_hex.upper()}")

    def _pick_bg(self):
        c = colorchooser.askcolor(title="Background Color", color=self.bg_hex)
        if c[1]:
            self.bg_hex = c[1]
            self.bg_btn.configure(text=f"⬜  BG  {self.bg_hex.upper()}")

    # ═══════════════════════════════════════════════════════
    #  LOGO
    # ═══════════════════════════════════════════════════════
    def _pick_logo(self):
        p = filedialog.askopenfilename(
            title="Select Logo",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.webp *.bmp")]
        )
        if p:
            self.logo_path = p
            self.logo_lbl.configure(
                text=f"✓  {os.path.basename(p)}",
                text_color=C["green"],
            )

    def _rm_logo(self):
        self.logo_path = None
        self.logo_lbl.configure(text="No logo selected",
                                text_color=C["dim"])

    # ═══════════════════════════════════════════════════════
    #  GENERATE
    # ═══════════════════════════════════════════════════════
    def _go(self):
        text = self.txt.get("1.0", "end").strip()
        if not text:
            self._st("⚠  Please enter text or URL!", C["pink"])
            return

        self.gen_btn.configure(
            state="disabled",
            text="⏳  Generating…",
            fg_color=C["surface2"],
        )
        self._st("⏳  Building your QR…", C["yellow"])
        threading.Thread(target=self._do_gen, args=(text,), daemon=True).start()

    def _do_gen(self, text):
        try:
            ec_map = {
                "Low (L)":      qrcode.constants.ERROR_CORRECT_L,
                "Medium (M)":   qrcode.constants.ERROR_CORRECT_M,
                "Quartile (Q)": qrcode.constants.ERROR_CORRECT_Q,
                "High (H)":     qrcode.constants.ERROR_CORRECT_H,
            }
            ec    = ec_map.get(self.ec_var.get(), qrcode.constants.ERROR_CORRECT_H)
            box   = int(self.size_sl.get())
            style = self.style_var.get()
            fg    = hex_to_rgb(self.fg_hex)
            bg    = hex_to_rgb(self.bg_hex)

            qr = qrcode.QRCode(
                version=None, error_correction=ec,
                box_size=box, border=4,
            )
            qr.add_data(text)
            qr.make(fit=True)

            # Try styled, fallback to plain
            try:
                from qrcode.image.styledpil import StyledPilImage
                from qrcode.image.styles.moduledrawers import (
                    RoundedModuleDrawer, SquareModuleDrawer,
                    VerticalBarsDrawer, HorizontalBarsDrawer,
                )
                from qrcode.image.styles.colormasks import SolidFillColorMask

                dm = {
                    "Rounded":         RoundedModuleDrawer(),
                    "Square":          SquareModuleDrawer(),
                    "Vertical Bars":   VerticalBarsDrawer(),
                    "Horizontal Bars": HorizontalBarsDrawer(),
                }
                img = qr.make_image(
                    image_factory=StyledPilImage,
                    module_drawer=dm.get(style, RoundedModuleDrawer()),
                    color_mask=SolidFillColorMask(
                        front_color=fg, back_color=bg
                    ),
                ).convert("RGBA")

            except Exception:
                img = qr.make_image(
                    fill_color=fg, back_color=bg
                ).convert("RGBA")

            # Embed logo
            if self.logo_path:
                try:
                    logo = Image.open(self.logo_path).convert("RGBA")
                    qw, qh = img.size
                    sz  = qw // 4
                    logo = logo.resize((sz, sz), Image.LANCZOS)
                    pad = 14
                    wbg = Image.new("RGBA",
                                    (sz + pad, sz + pad),
                                    (255, 255, 255, 255))
                    bx = (qw - wbg.width)  // 2
                    by = (qh - wbg.height) // 2
                    img.paste(wbg,  (bx, by), wbg)
                    img.paste(logo, ((qw - sz) // 2, (qh - sz) // 2), logo)
                except Exception as le:
                    print(f"[Logo] {le}")

            self.qr_pil = img

            thumb = img.copy().convert("RGBA")
            thumb.thumbnail((244, 244), Image.LANCZOS)
            self.qr_photo = ImageTk.PhotoImage(thumb)

            # Update UI on main thread
            s = style
            e = self.ec_var.get()
            bx_val = f"{box}px"
            self.after(0, lambda: self._on_done(s, e, bx_val))
            self._st("✦  QR Generated!", C["green"])

        except Exception as ex:
            self._st(f"✕  Error: {ex}", C["pink"])
            print(f"[GEN ERROR] {ex}")

        finally:
            self.after(0, lambda: self.gen_btn.configure(
                state="normal",
                text="⚡   GENERATE QR CODE",
                fg_color=C["purple"],
            ))

    def _on_done(self, style, ec, size):
        # Show QR in preview
        self.prev_lbl.configure(image=self.qr_photo, text="")
        self.prev_lbl.image = self.qr_photo

        # Flash green border
        self.prev_box.configure(border_color=C["green"])
        self.after(1500, lambda: self.prev_box.configure(
            border_color=C["border2"]
        ))

        # Update info labels
        self.i_style.configure(text=style)
        self.i_ec.configure(text=ec)
        self.i_size.configure(text=size)

    # ═══════════════════════════════════════════════════════
    #  SAVE
    # ═══════════════════════════════════════════════════════
    def _save_png(self):
        if self.qr_pil is None:
            self._flash_gen()
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png")],
            initialfile="lingua_qr.png",
        )
        if path:
            self.qr_pil.convert("RGB").save(path, "PNG", dpi=(300, 300))
            self._st("💾  PNG Saved!", C["green"])
            messagebox.showinfo("Saved ✓", f"PNG saved:\n{path}")

    def _save_svg(self):
        text = self.txt.get("1.0", "end").strip()
        if not text:
            self._st("⚠  Enter text first!", C["pink"])
            return
        try:
            import qrcode.image.svg as qsvg
            ec_map = {
                "Low (L)":      qrcode.constants.ERROR_CORRECT_L,
                "Medium (M)":   qrcode.constants.ERROR_CORRECT_M,
                "Quartile (Q)": qrcode.constants.ERROR_CORRECT_Q,
                "High (H)":     qrcode.constants.ERROR_CORRECT_H,
            }
            qr = qrcode.QRCode(
                error_correction=ec_map.get(
                    self.ec_var.get(), qrcode.constants.ERROR_CORRECT_H
                )
            )
            qr.add_data(text)
            qr.make(fit=True)
            svg = qr.make_image(image_factory=qsvg.SvgFillImage)
            path = filedialog.asksaveasfilename(
                defaultextension=".svg",
                filetypes=[("SVG", "*.svg")],
                initialfile="lingua_qr.svg",
            )
            if path:
                svg.save(path)
                self._st("🖼  SVG Saved!", C["green"])
                messagebox.showinfo("Saved ✓", f"SVG saved:\n{path}")
        except Exception as e:
            messagebox.showerror("SVG Error", str(e))

    # ═══════════════════════════════════════════════════════
    #  RESET
    # ═══════════════════════════════════════════════════════
    def _reset(self):
        self.txt.delete("1.0", "end")
        self.txt.insert("1.0", "https://github.com/yourusername")
        self.style_var.set("Rounded")
        self.ec_var.set("High (H)")
        self.size_sl.set(10)
        self.size_lbl.configure(text="10")
        self.fg_hex = "#000000"
        self.bg_hex = "#ffffff"
        self.fg_btn.configure(text="⬛  QR  #000000")
        self.bg_btn.configure(text="⬜  BG  #FFFFFF")
        self._rm_logo()
        self.qr_pil = None
        self.qr_photo = None
        self.prev_lbl.configure(image="",
                                text="Click ⚡ GENERATE\nto see QR here")
        self.prev_box.configure(border_color=C["border2"])
        self.i_style.configure(text="—")
        self.i_ec.configure(text="—")
        self.i_size.configure(text="—")
        self._st("Ready to generate", C["muted"])

    # ═══════════════════════════════════════════════════════
    #  STATUS
    # ═══════════════════════════════════════════════════════
    def _st(self, msg, color=None):
        color = color or C["muted"]
        self.after(0, lambda: (
            self.st_lbl.configure(text=msg, text_color=color),
            self.st_dot.configure(text_color=color),
        ))

    def _flash_gen(self):
        self._st("⚠  Generate QR first!", C["pink"])
        self.gen_btn.configure(fg_color=C["pink"])
        self.after(1200, lambda: self.gen_btn.configure(fg_color=C["purple"]))


# ── Run ──────────────────────────────────────────────────────
if __name__ == "__main__":
    app = LinguaQR()
    app.mainloop()