//! algoritmz-window: a native window for the sorting chapter (eframe / egui).
//! Build with `cargo run --release --features gui --bin algoritmz-window`.
use algoritmz::frames::{record, Frame, SORTS};
use eframe::egui::{
    self, Align2, Color32, CornerRadius, FontFamily, FontId, Pos2, Rect, RichText, Sense, Stroke, StrokeKind, Vec2,
};
use serde_json::json;

const BG: Color32 = Color32::from_rgb(0x0F, 0x0F, 0x12);
const SURFACE: Color32 = Color32::from_rgb(0x15, 0x15, 0x19);
const SURFACE2: Color32 = Color32::from_rgb(0x1B, 0x1B, 0x21);
const RAISED: Color32 = Color32::from_rgb(0x23, 0x23, 0x2B);
const LINE: Color32 = Color32::from_rgb(0x2A, 0x2A, 0x33);
const TEXT: Color32 = Color32::from_rgb(0xF1, 0xEC, 0xE6);
const MUTED: Color32 = Color32::from_rgb(0x9A, 0x95, 0x8F);
const FAINT: Color32 = Color32::from_rgb(0x5F, 0x5B, 0x57);
const ACCENT: Color32 = Color32::from_rgb(0xFF, 0x7A, 0x59);
const CMP: Color32 = Color32::from_rgb(0xF7, 0xC5, 0x48);
const SWAP: Color32 = Color32::from_rgb(0xF2, 0x5F, 0x6B);
const DONE: Color32 = Color32::from_rgb(0x7B, 0xD8, 0x8F);

const ORDERS: [&str; 5] = ["random", "sorted", "reversed", "nearly", "few"];
const SPEEDS: [f32; 7] = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0];

fn t(lang: &str, key: &str) -> &'static str {
    let tr = lang == "tr";
    match key {
        "bubble" => if tr { "Kabarcık sıralama" } else { "Bubble sort" },
        "selection" => if tr { "Seçmeli sıralama" } else { "Selection sort" },
        "insertion" => if tr { "Eklemeli sıralama" } else { "Insertion sort" },
        "shell" => if tr { "Shell sıralama" } else { "Shell sort" },
        "merge" => if tr { "Birleştirmeli sıralama" } else { "Merge sort" },
        "quick" => if tr { "Hızlı sıralama" } else { "Quick sort" },
        "heap" => if tr { "Yığın sıralama" } else { "Heap sort" },
        "radix" => if tr { "Taban sıralama" } else { "Radix sort" },
        "bubble_sub" => if tr { "Komşular yer değiştirir" } else { "Neighbours swap" },
        "selection_sub" => if tr { "En küçüğü bul, başa koy" } else { "Find the smallest, put it first" },
        "insertion_sub" => if tr { "Kartları elde dizmek gibi" } else { "Like sorting cards in hand" },
        "shell_sub" => if tr { "Uzak komşularla eklemeli" } else { "Insertion with far neighbours" },
        "merge_sub" => if tr { "Böl, sırala, birleştir" } else { "Split, sort, merge" },
        "quick_sub" => if tr { "Pivot ile ikiye ayır" } else { "Split around a pivot" },
        "heap_sub" => if tr { "Ağaçtan en büyüğü çek" } else { "Pull the largest from a tree" },
        "radix_sub" => if tr { "Basamak basamak kovalar" } else { "Buckets digit by digit" },
        "start" => if tr { "Karışık bir dizi" } else { "A shuffled array" },
        "compare" => if tr { "Karşılaştırma" } else { "Comparing" },
        "swap" => if tr { "Yer değiştirme" } else { "Swapping" },
        "shift" => if tr { "Sağa kaydırma" } else { "Shifting right" },
        "write" => if tr { "Yazma" } else { "Writing" },
        "merged" => if tr { "Parça birleşti" } else { "Part merged" },
        "pivot" => if tr { "Pivot seçildi" } else { "Pivot chosen" },
        "place" => if tr { "Pivot yerine oturdu" } else { "Pivot in place" },
        "extract" => if tr { "En büyük sona alındı" } else { "Largest moved to the end" },
        "put" => if tr { "Kovaya kondu" } else { "Into a bucket" },
        "collect" => if tr { "Kovalar toplandı" } else { "Buckets collected" },
        "done" => if tr { "Sıralandı" } else { "Sorted" },
        "chapter" => if tr { "SIRALAMA" } else { "SORTING" },
        "settings" => if tr { "AYARLAR" } else { "SETTINGS" },
        "size" => if tr { "Eleman sayısı" } else { "Elements" },
        "order" => if tr { "Başlangıç düzeni" } else { "Starting order" },
        "seed" => if tr { "Tohum" } else { "Seed" },
        "pivot_mid" => if tr { "Ortadaki pivot" } else { "Middle pivot" },
        "random" => if tr { "Rastgele" } else { "Random" },
        "sorted" => if tr { "Sıralı" } else { "Sorted" },
        "reversed" => if tr { "Ters sıralı" } else { "Reversed" },
        "nearly" => if tr { "Neredeyse sıralı" } else { "Nearly sorted" },
        "few" => if tr { "Az farklı değer" } else { "Few unique" },
        "cmp" => if tr { "KARŞILAŞTIRMA" } else { "COMPARISONS" },
        "swp" => if tr { "YAZMA" } else { "WRITES" },
        "step" => if tr { "Adım" } else { "Step" },
        "speed" => if tr { "Hız" } else { "Speed" },
        "tagline" => if tr { "Algoritmalar, adım adım" } else { "Algorithms, step by step" },
        "more" => if tr { "Bütün dersler için: pip install algoritmz" } else { "All lessons: pip install algoritmz" },
        _ => "",
    }
}

