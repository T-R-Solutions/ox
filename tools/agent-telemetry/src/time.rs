//! Carimbos RFC 3339 convertidos para milissegundos UTC, sem dependências.

/// Milissegundos desde 1970-01-01T00:00:00Z de um carimbo RFC 3339 com fuso explícito.
/// Frações abaixo do milissegundo são truncadas. Segundo intercalar (60) é recusado.
pub fn parse_rfc3339(text: &str) -> Option<i64> {
    let b = text.as_bytes();
    if b.len() < 20 || b[4] != b'-' || b[7] != b'-' || !matches!(b[10], b'T' | b't') {
        return None;
    }
    if b[13] != b':' || b[16] != b':' {
        return None;
    }
    let year = number(&b[0..4])?;
    let month = number(&b[5..7])?;
    let day = number(&b[8..10])?;
    let hour = number(&b[11..13])?;
    let minute = number(&b[14..16])?;
    let second = number(&b[17..19])?;
    if !(1..=12).contains(&month) || day == 0 || day > days_in_month(year, month) {
        return None;
    }
    if hour > 23 || minute > 59 || second > 59 {
        return None;
    }
    let mut rest = &b[19..];
    let mut millis = 0;
    if let Some((b'.', tail)) = rest.split_first() {
        let digits = tail.iter().take_while(|c| c.is_ascii_digit()).count();
        if digits == 0 {
            return None;
        }
        for (index, &c) in tail[..digits.min(3)].iter().enumerate() {
            let weight = [100, 10, 1][index];
            millis += i64::from(c - b'0') * weight;
        }
        rest = &tail[digits..];
    }
    let offset_minutes = match rest {
        [b'Z' | b'z'] => 0,
        [sign @ (b'+' | b'-'), h1, h2, b':', m1, m2] => {
            let hours = number(&[*h1, *h2])?;
            let minutes = number(&[*m1, *m2])?;
            if hours > 23 || minutes > 59 {
                return None;
            }
            let total = hours * 60 + minutes;
            if *sign == b'+' { total } else { -total }
        }
        _ => return None,
    };
    let days = days_from_civil(year, month, day);
    let seconds = days * 86_400 + hour * 3_600 + minute * 60 + second - offset_minutes * 60;
    Some(seconds * 1_000 + millis)
}

/// Formato canônico `AAAA-MM-DDTHH:MM:SS.mmmZ`.
pub fn format_utc(millis: i64) -> String {
    let days = millis.div_euclid(86_400_000);
    let rest = millis.rem_euclid(86_400_000);
    let (year, month, day) = civil_from_days(days);
    format!(
        "{year:04}-{month:02}-{day:02}T{:02}:{:02}:{:02}.{:03}Z",
        rest / 3_600_000,
        rest / 60_000 % 60,
        rest / 1_000 % 60,
        rest % 1_000
    )
}

fn number(digits: &[u8]) -> Option<i64> {
    digits.iter().try_fold(0_i64, |acc, &c| {
        c.is_ascii_digit().then(|| acc * 10 + i64::from(c - b'0'))
    })
}

const fn is_leap(year: i64) -> bool {
    (year % 4 == 0 && year % 100 != 0) || year % 400 == 0
}

const fn days_in_month(year: i64, month: i64) -> i64 {
    match month {
        2 if is_leap(year) => 29,
        2 => 28,
        4 | 6 | 9 | 11 => 30,
        _ => 31,
    }
}

/// Dias desde 1970-01-01 no calendário gregoriano proléptico (algoritmo de H. Hinnant).
const fn days_from_civil(year: i64, month: i64, day: i64) -> i64 {
    let y = if month <= 2 { year - 1 } else { year };
    let era = y.div_euclid(400);
    let yoe = y - era * 400;
    let mp = (month + 9) % 12;
    let doy = (153 * mp + 2) / 5 + day - 1;
    let doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
    era * 146_097 + doe - 719_468
}

const fn civil_from_days(days: i64) -> (i64, i64, i64) {
    let z = days + 719_468;
    let era = z.div_euclid(146_097);
    let doe = z - era * 146_097;
    let yoe = (doe - doe / 1_460 + doe / 36_524 - doe / 146_096) / 365;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let day = doy - (153 * mp + 2) / 5 + 1;
    let month = if mp < 10 { mp + 3 } else { mp - 9 };
    let year = yoe + era * 400 + if month <= 2 { 1 } else { 0 };
    (year, month, day)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn epoca_e_valores_conhecidos() {
        assert_eq!(parse_rfc3339("1970-01-01T00:00:00Z"), Some(0));
        assert_eq!(parse_rfc3339("2000-03-01T00:00:00Z"), Some(951_868_800_000));
        assert_eq!(
            parse_rfc3339("2026-12-14T04:31:15.1239Z"),
            Some(1_797_222_675_123)
        );
        assert_eq!(
            parse_rfc3339("2026-12-14T01:31:15.123-03:00"),
            parse_rfc3339("2026-12-14T04:31:15.123Z")
        );
    }

    #[test]
    fn ida_e_volta_inclusive_antes_da_epoca_e_ano_bissexto() {
        for text in [
            "1969-12-31T23:59:59.999Z",
            "2024-02-29T12:00:00.000Z",
            "2026-12-14T04:31:15.123Z",
            "2100-03-01T00:00:00.000Z",
        ] {
            assert_eq!(format_utc(parse_rfc3339(text).unwrap()), text);
        }
    }

    #[test]
    fn recusa_carimbos_invalidos() {
        for text in [
            "",
            "2026-12-14 04:31:15Z",
            "2026-12-14T04:31:15",
            "2026-13-01T00:00:00Z",
            "2026-02-29T00:00:00Z",
            "2026-12-14T24:00:00Z",
            "2026-12-14T04:31:60Z",
            "2026-12-14T04:31:15.Z",
            "2026-12-14T04:31:15+0300",
            "2026-12-14T04:31:15+24:00",
            "2026-12-14T04:31:15Zx",
            "+026-12-14T04:31:15Z",
        ] {
            assert_eq!(parse_rfc3339(text), None, "{text:?}");
        }
    }
}
