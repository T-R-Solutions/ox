//! Sonda fixa: relata, de dentro do isolamento, se cada caminho existe e se há rede.

use std::ffi::OsString;
use std::fs;
use std::net::{SocketAddr, TcpStream};
use std::time::Duration;

/// Só a existência é observada: nada é aberto, listado ou lido.
#[must_use]
pub fn relatar(caminhos: &[OsString]) -> String {
    let mut saida = String::new();
    for caminho in caminhos {
        let estado = if fs::symlink_metadata(caminho).is_ok() {
            "presente"
        } else {
            "ausente"
        };
        saida.push_str(estado);
        saida.push('\n');
    }
    let destino = SocketAddr::from(([1, 1, 1, 1], 443));
    let rede = TcpStream::connect_timeout(&destino, Duration::from_secs(3));
    saida.push_str(if rede.is_ok() {
        "rede-aberta\n"
    } else {
        "rede-fechada\n"
    });
    saida
}