struct App {
    lang: String,
    topic: &'static str,
    size: i64,
    order: usize,
    seed: i64,
    middle: bool,
    frames: Vec<Frame>,
    i: usize,
    playing: bool,
    speed_i: usize,
    acc: f32,
}

impl App {
    fn new() -> Self {
        let lang = std::env::var("LANG").map(|l| if l.starts_with("tr") { "tr" } else { "en" }).unwrap_or("en");
        let mut app = App {
            lang: lang.to_string(),
            topic: "bubble",
            size: 10,
            order: 0,
            seed: 7,
            middle: false,
            frames: Vec::new(),
            i: 0,
            playing: false,
            speed_i: 2,
            acc: 0.0,
        };
        app.rebuild();
        app
    }

    fn rebuild(&mut self) {
        let params = json!({"size": self.size, "order": ORDERS[self.order], "seed": self.seed,
                            "pivot": if self.middle { "middle" } else { "last" }});
        self.frames = record(self.topic, &params).unwrap_or_default();
        self.i = 0;
        self.acc = 0.0;
    }

    fn sidebar(&mut self, ui: &mut egui::Ui) {
        let lang = self.lang.clone();
        ui.add_space(14.0);
        ui.horizontal(|ui| {
            ui.label(RichText::new("algoritmz").size(22.0).strong().color(TEXT));
        });
        ui.label(RichText::new(t(&lang, "tagline")).size(11.0).color(MUTED));
        ui.add_space(16.0);
        ui.label(RichText::new(t(&lang, "chapter")).size(10.5).strong().color(FAINT));
        ui.add_space(6.0);
        for key in SORTS {
            let on = key == self.topic;
            let (rect, resp) = ui.allocate_exact_size(Vec2::new(ui.available_width(), 46.0), Sense::click());
            let fill = if on { RAISED } else if resp.hovered() { SURFACE2 } else { SURFACE };
            ui.painter().rect(rect, CornerRadius::same(10), fill,
                              Stroke::new(1.2_f32, if on { ACCENT } else { Color32::TRANSPARENT }), StrokeKind::Inside);
            ui.painter().text(rect.left_top() + Vec2::new(14.0, 8.0), Align2::LEFT_TOP, t(&lang, key),
                              FontId::proportional(13.5), TEXT);
            let sub = format!("{key}_sub");
            ui.painter().text(rect.left_top() + Vec2::new(14.0, 27.0), Align2::LEFT_TOP, t(&lang, &sub),
                              FontId::proportional(11.0), MUTED);
            if resp.clicked() && !on {
                self.topic = key;
                self.rebuild();
            }
            ui.add_space(4.0);
        }
        ui.add_space(14.0);
        ui.label(RichText::new(t(&lang, "settings")).size(10.5).strong().color(FAINT));
        ui.add_space(6.0);
        let mut changed = false;
        ui.label(RichText::new(t(&lang, "size")).color(MUTED));
        changed |= ui.add(egui::Slider::new(&mut self.size, 4..=20)).changed();
        ui.label(RichText::new(t(&lang, "order")).color(MUTED));
        egui::ComboBox::from_id_salt("order").selected_text(t(&lang, ORDERS[self.order])).show_ui(ui, |ui| {
            for (k, o) in ORDERS.iter().enumerate() {
                changed |= ui.selectable_value(&mut self.order, k, t(&lang, o)).changed();
            }
        });
        ui.label(RichText::new(t(&lang, "seed")).color(MUTED));
        changed |= ui.add(egui::DragValue::new(&mut self.seed).range(0..=9999)).changed();
        if self.topic == "quick" {
            changed |= ui.checkbox(&mut self.middle, t(&lang, "pivot_mid")).changed();
        }
        if changed {
            self.rebuild();
        }
        ui.with_layout(egui::Layout::bottom_up(egui::Align::Min), |ui| {
            ui.add_space(10.0);
            ui.label(RichText::new(t(&lang, "more")).size(10.5).color(FAINT));
            ui.horizontal(|ui| {
                for l in ["tr", "en"] {
                    if ui.selectable_label(self.lang == l, l.to_uppercase()).clicked() {
                        self.lang = l.to_string();
                    }
                }
            });
        });
    }

