
// SPDX-License-Identifier: MIT
// Appended to the exact host's test module in a disposable checkout only.
#[test]
fn paper_ink_install_switch_render_and_remove() {
    use crate::theme::Mode;
    const PLUGIN_ID: &str = "notepadcp-paper-ink";
    const THEME_ID: &str = "paper-ink";
    let manifest = PathBuf::from(std::env::var_os("NCP_THEME_CHECK_MANIFEST").unwrap());
    let sample = fs::read_to_string(std::env::var_os("NCP_THEME_CHECK_SAMPLE").unwrap()).unwrap();
    let mut s = Desktop::new(1000., 660.);
    s.app.pick(Picker::Plugin);
    let (id, _) = s.frame().file_dialog.unwrap();
    s.ctx.input.file_dialog = Some((id, vec![manifest.clone()]));
    s.settle();
    assert_eq!(s.app.modal, Modal::ReviewPlugin);
    let review = s.app.plugin_review.as_ref().unwrap().info();
    assert_eq!(review.id, PLUGIN_ID);
    assert_eq!(review.permissions.iter().collect::<Vec<_>>(), vec!["themes"]);
    assert!(!review.executes_wasm);
    assert!(!review.needs_approval);
    assert!(s.app.plugins.theme(THEME_ID).is_none());
    let (button, _) = s.ctx.accessibility().nodes.into_iter()
        .find(|(_, item)| item.label() == Some("允许并安装")).unwrap();
    assert!(s.ctx.accessibility_action(cpui::accesskit::ActionRequest {
        action: cpui::accesskit::Action::Click,
        target_tree: cpui::accesskit::TreeId::ROOT,
        target_node: button,
        data: None,
    }));
    s.settle();
    assert_eq!(s.app.modal, Modal::Plugins);
    s.key(Key::Escape);
    s.settle();
    let theme = s.app.plugins.theme(THEME_ID).unwrap();
    assert!(!theme.palette(false).is_dark());
    assert!(theme.palette(true).is_dark());
    assert_eq!(
        fs::read(s.app.dir.join("plugins/plugin-notepadcp-paper-ink.json")).unwrap(),
        fs::read(&manifest).unwrap(),
    );
    assert!(s.app.inspect_plugin(&manifest).is_err(), "duplicate ID must be rejected");
    s.app.select_family(THEME_ID, false);
    s.app.select_family(THEME_ID, true);
    s.app.select_mode(Mode::System);
    s.open("palette-sample.rs", &sample);
    let selected = sample.find("42").unwrap();
    s.app.doc_mut().set_selection(selected, selected + 2).unwrap();
    for (dark, paper, gutter) in [(false, 0xf7f2e6, 0xece4d5), (true, 0x191e29, 0x151922)] {
        s.ctx.set_system_dark(dark);
        s.settle();
        assert_eq!(s.app.dark_now, dark);
        assert_eq!(s.app.current_family(dark).id, THEME_ID);
        assert_eq!(s.app.current_palette().background, paper);
        assert_eq!(s.app.current_palette().gutter_background, gutter);
        let output = s.surface.snapshot();
        assert!(output.pixels.iter().filter(|&&p| p & 0xffffff == paper).count() > 20_000);
        assert!(output.pixels.iter().filter(|&&p| p & 0xffffff == gutter).count() > 1_000);
        s.snapshot(if dark { "paper-ink-dark" } else { "paper-ink-light" });
    }
    assert!(s.app.save_settings());
    let mut reopened = Editor::open(s.app.dir.clone(), true, vec![]);
    assert_eq!(reopened.theme_choices().id(false), THEME_ID);
    assert_eq!(reopened.theme_choices().id(true), THEME_ID);
    assert!(reopened.plugins.theme(THEME_ID).is_some());
    reopened.remove_plugin(PLUGIN_ID).unwrap();
    assert!(reopened.plugins.theme(THEME_ID).is_none());
    assert_ne!(reopened.current_family(false).id, THEME_ID);
    assert_eq!(s.app.doc().text(), sample);
}
