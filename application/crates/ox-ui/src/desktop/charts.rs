//! Shares for measured project facts. The start inspector draws them as a
//! canvas stacked bar (`kit::stacked`) and lists every slice with label and
//! percentage, so color is never the only carrier.
use super::project_facts::{Language, ProjectFacts};
use crate::tokens::Palette;
use iced::Color;

/// Distinct slices shown before the remainder is grouped as "Outras".
pub(super) const MAX_SLICES: usize = 5;

#[derive(Debug, Clone, PartialEq)]
pub(super) struct Slice {
    pub(super) label: &'static str,
    pub(super) language: Option<Language>,
    pub(super) value: u64,
    pub(super) color: Color,
}

/// Ordered series roles from the active palette; the remainder is muted.
const fn series(p: &Palette) -> [Color; MAX_SLICES] {
    [
        p.series_primary,
        p.domain_execution_fg,
        p.warning_mid,
        p.domain_architecture_fg,
        p.domain_impact_fg,
    ]
}

pub(super) fn slices(facts: &ProjectFacts, p: &Palette) -> Vec<Slice> {
    let colors = series(p);
    let mut slices: Vec<Slice> = facts
        .languages
        .iter()
        .take(MAX_SLICES)
        .zip(colors)
        .map(|(share, color)| Slice {
            label: share.language.label(),
            language: Some(share.language),
            value: share.bytes,
            color,
        })
        .collect();
    let rest: u64 = facts
        .languages
        .iter()
        .skip(MAX_SLICES)
        .map(|share| share.bytes)
        .sum();
    if rest > 0 {
        slices.push(Slice {
            label: "Outras",
            language: None,
            value: rest,
            color: p.text_muted,
        });
    }
    slices
}

/// Whole-percent label; nonzero shares below one percent read "<1%".
pub(super) fn percent(value: u64, total: u64) -> String {
    if total == 0 {
        return "—".into();
    }
    let tenths = u128::from(value) * 1000 / u128::from(total);
    if value > 0 && tenths < 10 {
        "<1%".into()
    } else {
        format!("{}%", (tenths + 5) / 10)
    }
}

/// Integer portions summing to roughly 1000; every nonzero slice keeps at
/// least one portion so it stays visible.
pub(super) fn portions(slices: &[Slice]) -> Vec<u16> {
    let total: u64 = slices.iter().map(|slice| slice.value).sum();
    slices
        .iter()
        .map(|slice| {
            if total == 0 {
                return 1;
            }
            let portion = u128::from(slice.value) * 1000 / u128::from(total);
            u16::try_from(portion.max(1)).unwrap_or(1000)
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::desktop::project_facts::LanguageShare;

    fn facts(values: &[(Language, u64)]) -> ProjectFacts {
        ProjectFacts {
            languages: values
                .iter()
                .map(|(language, bytes)| LanguageShare {
                    language: *language,
                    bytes: *bytes,
                    files: 1,
                })
                .collect(),
            branch: crate::desktop::project_facts::Branch::Absent,
            files: 1,
            limited: false,
            unreadable: false,
        }
    }

    #[test]
    fn slices_keep_order_and_group_the_remainder() {
        let p = crate::tokens::LIGHT;
        let all = facts(&[
            (Language::Rust, 600),
            (Language::Python, 200),
            (Language::Markdown, 100),
            (Language::Toml, 50),
            (Language::Json, 30),
            (Language::Yaml, 15),
            (Language::Shell, 5),
        ]);
        let slices = slices(&all, &p);
        assert_eq!(slices.len(), MAX_SLICES + 1);
        assert_eq!(slices[0].label, "Rust");
        assert_eq!(slices[MAX_SLICES].label, "Outras");
        assert_eq!(slices[MAX_SLICES].value, 20);
        assert_eq!(slices.iter().map(|s| s.value).sum::<u64>(), 1000);
        assert_eq!(slices[0].color, p.series_primary);
        assert_eq!(portions(&slices), vec![600, 200, 100, 50, 30, 20]);
    }

    #[test]
    fn percentages_round_and_never_hide_small_shares() {
        assert_eq!(percent(1, 1000), "<1%");
        assert_eq!(percent(0, 1000), "0%");
        assert_eq!(percent(5, 1000), "<1%");
        assert_eq!(percent(10, 1000), "1%");
        assert_eq!(percent(625, 1000), "63%");
        assert_eq!(percent(1, 0), "—");
        let tiny = slices(
            &facts(&[(Language::Rust, 1_000_000), (Language::Css, 1)]),
            &crate::tokens::DARK,
        );
        assert_eq!(portions(&tiny), vec![999, 1]);
    }
}
