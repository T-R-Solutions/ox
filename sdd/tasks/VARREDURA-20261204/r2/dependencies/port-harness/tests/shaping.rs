#![forbid(unsafe_code)]
fn outline_segments(group: &usvg::Group) -> usize {
    group.children().iter().map(|node| match node {
        usvg::Node::Path(path) => path.data().segments().count(),
        usvg::Node::Group(g) => outline_segments(g),
        usvg::Node::Text(t) => outline_segments(t.flattened()),
        usvg::Node::Image(_) => 0,
    }).sum()
}
#[test]
fn text_feature_shapes_real_font_with_kerning_and_small_caps() {
    let bytes=std::fs::read(std::env::var_os("OX_TEXT_TEST_FONT").expect("explicit font fixture")).unwrap();
    let mut options=usvg::Options::default();
    options.fontdb_mut().load_font_data(bytes);
    options.font_family="IBM Plex Sans".to_string();
    for text in ["office AV café", "Cafe\u{0301} AV"] {
        for smallcaps in ["normal","small-caps"] {
            for kerning in ["auto","0"] {
                let xml=format!(r#"<svg xmlns="http://www.w3.org/2000/svg" width="320" height="60"><text x="2" y="40" font-family="IBM Plex Sans" font-size="30" font-variant="{smallcaps}" kerning="{kerning}">{text}</text></svg>"#);
                let tree=usvg::Tree::from_str(&xml,&options).unwrap();
                assert!(tree.has_text_nodes());
                assert!(outline_segments(tree.root())>=20,"{smallcaps} {kerning} {text}");
            }
        }
    }
}
