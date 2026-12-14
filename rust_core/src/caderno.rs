//! [Camada Nativa/Rust-C] Estrutura do Caderno Único em Rust com decaimento temporal.
//! Caderno Único (5 capítulos + estado ternário + decaimento exponencial) e Coletor Runtime em Rust.

#[derive(Clone, Debug)]
pub enum EstadoTernario {
    NaoFuncionou = 0,
    Parcial = 1,
    Funcionou = 2,
}

impl EstadoTernario {
    pub fn alvo_suave(&self) -> f64 {
        match self {
            EstadoTernario::NaoFuncionou => 0.0,
            EstadoTernario::Parcial => 0.5,
            EstadoTernario::Funcionou => 1.0,
        }
    }
}

pub fn peso_temporal(idade_rel: f64, decaimento: f64) -> f64 {
    (-decaimento * idade_rel).exp()
}

pub fn decodificar_ascii_pilha(hex_addr: &str) -> Option<String> {
    let clean = hex_addr.trim_start_matches("0x").trim_start_matches("0X");
    if clean.len() != 8 {
        return None;
    }
    let val = u32::from_str_radix(clean, 16).ok()?;
    let bytes = val.to_le_bytes();
    if bytes.iter().all(|&b| (32..=126).contains(&b)) {
        String::from_utf8(bytes.to_vec()).ok()
    } else {
        None
    }
}