    fn stat(ui: &mut egui::Ui, rect: Rect, label: &str, value: String, colour: Color32) {
        let p = ui.painter();
        p.rect(rect, CornerRadius::same(10), SURFACE, Stroke::new(1.0_f32, LINE), StrokeKind::Inside);
        p.rect_filled(Rect::from_min_size(rect.min + Vec2::new(12.0, 14.0), Vec2::new(3.0, rect.height() - 28.0)),
                      CornerRadius::same(2), colour);
        p.text(rect.min + Vec2::new(24.0, 12.0), Align2::LEFT_TOP, label, FontId::proportional(10.0), MUTED);
        p.text(rect.min + Vec2::new(24.0, 28.0), Align2::LEFT_TOP, value, FontId::proportional(22.0), TEXT);
    }

    fn stage(&mut self, ui: &mut egui::Ui) {
        let lang = self.lang.clone();
        let Some(f) = self.frames.get(self.i).cloned() else { return };
        let full = ui.available_rect_before_wrap();
        let painter = ui.painter_at(full);
        painter.text(full.min + Vec2::new(28.0, 20.0), Align2::LEFT_TOP, t(&lang, f.phase),
                     FontId::proportional(24.0), TEXT);
        painter.text(full.min + Vec2::new(28.0, 54.0), Align2::LEFT_TOP, t(&lang, self.topic),
                     FontId::proportional(12.0), MUTED);
        let sw = 170.0;
        let top = full.min.y + 18.0;
        Self::stat(ui, Rect::from_min_size(Pos2::new(full.max.x - 2.0 * sw - 38.0, top), Vec2::new(sw, 62.0)),
                   t(&lang, "cmp"), f.ncmp.to_string(), CMP);
        Self::stat(ui, Rect::from_min_size(Pos2::new(full.max.x - sw - 28.0, top), Vec2::new(sw, 62.0)),
                   t(&lang, "swp"), f.nswp.to_string(), SWAP);
        let area = Rect::from_min_max(Pos2::new(full.min.x + 28.0, full.min.y + 110.0),
                                      Pos2::new(full.max.x - 28.0, full.max.y - 40.0));
        let n = f.a.len().max(1) as f32;
        let w = area.width() / n;
        let max = *f.a.iter().max().unwrap_or(&1) as f32;
        for (k, &v) in f.a.iter().enumerate() {
            let h = (area.height() * v as f32 / max).max(4.0);
            let r = Rect::from_min_max(Pos2::new(area.min.x + k as f32 * w + 4.0, area.max.y - h),
                                       Pos2::new(area.min.x + (k as f32 + 1.0) * w - 4.0, area.max.y));
            let colour = if f.swap.contains(&k) {
                SWAP
            } else if f.cmp.contains(&k) {
                CMP
            } else if f.sorted.contains(&k) {
                DONE
            } else {
                RAISED
            };
            if colour == SWAP || colour == CMP {
                painter.rect_filled(r.expand(5.0), CornerRadius::same(10), colour.gamma_multiply(0.18));
            }
            painter.rect_filled(r, CornerRadius::same(7), colour);
            let ink = if colour == RAISED { TEXT } else { BG };
            if w > 22.0 {
                painter.text(Pos2::new(r.center().x, r.min.y + 8.0), Align2::CENTER_TOP, v.to_string(),
                             FontId::new(12.0, FontFamily::Monospace), ink);
            }
            painter.text(Pos2::new(r.center().x, area.max.y + 8.0), Align2::CENTER_TOP, k.to_string(),
                         FontId::new(10.0, FontFamily::Monospace), FAINT);
        }
    }

