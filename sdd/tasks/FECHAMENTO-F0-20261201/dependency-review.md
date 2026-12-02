# Inventário e pendências de dependências

Estado final desta rodada: Q10 permanece UNVERIFIED. A conferência complementar em `license-source-recheck/report.md` localizou origem/texto ou declaração exata associada ao texto oficial para 13 das 14 lacunas locais iniciais. Persistem o notice exato de iced_tiny_skia 0.14.1 e a revisão transitiva de advisories. A ausência de notice no pacote não é uma conclusão de ausência de direitos. Os parágrafos seguintes preservam alcance e observações intermediárias; a conferência complementar sucede os caminhos tentados inicialmente.

O inventário `dependencies.json` resulta de Cargo metadata offline com lockfile fixo para `x86_64-unknown-linux-gnu`. Contém 213 pacotes resolvidos, incluindo 16 membros próprios, versões, origens, features efetivas, manifests e licença declarada. Todos os pacotes têm expressão de licença preenchida. A coleta delimitada dos textos locais está em `license-files.json`, com arquivos regulares e SHA-256 de 199 pacotes. Para 14 pacotes, a coleta top-level e o campo license_file não localizaram texto local. Isso descreve o alcance da coleta; a conferência de origem upstream e dos termos aplicáveis permanece pendente nesses casos.

O lockfile conserva `ttf-parser 0.25.1`. A raiz consultou em 2026-12-01 a fonte primária `https://rustsec.org/advisories/RUSTSEC-2026-0192.html`, que classifica o aviso como falta de manutenção e não lista versão corrigida. O ADR F0 registra exceção que expira ao ampliar o escopo para distribuição ou fontes não confiáveis e exige revisão mensal. O envelope atual conserva as fixtures locais confiáveis. A consulta de 2026-12-01 reobserva a classificação do aviso específico dentro dessa decisão vigente. A revisão transitiva atual permanece pendente.

As localizações canônicas de base de advisories no Cargo home local e no Cargo home do usuário estavam ausentes conforme observação da raiz. Ferramentas cargo-audit, cargo-deny e cargo-geiger existem, porém sua presença não constitui execução nem aprovação. Nenhum resultado de scanner é inferido neste relatório.

O código próprio usa a política de `unsafe_code = forbid` do workspace e declarações `#![forbid(unsafe_code)]`. As dependências de interface, plataformas, font rasterization e IPC têm fronteiras nativas que exigem revisão própria. O campo Cargo `links` vazio nos pacotes resolvidos deste alvo não demonstra ausência de chamadas nativas ou unsafe transitivo.

Q10 permanece UNVERIFIED até revisão suficiente dos componentes efetivamente resolvidos, com identificação de ferramentas/base/data e disposições pelo responsável. O escopo F0 contém fixtures locais confiáveis e adia distribuição pública conforme ADR.

## Fronteiras nativas observadas

`native-boundary-inventory.json` seleciona do inventário resolvido 19 pacotes ligados à janela, apresentação de pixels, memória/OS e texto. Mantém as versões e features declaradas, incluindo X11/Wayland e carregamento dinâmico de bibliotecas. `client/frozen-native-dynamic.log` registra `readelf -d` com exit 0 sobre o executável congelado usado nas matrizes. As entradas ELF NEEDED são libgcc_s, libm, libc e o carregador ld-linux-x86-64. Isto não enumera bibliotecas carregadas em execução por dlopen e não demonstra ausência de unsafe, FFI ou dependências nativas indiretas.

A fronteira X11/Wayland reside em dependências upstream. O corpus executa clientes e fixtures locais próprios, compositor e bus privados, sem prometer isolamento de sistema operacional para plugins arbitrários. A proibição de unsafe próprio não se estende automaticamente a dependências transitivas. Nenhuma varredura geiger foi executada nesta observação. A disposição transitiva completa permanece pendente.

## Conferência de origem comunicada pela raiz

A raiz observou fontes públicas exatas para notices que a coleta local não encontrou. profiling 1.0.18 no commit 8271551172eb6fa4cba47369aedd93790c623df9 tem LICENSE-APACHE e LICENSE-MIT. iced_wgpu 0.14.0 herda a licença do workspace Iced no commit 3997291f318a8bc06fa522f5579836fb3feb94df. hexf-parse 0.2.1 no commit 4225763d744183d720f575ae96d04161b4d08ea0 declara CC0-1.0 sem texto top-level identificado. O caminho LICENSE-MIT de svg_fmt 0.4.5 no commit 93f414cd572b5c2781df93dbdc068ed13443d05a respondeu 404. Esses achados distinguem notice ausente no pacote de uma declaração de ausência de licença. As URLs/fontes primárias devem ser conferidas na revisão independente antes de disposição definitiva; não se infere aprovação transitiva desta síntese.