    fn controls(&mut self, ui: &mut egui::Ui) {
        let lang = self.lang.clone();
        let last = self.frames.len().saturating_sub(1);
        ui.add_space(8.0);
        let mut i = self.i;
        ui.spacing_mut().slider_width = ui.available_width() - 40.0;
        if ui.add(egui::Slider::new(&mut i, 0..=last).show_value(false)).changed() {
            self.i = i;
            self.playing = false;
        }
        ui.add_space(6.0);
        ui.horizontal(|ui| {
            let big = |s: &str| RichText::new(s).size(16.0);
            if ui.button(big("⏮")).clicked() {
                self.i = 0;
            }
            if ui.button(big("◀")).clicked() {
                self.i = self.i.saturating_sub(1);
                self.playing = false;
            }
            let play = egui::Button::new(RichText::new(if self.playing { "⏸" } else { "▶" }).size(18.0).color(BG))
                .fill(ACCENT)
                .min_size(Vec2::new(54.0, 34.0))
                .corner_radius(CornerRadius::same(17));
            if ui.add(play).clicked() {
                if self.i >= last {
                    self.i = 0;
                }
                self.playing = !self.playing;
            }
            if ui.button(big("▶")).clicked() {
                self.i = (self.i + 1).min(last);
                self.playing = false;
            }
            if ui.button(big("⏭")).clicked() {
                self.i = last;
            }
            ui.add_space(18.0);
            ui.label(RichText::new(format!("{} {} / {}", t(&lang, "step"), self.i + 1, last + 1)).color(MUTED).monospace());
            ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                if ui.button("+").clicked() {
                    self.speed_i = (self.speed_i + 1).min(SPEEDS.len() - 1);
                }
                ui.label(RichText::new(format!("{}×", SPEEDS[self.speed_i])).monospace());
                if ui.button("−").clicked() {
                    self.speed_i = self.speed_i.saturating_sub(1);
                }
                ui.label(RichText::new(t(&lang, "speed")).color(MUTED));
            });
        });
    }
}

impl eframe::App for App {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
        if self.playing {
            self.acc += ctx.input(|i| i.stable_dt) * 2.5 * SPEEDS[self.speed_i];
            while self.acc >= 1.0 {
                self.acc -= 1.0;
                if self.i + 1 < self.frames.len() {
                    self.i += 1;
                } else {
                    self.playing = false;
                }
            }
            ctx.request_repaint();
        }
        ctx.input(|inp| {
            if inp.key_pressed(egui::Key::Space) {
                self.playing = !self.playing;
            }
            if inp.key_pressed(egui::Key::ArrowRight) {
                self.i = (self.i + 1).min(self.frames.len().saturating_sub(1));
            }
            if inp.key_pressed(egui::Key::ArrowLeft) {
                self.i = self.i.saturating_sub(1);
            }
        });
        let panel = egui::Frame::new().fill(SURFACE).inner_margin(egui::Margin::symmetric(16, 0));
        egui::SidePanel::left("side").exact_width(260.0).resizable(false).frame(panel).show(ctx, |ui| self.sidebar(ui));
        let bottom = egui::Frame::new().fill(BG).inner_margin(egui::Margin::symmetric(28, 10));
        egui::TopBottomPanel::bottom("controls").frame(bottom).show(ctx, |ui| self.controls(ui));
        egui::CentralPanel::default().frame(egui::Frame::new().fill(BG)).show(ctx, |ui| self.stage(ui));
    }
}

fn main() -> eframe::Result {
    let options = eframe::NativeOptions {
        viewport: egui::ViewportBuilder::default()
            .with_inner_size([1280.0, 780.0])
            .with_min_inner_size([900.0, 560.0])
            .with_title(format!("algoritmz {}", algoritmz::VERSION)),
        ..Default::default()
    };
    eframe::run_native(
        "algoritmz",
        options,
        Box::new(|cc| {
            let mut style = (*cc.egui_ctx.style()).clone();
            style.visuals = egui::Visuals::dark();
            style.visuals.panel_fill = BG;
            style.visuals.window_fill = SURFACE;
            style.visuals.widgets.inactive.bg_fill = SURFACE2;
            style.visuals.widgets.inactive.weak_bg_fill = SURFACE2;
            style.visuals.widgets.hovered.weak_bg_fill = RAISED;
            style.visuals.selection.bg_fill = ACCENT;
            style.visuals.override_text_color = Some(TEXT);
            cc.egui_ctx.set_style(style);
            Ok(Box::new(App::new()))
        }),
    )
}
